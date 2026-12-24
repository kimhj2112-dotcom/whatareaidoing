"""할 일 사진 → 프로젝트별 할 일.

serve.py가 부른다. 사진을 임시 폴더에 두고 Claude Code(`claude -p`)에게 읽혀
프로젝트별로 나눈 할 일을 JSON으로 받는다. 사진은 끝나면 지운다.
- 구독 안의 Claude를 쓰므로 API 요금이 따로 나가지 않는다 (제미나이는 쓰지 않는다).
- 프로젝트 이름은 볼트 `1. Project/` 폴더 이름 중에서 고르게 한다.
  사진에 적힌 이름이 어느 폴더인지 모르면 project를 비워 두고, 화면에서 사람이 고른다.
"""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

MAX_IMAGE_BYTES = 20 * 1024 * 1024
TIMEOUT = 240  # 초

EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/jpg": ".jpg",
       "image/webp": ".webp", "image/gif": ".gif"}

SCHEMA = {
    "type": "object",
    "properties": {
        "groups": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "written": {"type": "string", "description": "사진에 적힌 프로젝트 이름 그대로"},
                    "project": {"type": "string", "description": "고른 폴더 이름. 모르면 빈 문자열"},
                    "tasks": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["written", "project", "tasks"],
            },
        },
    },
    "required": ["groups"],
}


def ask_prompt(image_name, projects):
    return (
        f"이 폴더의 사진 파일 `{image_name}`을 Read 도구로 열어 봐. 내가 프로젝트별 할 일을 적은 사진이야.\n"
        "사진에 적힌 할 일을 프로젝트별로 나눠 줘.\n\n"
        "규칙:\n"
        "- written: 사진에 적힌 프로젝트 이름 그대로.\n"
        "- project: 아래 폴더 이름 중 그 프로젝트에 맞는 것 하나를 정확히 그대로. "
        "한글 · 영어 표기가 달라도 뜻이 같으면 고른다 (예: 트렌드블로그 → trendblog). "
        "확실하지 않으면 빈 문자열.\n"
        "- tasks: 할 일 한 줄씩. 사진의 뜻을 바꾸지 말고, 다른 사람이 읽어도 알 수 있게 짧은 문장으로 다듬는다. "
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


def read_photo(data, content_type, projects):
    """사진 바이트 → [{written, project, tasks}]"""
    ext = EXT.get(content_type.split(";")[0].strip().lower())
    if not ext:
        raise RuntimeError("PNG · JPG · WEBP · GIF 사진만 읽어요.")
    # 이 서버가 Claude/Paseo 안에서 켜졌어도 따로 도는 새 Claude로 부른다
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("CLAUDECODE", "CLAUDE_CODE_", "PASEO_"))}
    with tempfile.TemporaryDirectory(prefix="photo-tasks-") as tmp:
        image = Path(tmp) / ("todo" + ext)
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


def task_prompt(name, folder, tasks, first):
    """그 프로젝트의 Claude 대화에 보낼 말"""
    lines = "\n".join(f"{i}. {t}" for i, t in enumerate(tasks, 1))
    head = (
        f"옵시디언 프로젝트 「{name}」 할 일이야 (내가 적은 할 일 사진에서 옮김).\n"
        f"폴더: {folder}\n"
    )
    if first:
        head += ("먼저 볼트의 CLAUDE.md와 이 폴더의 _카드.md · 할 일.md · 가장 최근 진행 기록을 읽고 "
                 "작업할 저장소와 지금 상태를 확인해.\n")
    return (
        head + "\n" + lines + "\n\n"
        "하나씩 진행해 줘. 뜻이 애매하거나 [?]가 있는 줄은 짐작해서 하지 말고 나에게 먼저 물어봐. "
        "끝나면 무엇을 했는지 짧게 알려 줘."
    )
