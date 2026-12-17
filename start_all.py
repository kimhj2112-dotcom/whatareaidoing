"""프로젝트 서버를 한 번에 켠다. start-all.cmd를 더블클릭하면 실행된다.

- 이미 켜진 서버는 건너뛴다. 여러 번 눌러도 두 개씩 켜지지 않는다.
- 서버마다 최소화된 창이 하나씩 뜬다. 그 창을 닫으면 그 서버만 꺼진다.
- 새 프로젝트는 아래 SITES에 한 줄 더하면 된다.
"""

import os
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
    ("adminoneroom", 8777, "adminoneroom", "python server.py --no-browser", {}),
    ("projectmerge", 8800, "projectmerge", "python server.py", {}),
    ("moneylink", 8811, "moneylink", "python -m http.server 8811 --bind 127.0.0.1", {}),
    ("skillallabout", 8821, "skillallabout", "python -m http.server 8821 --bind 127.0.0.1", {}),
    ("detailpagemaker", 8831, r"OneDrive\문서\GitHub\detailpagemaker", "python -m http.server 8831 --bind 100.106.67.91", {}),
    ("makeup", 8841, "makeup", "python -m http.server 8841 --bind 100.106.67.91", {}),
    ("stock", 3001, "stock", r".venv\Scripts\python.exe app.py", {"PORT": "3001"}),
    ("reaallabout", 5173, "reaallabout", "npm run dev -- --open false", {}),
    ("myfolder", 5174, r"myfolder\my-app", "npm run dev", {}),
    ("writebase", 5077, "writebase", "python app.py", {}),
    ("allaboutdeploy", 8780, "allaboutdeploy", "python app.py", {}),
    ("templitselec", 8030, "templitselec", "python tools/server.py --no-open", {}),
]


TAILSCALE_IP = "100.106.67.91"  # 폰 주소용. 일부 서버는 이 IP에만 열린다


def is_on(port, command=""):
    # Tailscale IP는 그 IP에만 여는 서버만 확인한다. 다른 포트는 `tailscale serve`가
    # 그 IP에서 늘 받고 있어서, 서버가 꺼져 있어도 켜진 것처럼 보인다.
    hosts = [TAILSCALE_IP] if TAILSCALE_IP in command else ["127.0.0.1"]
    for host in hosts:
        with socket.socket() as s:
            s.settimeout(0.5)
            if s.connect_ex((host, port)) == 0:
                return True
    return False


def start(name, port, folder, command, env):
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


def main():
    waiting = []
    failed = []
    dashboard_was_on = is_on(DASHBOARD_PORT)
    for name, port, folder, command, env in SITES:
        if is_on(port, command):
            print(f"  이미 켜짐  {name} ({port})")
        elif not (HOME / folder).is_dir():
            print(f"  폴더 없음  {name} ({HOME / folder})")
            failed.append(name)
        else:
            start(name, port, folder, command, env)
            waiting.append((name, port, command))

    deadline = time.time() + WAIT_SECONDS
    while waiting and time.time() < deadline:
        for site in [s for s in waiting if is_on(s[1], s[2])]:
            print(f"  켰음       {site[0]} ({site[1]})")
            waiting.remove(site)
        time.sleep(0.5)

    for name, port, _ in waiting:
        print(f"  안 켜짐    {name} ({port}) - 작업 표시줄의 '{name} {port}' 창에서 오류를 확인하세요")
        failed.append(name)

    if dashboard_was_on:  # 새로 켠 경우에는 serve.py가 브라우저를 연다
        webbrowser.open(f"http://127.0.0.1:{DASHBOARD_PORT}")
    print(f"\n{len(SITES) - len(failed)}/{len(SITES)}개 켜져 있어요. 이 창은 닫아도 됩니다.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
