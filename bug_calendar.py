"""프로젝트마다 날마다 고친 버그를 옵시디언 볼트에 날짜별로 · 달력으로 남긴다.

- 이 PC의 프로젝트 저장소(repo_sync.py가 맞추는 것과 같은 목록)의 커밋 중
  버그 · 오류를 고친 커밋(fix · bug · error · 고침 · 수정 · 오류 · 에러 …)을 골라
  커밋한 날짜별로 묶는다. 다른 PC에서 올린 커밋도 origin에서 같이 읽는다.
- 볼트 `2. Area of Responsibility/버그 수정 기록/`에 쓴다:
    _달력.md               달마다 한 줄 (몇 건 · 몇 날)
    2026-12.md             그달 달력 (월~일 칸, 고친 날은 그날 노트로 이어짐) + 프로젝트별 합계
    2026-12/2026-12-27.md  그날 프로젝트별로 고친 것 (커밋 제목 · 시각 · GitHub 링크)
  저절로 다시 만드는 노트라 손으로 고치지 않는다. 내용이 같으면 파일을 건드리지 않는다.
- 두 PC가 같은 노트를 몇 분 안에 고치면 볼트 동기화가 부딪힌다 → 한 PC만 쓴다.
  기본은 늘 켜져 있는 리눅스 PC. 다른 PC에서 쓰려면 환경변수 BUG_CALENDAR_WRITER=1,
  끄려면 BUG_CALENDAR_WRITER=0. repo_sync.py가 10분마다 동기화를 끝낸 뒤 부른다.

    python bug_calendar.py              최근 31일 다시 만들기 (쓰는 PC가 아니면 보기만)
    python bug_calendar.py --days 120   더 거슬러 올라가 채우기
    python bug_calendar.py --dry-run    쓰지 않고 무엇이 잡히는지만 보기
    python bug_calendar.py --force      이 PC가 쓰는 PC가 아니어도 쓰기
"""

import calendar
import os
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

import repo_sync  # 저장소 목록 · git 호출을 같이 쓴다 (불러오기만 해서는 아무것도 돌지 않는다)

if os.environ.get("VAULT_PATH"):
    VAULT = Path(os.environ["VAULT_PATH"]).expanduser()
elif os.name == "nt":
    VAULT = Path(r"G:\내 드라이브\ObsidianVault")
else:
    VAULT = Path.home() / "ObsidianVault"

FOLDER = Path("2. Area of Responsibility") / "버그 수정 기록"
MARK = "<!-- bug_calendar.py가 만든 노트 — 손으로 고치면 다음에 덮어써진다 -->"

# 커밋 제목에 이런 말이 있으면 버그 수정으로 본다
FIX_RE = re.compile(
    r"\b(fix(e[sd]|ing)?|bug(s|fix)?|hotfix|errors?|crash(es|ed)?|broken|regression|typo|repair(s|ed)?"
    r"|no longer|works? again|retr(y|ies)|prevent(s)?)\b"
    r"|고침|고쳤|고치기|고친|수정|버그|오류|에러|바로잡|안\s?됨|안\s?되던|안\s?될|안\s?열리|못\s?쓰는|깨짐|깨지던"
    r"|실패하던|막히던|멈추던|해결",
    re.I,
)
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]
SEP = "\x1f"
REC = "\x1e"
SKIP_BODY = re.compile(r"^(co-authored-by|signed-off-by|🤖|generated with)", re.I)


def is_writer():
    v = os.environ.get("BUG_CALENDAR_WRITER", "").strip()
    if v:
        return v not in ("0", "no", "false")
    return os.name != "nt"  # 기본: 리눅스 PC만 쓴다


def github_url(repo):
    m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", repo_sync.origin_url(repo))
    return f"https://github.com/{m.group(1)}" if m else ""


