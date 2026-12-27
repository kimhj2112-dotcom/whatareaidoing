"""할 일 사진 · 문서 → 프로젝트별 할 일.

serve.py가 부른다. 파일을 임시 폴더에 두고 Claude Code(`claude -p`)에게 읽혀
프로젝트별로 나눈 할 일을 JSON으로 받는다. 파일은 끝나면 지운다.
- 사진(PNG · JPG · WEBP · GIF), PDF, 글(TXT · MD · CSV), 워드(DOCX) · 오픈오피스(ODT) — 둘은 글만 뽑아 읽힘.
- 받은 할 일은 각 프로젝트 Paseo 대화에서 자동으로 진행된다 (Claude auto 모드).
  결제 · 구매 · 유료 플랜처럼 돈이 나가는 일만 멈추고 사용자 승인을 받는다 (task_prompt).
- 구독 안의 Claude를 쓰므로 API 요금이 따로 나가지 않는다 (제미나이는 쓰지 않는다).
- 프로젝트 이름은 볼트 `1. Project/` 폴더 이름 중에서 고르게 한다.
  사진에 적힌 이름이 어느 폴더인지 모르면 project를 비워 두고, 화면에서 사람이 고른다.
"""

import json
import os
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree

MAX_IMAGE_BYTES = 20 * 1024 * 1024
TIMEOUT = 240  # 초

EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/jpg": ".jpg",
       "image/webp": ".webp", "image/gif": ".gif", "application/pdf": ".pdf",
       "text/plain": ".txt", "text/markdown": ".md", "text/csv": ".csv",
       "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
       "application/vnd.oasis.opendocument.text": ".odt"}
ALLOWED = set(EXT.values()) | {".jpeg", ".markdown"}
KIND = "사진 · PDF · TXT · MD · CSV · DOCX · ODT"


def pick_ext(content_type, filename):
    """파일 이름의 확장자를 먼저, 없으면 Content-Type으로"""
    ext = Path(filename or "").suffix.lower()
    if ext in ALLOWED:
        return {".jpeg": ".jpg", ".markdown": ".md"}.get(ext, ext)
    return EXT.get((content_type or "").split(";")[0].strip().lower())


def docx_text(data):
    """DOCX 바이트 → 문단 글 (python-docx 없이)"""
    import io
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        root = ElementTree.fromstring(z.read("word/document.xml"))
    lines = ["".join(t.text or "" for t in para.iter(ns + "t")) for para in root.iter(ns + "p")]
    return "\n".join(lines).strip()


def odt_text(data):
    """ODT 바이트 → 문단 글 (빈칸 · 탭 · 줄바꿈 표시도 살린다)"""
    import io
    t = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"

    def walk(el):
        out = [el.text or ""]
        for c in el:
            if c.tag == t + "s":
                out.append(" " * int(c.get(t + "c", "1")))
            elif c.tag == t + "tab":
                out.append("\t")
            elif c.tag == t + "line-break":
                out.append("\n")
            else:
                out.append(walk(c))
            out.append(c.tail or "")
        return "".join(out)

    with zipfile.ZipFile(io.BytesIO(data)) as z:
        root = ElementTree.fromstring(z.read("content.xml"))
    return "\n".join(walk(el) for el in root.iter() if el.tag in (t + "p", t + "h")).strip()

SCHEMA = {
    "type": "object",
    "properties": {
        "groups": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "written": {"type": "string", "description": "파일에 적힌 프로젝트 이름 그대로"},
                    "project": {"type": "string", "description": "고른 폴더 이름. 모르면 빈 문자열"},
                    "tasks": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["written", "project", "tasks"],
            },
        },
    },
    "required": ["groups"],
}


def ask_prompt(file_name, projects):
    return (
        f"이 폴더의 파일 `{file_name}`을 Read 도구로 열어 봐. 내가 프로젝트별 할 일을 적은 사진이나 문서야.\n"
        "적힌 할 일을 프로젝트별로 나눠 줘.\n\n"
        "규칙:\n"
        "- written: 파일에 적힌 프로젝트 이름 그대로.\n"
        "- project: 아래 폴더 이름 중 그 프로젝트에 맞는 것 하나를 정확히 그대로. "
        "한글 · 영어 표기가 달라도 뜻이 같으면 고른다 (예: 트렌드블로그 → trendblog). "
        "확실하지 않으면 빈 문자열.\n"
        "- tasks: 할 일 한 줄씩. 원래 뜻을 바꾸지 말고, 다른 사람이 읽어도 알 수 있게 짧은 문장으로 다듬는다. "
        "알아보기 힘든 글자는 [?]로 표시한다.\n"
        "- 프로젝트 이름이 없는 할 일은 written을 \"(프로젝트 없음)\", project를 빈 문자열로 한 묶음에 넣는다.\n"
        "- 할 일이 없으면 groups를 빈 배열로.\n\n"
        "폴더 이름:\n" + "\n".join(f"- {p}" for p in projects)
    )


