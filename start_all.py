"""프로젝트 서버를 한 번에 켠다. 윈도우는 start-all.cmd, 리눅스는 ./start-all.sh로 실행한다.

- 한 번 누르면 모든 프로젝트 서버를 다시 연다: 켜져 있는 서버는 끄고 새 코드로 다시 켠다.
  (켜진 서버는 옛 코드로 돌기 때문. 서버가 하던 작업은 끊긴다.)
- `--keep` — 예전처럼 켜진 서버는 그대로 두고 꺼진 것만 켠다 (PC가 켜질 때 autostart.sh가 쓴다).
- `start_all.py 이름 …` — 그 서버만 다시 연다 (예: python start_all.py trendblog).
- 서버마다 최소화된 창이 하나씩 뜬다. 그 창을 닫으면 그 서버만 꺼진다.
- 새 프로젝트는 아래 SITES에 한 줄 더하면 된다.
"""

import json
import os
import re
import signal
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

HOME = Path.home()
DASHBOARD_PORT = 8766
WAIT_SECONDS = 60
STOP_SECONDS = 10  # 끄라고 한 뒤 이만큼 기다렸다가 강제로 끈다
ADMIN_PORT = 8777 if os.name == "nt" else 8778  # 폰 주소는 둘 다 https 8777

# (이름, 포트, 홈 폴더 아래 위치, 켜는 명령, 환경변수)
SITES = [
    ("whatareaidoing", DASHBOARD_PORT, "whatareaidoing", "python serve.py", {}),
    ("motionzip", 8765, "motionzip", "python server.py --no-browser", {}),
    ("trendblog", 8770, "trendblog", "python server.py", {"TRENDBLOG_MODE": "auto"}),
    ("makeshort", 8771, "makeshort", "python server.py", {"MAKESHORT_MODE": "auto"}),
    ("higsmake", 8772, "higsmake", "python server.py", {"HIGSMAKE_MODE": "auto"}),
    ("makelong", 8773, "makelong", "python server.py", {"MAKELONG_MODE": "auto"}),
    ("makemusic", 8774, "makemusic", "python server.py", {}),
    ("writebetter", 8775, "writebetter", "python server.py", {"WRITEBETTER_MODE": "auto"}),
    ("skillwrite", 5000, "skillwrite", "python app.py", {}),
    # 리눅스는 `tailscale serve`가 Tailscale IP의 8777을 잡고 있어서(0.0.0.0에 여는 서버와 부딪힘) 8778에서 켠다
    ("adminoneroom", ADMIN_PORT, "adminoneroom", "python server.py --no-browser", {"ADMIN_PORT": str(ADMIN_PORT)}),
    ("projectmerge", 8800, "projectmerge", "python server.py", {}),
    ("moneylink", 8811, "moneylink", "python -m http.server 8811 --bind 127.0.0.1", {}),
    ("skillallabout", 8821, "skillallabout", "python -m http.server 8821 --bind 127.0.0.1", {}),
    ("detailpagemaker", 8831, "OneDrive/문서/GitHub/detailpagemaker" if os.name == "nt" else "detailpagemaker", "python -m http.server 8831 --bind {ts}", {}),
    ("makeup", 8841, "makeup", "python -m http.server 8841 --bind {ts}", {}),
    ("stock", 3001, "stock", "{venv_python} app.py", {"PORT": "3001"}),
    ("reaallabout", 5173, "reaallabout", "npm run dev -- --open false", {}),
    ("myfolder", 5174, "myfolder/my-app", "npm run dev", {}),
    ("writebase", 5077, "writebase", "python app.py", {}),
    ("allaboutdeploy", 8780, "allaboutdeploy", "python app.py", {}),
    ("templitselec", 8030, "templitselec", "python tools/server.py --no-open", {}),
    ("gitcontrol", 8850, "gitcontrol", "python server.py --no-browser", {}),  # 127.0.0.1만, 폰은 https 8850
    ("stylemake", 8851, "stylemake", "python server.py --no-browser", {}),  # 127.0.0.1만, 폰은 https 8851
    ("paseocont", 8860, "paseocont", "python server.py", {}),  # 127.0.0.1만, 폰은 https 8860
    ("업무분석", 8790, "업무분석", "python server.py", {}),  # 교통사건 검토 — 127.0.0.1만, 폰은 https 8790
    ("freesearch", 8880, "freesearch", "python server.py", {}),  # AI 툴 무료 행사 · 특가 — 127.0.0.1만, 폰은 https 8880
    ("changehuman", 8890, "changehuman", "python server.py", {}),  # 변화는 인생이다 — 127.0.0.1만, 폰은 https 8890
    ("utubsearch", 8897, "utubsearch", "python -m http.server 8897 --bind 127.0.0.1", {}),  # AI 유튜브 20선 — 127.0.0.1만, 폰은 https 8897
    ("settingcom", 8870, "settingcom", "python server.py --no-browser", {}),  # 두 PC 설정 지도 — 127.0.0.1만, 폰은 https 8870
]