def fixes(repo, since):
    """[(날짜, 시각, 짧은 해시, 제목, 본문 줄들)] — 이 PC 브랜치 + origin 브랜치, 머지 커밋 빼고."""
    code, out = repo_sync.git(
        repo, "log", "--branches", "--remotes=origin", "--no-merges",
        f"--since={since.isoformat()} 00:00", "--date=format:%Y-%m-%d %H:%M",
        f"--format=%H{SEP}%ad{SEP}%s{SEP}%b{REC}", timeout=60,
    )
    if code:
        return []
    found, seen = [], set()
    for record in out.split(REC):
        parts = record.strip("\n").split(SEP)
        if len(parts) != 4:
            continue
        full, when, subject, body = parts
        if full in seen or not FIX_RE.search(subject):
            continue
        seen.add(full)
        day, _, hm = when.partition(" ")
        notes = [l.strip(" -*") for l in body.splitlines() if l.strip() and not SKIP_BODY.match(l.strip())]
        found.append((day, hm, full[:7], subject.strip(), notes[:4]))
    return found


def collect(since):
    """{날짜: {프로젝트: [(시각, 해시, 제목, 링크)]}}"""
    days = defaultdict(lambda: defaultdict(list))
    for repo in repo_sync.repos():
        base = github_url(repo)
        for day, hm, short, subject, notes in fixes(repo, since):
            link = f"{base}/commit/{short}" if base else ""
            days[day][repo.name].append((hm, short, subject, link, tuple(notes)))
    return days


def md_escape(text):
    return text.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")


def day_note(day, projects):
    total = sum(len(v) for v in projects.values())
    d = date.fromisoformat(day)
    lines = [
        "---", f"날짜: {day}", f"고친 버그: {total}", f"프로젝트: [{', '.join(sorted(projects))}]",
        "tags: [버그수정기록]", "---", MARK, "",
        f"# {day} ({WEEKDAYS[d.weekday()]}) 고친 버그 {total}건", "",
        f"← [[{FOLDER.as_posix()}/{day[:7]}|{d.year}년 {d.month}월 달력]]", "",
    ]
    for name in sorted(projects, key=str.lower):
        items = sorted(projects[name])
        lines.append(f"## {name} ({len(items)})")
        for hm, short, subject, link, notes in items:
            code = f"[`{short}`]({link})" if link else f"`{short}`"
            lines.append(f"- {hm} {md_escape(subject)} {code}")
            lines += [f"    - {md_escape(n)}" for n in notes]
        lines.append("")
    return "\n".join(lines)


def month_note(ym, days):
    y, m = int(ym[:4]), int(ym[5:])
    in_month = {k: v for k, v in days.items() if k.startswith(ym)}
    total = sum(len(i) for p in in_month.values() for i in p.values())
    per_project = defaultdict(int)
    for p in in_month.values():
        for name, items in p.items():
            per_project[name] += len(items)
    prev_m = date(y, m, 1) - timedelta(days=1)
    next_m = date(y, m, 28) + timedelta(days=4)
    lines = [
        "---", f"달: {ym}", f"고친 버그: {total}", f"고친 날: {len(in_month)}",
        "tags: [버그수정기록]", "---", MARK, "",
        f"# {y}년 {m}월 버그 수정 달력", "",
        f"[[{FOLDER.as_posix()}/{prev_m:%Y-%m}|← {prev_m.month}월]] · "
        f"[[{FOLDER.as_posix()}/_달력|전체]] · "
        f"[[{FOLDER.as_posix()}/{next_m:%Y-%m}|{next_m.month}월 →]]", "",
        f"이달 **{total}건** · 고친 날 **{len(in_month)}일**. 칸의 숫자를 누르면 그날 고친 것이 열린다.", "",
        "| " + " | ".join(WEEKDAYS) + " |",
        "|" + "---|" * 7,
    ]
    for week in calendar.Calendar(firstweekday=0).monthdatescalendar(y, m):
        cells = []
        for d in week:
            if d.month != m:
                cells.append(" ")
                continue
            key = d.isoformat()
            if key in in_month:
                n = sum(len(i) for i in in_month[key].values())
                names = ", ".join(sorted(in_month[key], key=str.lower))
                cells.append(f"[[{FOLDER.as_posix()}/{ym}/{key}\\|**{d.day}**]] 🐞{n}<br>{md_escape(names)}")
            else:
                cells.append(str(d.day))
        lines.append("| " + " | ".join(cells) + " |")
    if per_project:
        lines += ["", "## 프로젝트별", "", "| 프로젝트 | 고친 버그 |", "|---|---|"]
        for name, n in sorted(per_project.items(), key=lambda x: (-x[1], x[0].lower())):
            lines.append(f"| {name} | {n} |")
    lines.append("")
    return "\n".join(lines)


