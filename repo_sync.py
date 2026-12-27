"""두 PC(윈도우 · 리눅스)의 프로젝트 저장소를 GitHub와 맞춘다. 10분마다 저절로 돈다.

- 다른 PC가 올린 커밋을 받는다 (fast-forward만. 내 PC의 고치던 파일은 건드리지 않는다)
- 이 PC에서 커밋해 두고 안 올린 것을 올린다
- 양쪽에 서로 다른 커밋이 있으면: 고치던 파일이 없을 때만 내 커밋을 위로 다시 얹는다(rebase).
  부딪히면 되돌리고 알려만 준다 → 사람이(또는 클로드가) 합친다.
- 커밋은 절대 저절로 만들지 않는다. 고치던 파일은 그대로 둔다.
- 새 프로젝트 받기: 볼트 `1. Project/`에 폴더가 있고 GitHub에 같은 이름 저장소가 있는데
  이 PC에 없으면 홈 폴더에 받아 온다 (다른 PC에서 새로 만든 프로젝트가 저절로 온다).
- Paseo 목록에 올리기: 처음 보는 저장소에 Paseo 워크스페이스가 없으면 하나 만든다
  (Paseo 앱 목록에 새 프로젝트 이름이 보이게). 한 번만 — 앱에서 보관(archive)한 것은 다시 만들지 않는다.

    python repo_sync.py            한 번 돌리기 (결과를 화면에 보여 준다)
    python repo_sync.py --dry-run  바꾸지 않고 무엇을 할지만 보기

기록: logs/repo-sync.log · 손봐야 할 것: logs/repo-sync-problems.txt (없으면 문제 없음)
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

WINDOWS = os.name == "nt"
HOME = Path.home()
OWNER = "kimhj2112-dotcom"  # 이 계정 저장소만 맞춘다 (남의 저장소를 받아 둔 것은 건드리지 않는다)
EXTRA = [HOME / "OneDrive/문서/GitHub/detailpagemaker"] if WINDOWS else []
HERE = Path(__file__).resolve().parent
LOG_DIR = HERE / "logs"
LOG = LOG_DIR / "repo-sync.log"
PROBLEMS = LOG_DIR / "repo-sync-problems.txt"
NOT_REPO = LOG_DIR / "repo-sync-not-repo.json"  # GitHub에 없던 볼트 폴더 이름 → 하루 한 번만 다시 묻는다
PASEO_KNOWN = LOG_DIR / "paseo-known.json"  # Paseo 목록에 한 번 올린(또는 이미 있던) 저장소 경로
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
DRY = "--dry-run" in sys.argv


def git(repo, *args, timeout=120):
    r = subprocess.run(
        ["git", "-C", str(repo), *args],
        stdin=subprocess.DEVNULL,  # 작업 스케줄러(pythonw)에는 입력 창구가 없다 → 비워 주지 않으면 git이 안 켜진다
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=timeout, creationflags=NO_WINDOW,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )
    return r.returncode, (r.stdout + r.stderr).strip()


def repos():
    seen = set()
    for d in sorted([*HOME.iterdir(), *EXTRA], key=lambda p: p.name.lower()):
        try:
            if not (d / ".git").exists():
                continue
            real = d.resolve()
        except OSError:
            continue
        if real in seen:
            continue
        if f"/{OWNER}/" in origin_url(d):
            seen.add(real)
            yield d


def origin_url(repo):
    """.git/config에서 origin 주소를 바로 읽는다. 윈도우는 git을 켜는 데만 몇십 초 걸릴 때가 있어서
    저장소 목록을 만들 때는 git을 부르지 않는다."""
    cfg = repo / ".git" / "config"
    try:
        if cfg.is_file():
            section = ""
            for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
                s = line.strip()
                if s.startswith("["):
                    section = s
                elif section == '[remote "origin"]' and s.replace(" ", "").startswith("url="):
                    return s.split("=", 1)[1].strip()
            return ""
    except OSError:
        return ""
    try:  # .git이 파일인 경우(worktree 등)만 git에 묻는다
        code, url = git(repo, "remote", "get-url", "origin", timeout=60)
        return url if code == 0 else ""
    except subprocess.TimeoutExpired:
        return ""


def vault_projects():
    """볼트 1. Project/ 안의 폴더 이름 (볼트 위치는 build_data.py와 같은 규칙)"""
    if os.environ.get("VAULT_PATH"):
        vault = Path(os.environ["VAULT_PATH"]).expanduser()
    elif WINDOWS:
        vault = Path(r"G:\내 드라이브\ObsidianVault")
    else:
        vault = HOME / "ObsidianVault"
    root = vault / "1. Project"
    try:
        return sorted(d.name for d in root.iterdir() if d.is_dir())
    except OSError:
        return []


def clone_new(have):
    """볼트에 프로젝트 폴더가 있고 GitHub에 저장소가 있는데 이 PC에 없는 것을 홈 폴더에 받는다.
    [(이름, 한 일, 문제면 True)]"""
    try:
        skip = json.loads(NOT_REPO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        skip = {}
    now = time.time()
    out = []
    for name in vault_projects():
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or name.lower() in have:
            continue  # 한글 폴더(저장소 아님) · 이미 있는 것
        if (HOME / name).exists():
            continue  # 같은 이름 폴더가 있으면 건드리지 않는다
        if now - skip.get(name, 0) < 86400:
            continue
        url = f"https://github.com/{OWNER}/{name}.git"
        code, _ = git(HOME, "ls-remote", "-q", url, timeout=60)
        if code:
            skip[name] = now
            continue
        if DRY:
            out.append((name, "새 프로젝트 → 받을 예정", False))
            continue
        code, msg = git(HOME, "clone", "-q", url, str(HOME / name), timeout=300)
        if code:
            out.append((name, f"새 프로젝트 받기 실패: {msg.splitlines()[-1] if msg else code}", True))
        else:
            skip.pop(name, None)
            out.append((name, "새 프로젝트 받음", False))
    try:
        NOT_REPO.write_text(json.dumps(skip, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    return out


def paseo_cmd():
    """paseo CLI 명령 (윈도우는 paseo.cmd가 한글 인자를 망가뜨려 node로 직접 부른다). 없으면 None"""
    node = shutil.which("node")
    script = Path(os.environ.get("APPDATA", "")) / "npm" / "node_modules" / "@getpaseo" / "cli" / "bin" / "paseo"
    if WINDOWS and node and script.exists():
        return [node, "--disable-warning=DEP0040", str(script)]
    exe = shutil.which("paseo")
    return [exe] if exe else None


def paseo_register(repo_list):
    """처음 보는 저장소에 Paseo 워크스페이스가 없으면 만든다 → Paseo 앱 목록에 보인다.
    [(이름, 한 일, 문제면 True)]. Paseo가 없거나 꺼져 있으면 조용히 넘어간다."""
    base = paseo_cmd()
    if not base:
        return []
    env = {k: v for k, v in os.environ.items() if not k.startswith("PASEO_")}

    def run(*args):
        return subprocess.run(base + list(args), stdin=subprocess.DEVNULL, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60, env=env, creationflags=NO_WINDOW)

    try:
        known = set(json.loads(PASEO_KNOWN.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        known = set()
    todo = [r for r in repo_list if str(r.resolve()) not in known]
    if not todo:
        return []
    r = run("workspace", "ls", "--json")
    if r.returncode:
        return []  # 데몬이 꺼져 있음 → 다음 번에
    have = {str(Path(w["cwd"]).resolve()) for w in json.loads(r.stdout or "[]") if w.get("cwd")}
    out = []
    for repo in todo:
        real = str(repo.resolve())
        if real not in have:
            if DRY:
                out.append((repo.name, "Paseo 목록에 올릴 예정", False))
                continue
            r = run("workspace", "create", "--isolation", "local", "--path", real,
                    "--title", "main", "--no-background", "--json")
            if r.returncode:
                out.append((repo.name, f"Paseo 목록에 올리기 실패: {(r.stderr or r.stdout).strip()[-200:]}", True))
                continue
            out.append((repo.name, "Paseo 목록에 올림", False))
        known.add(real)
    if not DRY:
        try:
            PASEO_KNOWN.write_text(json.dumps(sorted(known), ensure_ascii=False, indent=0), encoding="utf-8")
        except OSError:
            pass
    return out


def busy(repo):
    g = repo / ".git"
    return any((g / x).exists() for x in ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD"))


def sync(repo):
    """(무엇을 했는지, 문제면 True)"""
    if busy(repo):
        return "합치는 중(rebase/merge)이라 건너뜀", True
    code, branch = git(repo, "branch", "--show-current")
    if code or not branch:
        return "브랜치가 없음(detached)이라 건너뜀", True
    for _ in range(3):  # GitHub가 가끔 빈 응답을 준다 → 잠깐 쉬고 다시
        code, out = git(repo, "fetch", "-q", "--prune", "origin", timeout=180)
        if code == 0:
            break
        time.sleep(5)
    if code:
        return f"받기 실패: {out.splitlines()[-1] if out else code}", True
    if git(repo, "rev-parse", "-q", "--verify", "HEAD")[0]:
        return "", False  # 커밋이 하나도 없는 빈 저장소
    up = f"origin/{branch}"
    if git(repo, "rev-parse", "-q", "--verify", up)[0]:
        # GitHub에 없는 브랜치는 올리지 않는다(공개 저장소일 수도 있다). 올릴지는 사람이 정한다.
        return f"'{branch}' 브랜치는 이 PC에만 있음 → 올리지 않음", False
    _, counts = git(repo, "rev-list", "--left-right", "--count", f"HEAD...{up}")
    ahead, behind = (int(x) for x in counts.split())
    if not ahead and not behind:
        return "", False
    dirty = bool(git(repo, "status", "--porcelain", "--untracked-files=no")[1])
    if DRY:
        return f"올릴 커밋 {ahead} · 받을 커밋 {behind}{' · 고치던 파일 있음' if dirty else ''}", False

    if behind and not ahead:
        code, out = git(repo, "merge", "-q", "--ff-only", up)
        if code:
            return f"받을 커밋 {behind}개가 고치던 파일과 겹쳐 못 받음 → 커밋하거나 되돌린 뒤 다시", True
        return f"받음 {behind}", False

    if behind and ahead:
        if dirty:
            return f"양쪽에 다른 커밋(내 {ahead} · GitHub {behind}) + 고치던 파일 → 직접 합치기", True
        code, out = git(repo, "rebase", "-q", up)
        if code:
            git(repo, "rebase", "--abort")
            return f"양쪽에 다른 커밋이 같은 곳을 고쳐서 못 합침(내 {ahead} · GitHub {behind}) → 직접 합치기", True
    code, out = git(repo, "push", "-q", "origin", branch, timeout=180)
    if code:
        return f"올리기 실패: {out.splitlines()[-1] if out else code}", True
    return (f"받음 {behind} · 올림 {ahead}" if behind else f"올림 {ahead}"), False


def serve_ports():
    """리눅스: tailscale-serve.sh 의 폰 주소 중 안 열린 것만 연다 (스크립트에 새 줄을 넣으면 다음 동기화 때 열린다)."""
    if WINDOWS or DRY:
        return []
    script = HERE / "tailscale-serve.sh"
    if not script.is_file():
        return []
    m = re.search(r"<<'EOF'\n(.*?)\nEOF", script.read_text(encoding="utf-8"), re.S)
    want = [ln.split() for ln in (m.group(1).splitlines() if m else []) if len(ln.split()) == 2]
    r = subprocess.run(["tailscale", "serve", "status", "--json"], stdin=subprocess.DEVNULL,
                       capture_output=True, text=True, timeout=20)
    have = set((json.loads(r.stdout or "{}").get("TCP") or {}).keys()) if r.returncode == 0 else set()
    out = []
    for https, local in want:
        if https in have:
            continue
        r = subprocess.run(["tailscale", "serve", "--bg", f"--https={https}", f"http://127.0.0.1:{local}"],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30)
        ok = r.returncode == 0
        out.append((HOME / f"폰 주소 {https}", "열었어요" if ok else f"못 열었어요: {(r.stderr or r.stdout).strip()[:200]}", not ok))
    return out


def notify(text):
    if WINDOWS:
        return  # 윈도우는 대시보드 카드 · logs/repo-sync-problems.txt 로 본다
    try:
        subprocess.run(["notify-send", "저장소 동기화: 손볼 것 있음", text], timeout=10)
    except (OSError, subprocess.SubprocessError):
        pass


def main():
    LOG_DIR.mkdir(exist_ok=True)
    lock = LOG_DIR / "repo-sync.lock"
    try:  # 한 번에 하나만. 30분 넘은 잠금은 죽은 것으로 본다
        if lock.exists() and time.time() - lock.stat().st_mtime < 1800:
            print("이미 동기화 중이에요.")
            return 0
        lock.write_text(str(os.getpid()))
        lines, problems = [], []

        def one(repo):
            try:
                return repo, *sync(repo)
            except subprocess.TimeoutExpired:
                return repo, "시간 초과(네트워크 확인)", True

        all_repos = list(repos())
        with ThreadPoolExecutor(max_workers=3) as pool:  # 저장소끼리는 따로라 같이 돌려도 된다
            results = list(pool.map(one, all_repos))
        try:
            have = {r.name.lower() for r in all_repos} | {r.resolve().name.lower() for r in all_repos}
            results += [(HOME / n, what, bad) for n, what, bad in clone_new(have)]
        except Exception as e:  # 새 프로젝트 받기가 망가져도 동기화는 그대로
            results.append((HOME / "새 프로젝트 받기", f"오류: {e}", True))
        try:
            results += [(HOME / n, what, bad) for n, what, bad in paseo_register(list(repos()))]
        except Exception as e:  # Paseo 쪽이 망가져도 동기화는 그대로
            results.append((HOME / "Paseo 목록", f"오류: {e}", True))
        try:
            results += serve_ports()
        except Exception as e:  # 폰 주소 열기가 망가져도 동기화는 그대로
            results.append((HOME / "폰 주소", f"오류: {e}", True))
        if not DRY:
            try:  # 받은 커밋까지 넣어 볼트 「버그 수정 기록」 달력을 다시 만든다 (쓰는 PC에서만)
                import bug_calendar
                bug_calendar.run(quiet=True)
            except Exception as e:  # 달력이 망가져도 동기화는 그대로
                results.append((HOME / "버그 수정 달력", f"오류: {e}", True))
        for repo, what, bad in results:
            if what:
                line = f"{repo.name}: {what}"
                lines.append(line)
                (problems if bad else []).append(line)
                print(("  ! " if bad else "    ") + line)
        stamp = time.strftime("%Y-%m-%d %H:%M:%S")
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"===== {stamp} {'(dry-run) ' if DRY else ''}{len(lines)}건\n" + "".join(l + "\n" for l in lines))
        if not DRY:
            if problems:
                PROBLEMS.write_text(f"{stamp}\n" + "\n".join(problems) + "\n", encoding="utf-8")
                notify("\n".join(problems[:5]))
            elif PROBLEMS.exists():
                PROBLEMS.unlink()
        if not lines:
            print("모두 GitHub와 같아요.")
        return 1 if problems else 0
    finally:
        try:
            if lock.exists() and lock.read_text().strip() == str(os.getpid()):
                lock.unlink()
        except OSError:
            pass


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:  # 창 없이 돌 때도 원인이 남게
        import traceback
        LOG_DIR.mkdir(exist_ok=True)
        with LOG.open("a", encoding="utf-8") as f:
            f.write(f"===== {time.strftime('%Y-%m-%d %H:%M:%S')} 오류\n{traceback.format_exc()}")
        PROBLEMS.write_text("repo_sync.py 오류 — logs/repo-sync.log 맨 아래 참고\n", encoding="utf-8")
        sys.exit(2)