WINDOWS = os.name == "nt"
LOG_DIR = Path(__file__).resolve().parent / "logs"  # 리눅스: 서버별 기록 파일


def tailscale_ip():
    """폰 주소용 Tailscale IP. 일부 서버는 이 IP에만 열린다. PC마다 달라서 직접 물어본다."""
    try:
        r = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True, timeout=5)
        ip = r.stdout.strip().splitlines()[0] if r.returncode == 0 and r.stdout.strip() else ""
    except (OSError, subprocess.SubprocessError):
        ip = ""
    return ip or ("100.106.67.91" if WINDOWS else "127.0.0.1")


TAILSCALE_IP = tailscale_ip()


def real_command(command, folder):
    """{ts} · {venv_python} 자리를 채운다. 리눅스에서는 python을 그 폴더의 .venv 파이썬
    (setup-linux.sh가 만든다)으로, 없으면 python3로 바꾼다."""
    venv_python = r".venv\Scripts\python.exe" if WINDOWS else ".venv/bin/python"
    command = command.replace("{ts}", TAILSCALE_IP).replace("{venv_python}", venv_python)
    if not WINDOWS and command.startswith("python "):
        python = ".venv/bin/python" if (HOME / folder / ".venv/bin/python").exists() else "python3"
        command = python + command[len("python"):]
    return command


def is_on(port, command=""):
    # Tailscale IP는 그 IP에만 여는 서버만 확인한다. 다른 포트는 `tailscale serve`가
    # 그 IP에서 늘 받고 있어서, 서버가 꺼져 있어도 켜진 것처럼 보인다.
    hosts = [TAILSCALE_IP] if "{ts}" in command else ["127.0.0.1"]
    for host in hosts:
        with socket.socket() as s:
            s.settimeout(0.5)
            if s.connect_ex((host, port)) == 0:
                return True
    return False


# ---------- 켜진 서버 끄기 ----------