def index_note(root):
    months = sorted((p.stem for p in root.glob("????-??.md")), reverse=True)
    lines = ["---", "tags: [버그수정기록]", "---", MARK, "", "# 버그 수정 기록 — 달력", "",
             "프로젝트 저장소에서 버그 · 오류를 고친 커밋을 날짜별로 모은다 (whatareaidoing `bug_calendar.py`, 10분마다).", "",
             "| 달 | 고친 버그 | 고친 날 |", "|---|---|---|"]
    for ym in months:
        text = (root / f"{ym}.md").read_text(encoding="utf-8")
        total = re.search(r"^고친 버그: (\d+)", text, re.M)
        n_days = re.search(r"^고친 날: (\d+)", text, re.M)
        lines.append(f"| [[{FOLDER.as_posix()}/{ym}\\|{ym}]] | {total.group(1) if total else '?'} | {n_days.group(1) if n_days else '?'} |")
    lines.append("")
    return "\n".join(lines)


def write_if_changed(path, text, dry):
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return True


def run(days_back=31, dry=False, force=False, quiet=False):
    """repo_sync.py도 이것을 부른다. 돌려주는 값: 바뀐 노트 수."""
    if not (force or dry or is_writer()):
        if not quiet:
            print("이 PC는 버그 달력을 쓰지 않는 PC예요 (기본: 리눅스 PC). 쓰려면 --force 또는 BUG_CALENDAR_WRITER=1")
        return 0
    if not VAULT.exists():
        if not quiet:
            print(f"볼트가 없어요: {VAULT}")
        return 0
    today = date.today()
    since = today - timedelta(days=days_back)
    days = collect(since)
    root = VAULT / FOLDER
    changed = []
    for day, projects in sorted(days.items()):
        if write_if_changed(root / day[:7] / f"{day}.md", day_note(day, projects), dry):
            changed.append(day)
    # 살펴본 기간의 달 + 이번 달은 늘 다시 만든다 (고친 것이 없는 날도 칸이 보이게)
    months, d = set(), since.replace(day=1)
    while d <= today:
        months.add(f"{d:%Y-%m}")
        d = (d + timedelta(days=32)).replace(day=1)
    for ym in sorted(months):
        if write_if_changed(root / f"{ym}.md", month_note(ym, days), dry):
            changed.append(ym)
    if not dry and changed:
        write_if_changed(root / "_달력.md", index_note(root), dry)
    if not quiet:
        total = sum(len(i) for p in days.values() for i in p.values())
        print(f"최근 {days_back}일: 고친 버그 {total}건 · {len(days)}일. "
              f"{'바뀔' if dry else '바뀐'} 노트 {len(changed)}개 → {root}")
        if dry:
            for day in sorted(days):
                for name, items in sorted(days[day].items()):
                    for hm, short, subject, *_ in items:
                        print(f"  {day} {hm} {name}: {subject}")
    return len(changed)


if __name__ == "__main__":
    args = sys.argv[1:]
    n = 31
    if "--days" in args:
        n = int(args[args.index("--days") + 1])
    run(days_back=n, dry="--dry-run" in args, force="--force" in args)
