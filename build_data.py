"""옵시디언 볼트 노트를 읽어 대시보드용 data.json을 만든다.

- 1. Project/ 아래 폴더 하나 = 프로젝트 하나. 폴더를 새로 만들면 자동으로 추가되고,
  4. Archives/로 옮기면 자동으로 빠진다.
- 노트는 읽기만 한다. 볼트에는 아무것도 쓰지 않는다.
- 파이썬 표준 라이브러리만 쓴다.

직접 돌리기:  python build_data.py
보통은 serve.py가 페이지를 열 때마다 이 파일의 build()를 부른다.
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# 윈도우 터미널에서 한글이 깨지지 않게
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

# 볼트 위치 — 환경변수 VAULT_PATH가 있으면 그 값을 쓴다.
# 없으면 윈도우는 구글 드라이브(G:), 리눅스는 ~/ObsidianVault
if os.environ.get("VAULT_PATH"):
    VAULT = Path(os.environ["VAULT_PATH"]).expanduser()
elif os.name == "nt":
    VAULT = Path(r"G:\내 드라이브\ObsidianVault")
else:
    VAULT = Path.home() / "ObsidianVault"

PROJECT_DIR = "1. Project"
TABLE_NOTE = Path(PROJECT_DIR) / "프로젝트 대시보드" / "AI 비서 · 연결 현황.md"
OUT = Path(__file__).resolve().parent / "data.json"

DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
CHECK_RE = re.compile(r"^\s*[-*] \[([ xX])\]\s*(.*)$")


def read(path):
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, UnicodeDecodeError):
        return ""


def clean(text):
    """[[링크|별칭]] → 별칭, [[링크]] → 링크, 백틱 · 굵게 표시 제거."""
    text = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = text.replace("`", "").replace("**", "")
    return text.strip()


def card_field(card, label):
    """'- **끝점** — 값' 줄의 값을 돌려준다. 없으면 빈칸."""
    m = re.search(r"^\s*-\s*\*\*" + re.escape(label) + r"\*\*\s*[—–-]+\s*(.*)$", card, re.M)
    return m.group(1).strip() if m else ""


def unwrap_suggestion(value):
    """'(내가 적는다 · 제안: X)' → (X, True). 그냥 값이면 (값, False)."""
    m = re.match(r"^\(내가 적는다\s*·\s*제안:\s*(.*)\)\s*$", value)
    if m:
        return m.group(1).strip(), True
    if value.startswith("(내가 적는다"):
        return "", True
    return value, False


def card_url(card, label):
    """'- **<label>** — https://… (설명)' 줄의 첫 주소만. 없거나 '없음'이면 빈칸."""
    m = re.search(r"https?://[^\s)`]+", card_field(card, label))
    return m.group(0) if m else ""


# 카드의 폰 주소는 윈도우 PC 기준이다. 다른 PC에서 돌리면 그 PC의 Tailscale 이름 · IP로 바꿔 준다.
CARD_HOST = "desktop-usrebh4.tail2e5475.ts.net"
CARD_IP = "100.106.67.91"


def _this_pc():
    """(Tailscale 이름, IP). 알 수 없으면 (None, None)."""
    import subprocess
    try:
        # 출력은 UTF-8(기기 이름에 한글이 있을 수 있음). 윈도우 기본(cp949)으로 읽으면 깨져서 대시보드가 안 켜졌다
        r = subprocess.run(["tailscale", "status", "--json"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=5)
        me = json.loads(r.stdout or "")["Self"]
        return me["DNSName"].rstrip("."), me["TailscaleIPs"][0]
    except (OSError, ValueError, KeyError, IndexError, TypeError, subprocess.SubprocessError):
        return None, None


THIS_HOST, THIS_IP = _this_pc()


def localize(url):
    if url and THIS_HOST and THIS_HOST != CARD_HOST:
        url = url.replace(CARD_HOST, THIS_HOST).replace(CARD_IP, THIS_IP)
    return url


# 이 프로젝트들은 어느 PC의 대시보드에서도 카드에 적힌 폰 주소(윈도우 노트북) 그대로 연다.
# allaboutdeploy: 노트북의 https 8781 주소만 폰에서 열린다고 사용자가 정함 (2026-12-27).
KEEP_PHONE_URL = {"allaboutdeploy"}


def phone_url(card, name=""):
    url = card_url(card, "폰 주소")
    return url if name in KEEP_PHONE_URL else localize(url)


# 리눅스에서는 adminoneroom이 8777 대신 8778에서 돈다 (start_all.py 참고)
PC_PORT_FIX = {} if os.name == "nt" else {":8777/": ":8778/"}


def pc_url(card):
    url = localize(card_url(card, "PC 주소"))
    for old, new in PC_PORT_FIX.items():
        url = url.replace(old, new)
    return url


def first_paragraph(card):
    for line in card.splitlines():
        s = line.strip()
        if s and not s.startswith(("#", "-", "|", ">", "```")):
            return s
    return ""


def last_edited(folder):
    times = [p.stat().st_mtime for p in folder.rglob("*.md")]
    if not times:
        return ""
    return datetime.fromtimestamp(max(times)).strftime("%Y-%m-%d")


def read_project(folder):
    card = read(folder / "_카드.md")
    todo = read(folder / "할 일.md")

    goal, _ = unwrap_suggestion(card_field(card, "끝점"))
    if not goal:
        goal = first_paragraph(card)

    due_raw = card_field(card, "끝 날짜")
    m = DATE_RE.search(due_raw)
    due = m.group(0) if m else ""
    due_is_suggestion = ("제안" in due_raw) or not due

    done = total = 0
    next_task = ""
    for line in todo.splitlines():
        c = CHECK_RE.match(line)
        if not c:
            continue
        total += 1
        if c.group(1) in "xX":
            done += 1
        elif not next_task:
            next_task = clean(re.split(r"\s+—\s+\[\[", c.group(2))[0])

    return {
        "name": folder.name,
        "path": f"{PROJECT_DIR}/{folder.name}",
        "goal": clean(goal),
        "due": due,
        "dueIsSuggestion": due_is_suggestion,
        "done": done,
        "total": total,
        "next": next_task,
        "lastEdited": last_edited(folder),
        "phoneUrl": phone_url(card, folder.name),
        "pcUrl": pc_url(card),
    }


def read_table(text, heading, keys):
    """'## heading' 아래 첫 마크다운 표를 dict 목록으로."""
    rows, in_section, header_seen = [], False, 0
    for line in text.splitlines():
        if line.startswith("## "):
            in_section = line[3:].strip() == heading
            header_seen = 0
            continue
        if not in_section or not line.strip().startswith("|"):
            continue
        header_seen += 1
        if header_seen <= 2:  # 제목 줄, --- 줄
            continue
        cells = [clean(c) for c in line.strip().strip("|").split("|")]
        cells += [""] * (len(keys) - len(cells))
        rows.append(dict(zip(keys, cells[: len(keys)])))
    return rows


def build(vault=VAULT, out=OUT):
    vault = Path(vault)
    project_root = vault / PROJECT_DIR
    if not project_root.is_dir():
        raise SystemExit(f"볼트를 찾을 수 없어요: {project_root}\nbuild_data.py 맨 위 VAULT 줄을 확인하세요.")

    folders = [p for p in project_root.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))]
    projects = [read_project(p) for p in folders]
    projects.sort(key=lambda p: p["lastEdited"], reverse=True)  # 최근에 손댄 프로젝트가 먼저

    tables = read(vault / TABLE_NOTE)
    assistants = read_table(tables, "AI 비서 역할", ["name", "where", "role", "projects", "status"])
    connections = read_table(tables, "연결 현황", ["name", "link", "usedBy", "status", "memo"])

    data = {
        "updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "vault": str(vault),
        "projects": projects,
        "assistants": assistants,
        "connections": connections,
    }
    Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


if __name__ == "__main__":
    vault = Path(sys.argv[1]) if len(sys.argv) > 1 else VAULT
    d = build(vault)
    done = sum(p["done"] for p in d["projects"])
    total = sum(p["total"] for p in d["projects"])
    blocked = sum(1 for c in d["connections"] if c["status"].startswith("⚠"))
    print(f"프로젝트 {len(d['projects'])}개, 할 일 {done}/{total}, 막힌 연결 {blocked}개 → {OUT.name}")