def _listeners_linux(port):
    """그 포트에서 받고 있는 내 프로세스 번호들. (tailscaled 같은 남의 프로세스는 ss가 번호를 안 보여 줘서 빠진다)"""
    try:
        out = subprocess.run(["ss", "-ltnpH", f"sport = :{port}"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    return {int(m) for m in re.findall(r"pid=(\d+)", out)}


def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def _stop_linux(name, port):
    groups = set()
    pid_file = LOG_DIR / f"{name}.pid"
    if pid_file.exists():  # start-all이 켠 서버: 그 묶음(프로세스 그룹) 번호
        try:
            pid = int(pid_file.read_text().strip())
            if _alive(pid):
                groups.add(os.getpgid(pid))
        except (ValueError, OSError):
            pass
    for pid in _listeners_linux(port):  # 다른 방법으로 켠 서버도 포트로 찾는다
        try:
            groups.add(os.getpgid(pid))
        except OSError:
            pass
    groups.discard(os.getpgrp())  # 이 스크립트 자신은 끄지 않는다
    groups = {g for g in groups if g > 1}
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for g in groups:
            try:
                os.killpg(g, sig)
            except OSError:
                pass
        deadline = time.time() + STOP_SECONDS
        while time.time() < deadline and _listeners_linux(port):
            time.sleep(0.3)
        if not _listeners_linux(port):
            break
    pid_file.unlink(missing_ok=True)


_win_procs = None


def _windows_processes():
    """윈도우 프로세스 목록 {번호: (부모 번호, 명령줄)} — 한 번만 읽는다."""
    global _win_procs
    if _win_procs is None:
        _win_procs = {}
        ps = ("Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,CommandLine"
              " | ConvertTo-Json -Compress")
        try:
            out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                                 capture_output=True, text=True, timeout=60, encoding="utf-8", errors="replace").stdout
            for p in json.loads(out or "[]"):
                _win_procs[p["ProcessId"]] = (p.get("ParentProcessId"), p.get("CommandLine") or "")
        except (OSError, subprocess.SubprocessError, ValueError):
            pass
    return _win_procs


def _listeners_windows(port):
    """그 포트에서 받고 있는 프로세스 번호들 (netstat 글자는 윈도우 언어마다 달라서 PowerShell로 묻는다)"""
    ps = (f"Get-NetTCPConnection -State Listen -LocalPort {port} -ErrorAction SilentlyContinue"
          " | Select-Object -ExpandProperty OwningProcess")
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                             capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return set()
    return {int(x) for x in out.split() if x.isdigit() and x != "0"}


def _stop_windows(name, port):
    procs = _windows_processes()
    mark = f"title {name} {port}"  # start-all이 띄운 창(cmd /k title 이름 포트 & …)
    for pid in _listeners_windows(port):
        target, cur = pid, pid
        for _ in range(6):  # 위로 올라가며 start-all이 띄운 창을 찾는다 → 창째로 끈다
            parent, cmdline = procs.get(cur, (None, ""))
            if mark in cmdline:
                target = cur
                break
            if not parent:
                break
            cur = parent
        subprocess.run(["taskkill", "/PID", str(target), "/T", "/F"], capture_output=True)
    deadline = time.time() + STOP_SECONDS
    while time.time() < deadline and _listeners_windows(port):
        time.sleep(0.3)


def stop(name, port):
    _stop_windows(name, port) if WINDOWS else _stop_linux(name, port)


def start(name, port, folder, command, env):
    command = real_command(command, folder)
    if WINDOWS:
        window = subprocess.STARTUPINFO()
        window.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        window.wShowWindow = 7  # 최소화, 지금 쓰는 창은 그대로
        subprocess.Popen(
            f"cmd /k title {name} {port} & {command}",
            cwd=HOME / folder,
            env={**os.environ, **env},
            startupinfo=window,
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )
        return
    # 리눅스: 창 없이 뒤에서 켜고, 출력은 logs/<이름>.log에 남긴다. 이 창을 닫아도 계속 켜져 있다.
    LOG_DIR.mkdir(exist_ok=True)
    log = open(LOG_DIR / f"{name}.log", "ab")
    proc = subprocess.Popen(
        command,
        shell=True,
        cwd=HOME / folder,
        env={**os.environ, **env},
        stdin=subprocess.DEVNULL,
        stdout=log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    # stop-all.sh가 이 번호로 서버 묶음(프로세스 그룹)을 끈다
    (LOG_DIR / f"{name}.pid").write_text(str(proc.pid))


def main(argv):
    keep = "--keep" in argv
    only = [a for a in argv if not a.startswith("-")]
    unknown = [n for n in only if n not in {s[0] for s in SITES}]
    if unknown:
        print("그런 서버가 없어요: " + ", ".join(unknown))
        return 2
    sites = [s for s in SITES if not only or s[0] in only]
    waiting = []
    failed = []
    dashboard_was_on = is_on(DASHBOARD_PORT)
    restarted_dashboard = False
    for name, port, folder, command, env in sites:
        if is_on(port, command) and keep:
            print(f"  이미 켜짐  {name} ({port})")
        elif not (HOME / folder).is_dir():
            print(f"  폴더 없음  {name} ({HOME / folder})")
            failed.append(name)
        else:
            if is_on(port, command):
                print(f"  끄는 중    {name} ({port})")
                stop(name, port)
                if is_on(port, command):
                    print(f"  안 꺼짐    {name} ({port}) - 다른 프로그램이 이 포트를 잡고 있어요")
                    failed.append(name)
                    continue
                restarted_dashboard |= port == DASHBOARD_PORT
            start(name, port, folder, command, env)
            waiting.append((name, port, command))

    deadline = time.time() + WAIT_SECONDS
    while waiting and time.time() < deadline:
        for site in [s for s in waiting if is_on(s[1], s[2])]:
            print(f"  켰음       {site[0]} ({site[1]})")
            waiting.remove(site)
        time.sleep(0.5)

    for name, port, _ in waiting:
        where = f"작업 표시줄의 '{name} {port}' 창" if WINDOWS else f"logs/{name}.log 파일"
        print(f"  안 켜짐    {name} ({port}) - {where}에서 오류를 확인하세요")
        failed.append(name)

    # 대시보드를 새로(또는 다시) 켠 경우에는 serve.py가 브라우저를 연다
    if dashboard_was_on and not restarted_dashboard and not only:
        webbrowser.open(f"http://127.0.0.1:{DASHBOARD_PORT}")
    print(f"\n{len(sites) - len(failed)}/{len(sites)}개 켜져 있어요. 이 창은 닫아도 됩니다.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
