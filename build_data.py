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


def phone_url(card):
    return card_url(card, "폰 주소")


def pc_url(card):
    return card_url(card, "PC 주소")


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
        "phoneUrl": phone_url(card),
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