def claude_cmd():
    exe = shutil.which("claude")
    if not exe:
        raise RuntimeError("Claude Code CLI(claude)가 없어요.")
    return [exe]


def read_photo(data, content_type, projects, filename=""):
    """사진 · 문서 바이트 → [{written, project, tasks}]"""
    ext = pick_ext(content_type, filename)
    if not ext:
        raise RuntimeError(f"{KIND} 파일만 읽어요.")
    if ext in (".docx", ".odt"):  # Claude Read가 못 여는 형식 → 글만 뽑아 .txt로
        try:
            data = (docx_text if ext == ".docx" else odt_text)(data).encode("utf-8")
            ext = ".txt"
        except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
            raise RuntimeError(f"{ext[1:].upper()} 파일을 열지 못했어요.")
    # 이 서버가 Claude/Paseo 안에서 켜졌어도 따로 도는 새 Claude로 부른다
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_", "PASEO_"))}
    with tempfile.TemporaryDirectory(prefix="photo-tasks-") as tmp:
        image = Path(tmp) / ("todo" + ext)  # 이름은 고정 — 사용자가 준 이름을 경로로 쓰지 않는다
        image.write_bytes(data)
        r = subprocess.run(
            claude_cmd() + ["-p", "--output-format", "json", "--json-schema", json.dumps(SCHEMA),
                            "--allowedTools", "Read", "--permission-mode", "dontAsk"],
            input=ask_prompt(image.name, projects), cwd=tmp, env=env,
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TIMEOUT,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:] or "claude 실행 실패")
    out = json.loads(r.stdout)
    if out.get("is_error"):
        raise RuntimeError(str(out.get("result", ""))[-300:])
    result = out.get("structured_output")
    if result is None:  # 옛 버전: 결과 글 안의 JSON
        text = str(out.get("result", ""))
        result = json.loads(text[text.find("{"):text.rfind("}") + 1])
    groups = []
    for g in result.get("groups", []):
        tasks = [str(t).strip() for t in g.get("tasks", []) if str(t).strip()]
        if not tasks:
            continue
        project = str(g.get("project", "")).strip()
        groups.append({
            "written": str(g.get("written", "")).strip(),
            "project": project if project in projects else "",
            "tasks": tasks,
        })
    return groups


APPROVAL_RULE = (
    "진행 방식:\n"
    "- 모두 자동으로 끝까지 진행해. 중간에 나에게 확인받지 말고, 애매한 줄은 노트 · 저장소를 보고 "
    "가장 그럴듯하게 판단해서 하고, 어떻게 판단했는지 끝에 적어 줘. [?]처럼 알아볼 수 없는 줄은 건너뛰고 알려 줘.\n"
    "- 단 하나, **결제 관련은 반드시 멈추고 내 승인을 받아**: 구매 · 결제 · 구독 · 유료 플랜 업그레이드, "
    "결제 수단 · 결제 계정 연결, 요금이 나가는 API · 클라우드 자원 사용(유료 모델 · 서버 증설 등), 송금 · 환불. "
    "이런 일은 실행하기 전에 무엇을 · 얼마에 · 왜 하는지 한 줄로 적어 묻고, 내가 승인할 때까지 그 일만 미뤄 두고 나머지는 계속해.\n"
    "- 그 밖에 되돌리기 어려운 일(데이터 · 파일 지우기, 강제 push, 밖으로 글 · 메일 보내기 등)도 실행 전에 물어봐.\n"
    "- 끝나면 무엇을 했는지, 승인 기다리는 결제 건이 있으면 그것을 짧게 알려 줘."
)


def task_prompt(name, folder, tasks, first, vault_md="볼트의 CLAUDE.md", repo=None):
    """그 프로젝트의 Claude 대화에 보낼 말"""
    lines = "\n".join(f"{i}. {t}" for i, t in enumerate(tasks, 1))
    head = (
        f"옵시디언 프로젝트 「{name}」 할 일이야 (내가 올린 할 일 사진 · 문서에서 옮김).\n"
        f"노트 폴더: {folder}\n"
    )
    if repo:
        head += f"저장소(지금 작업 폴더): {repo}\n"
    if first:
        head += (f"먼저 {vault_md}와 노트 폴더의 _카드.md · 할 일.md · 가장 최근 진행 기록을 읽고 "
                 "작업할 저장소와 지금 상태를 확인해.\n")
    return head + "\n" + lines + "\n\n" + APPROVAL_RULE
