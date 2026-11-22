"""대시보드를 내 PC에서 연다.

    python serve.py

- 브라우저가 http://127.0.0.1:8766 로 저절로 열린다.
- 페이지가 data.json을 부를 때마다 볼트 노트를 다시 읽는다.
  → 노트를 고치거나 프로젝트 폴더를 추가하면, 페이지가 1분 안에(또는 새로고침하면 바로) 따라온다.
- 이 창(터미널)을 닫거나 Ctrl+C를 누르면 꺼진다. 늘 떠 있는 작업은 아니다.
- 내 PC 안(127.0.0.1)에서만 열린다. 같은 와이파이의 다른 기기에서는 보이지 않는다.
- 프로젝트 카드를 누르면 이 서버가 Claude Code 창(터미널)을 볼트 폴더에서 바로 띄운다.
  브라우저 링크 등록 · 허용 단계가 필요 없다. Claude Code(CLI)만 설치돼 있으면 된다.
"""

import http.server
import shutil
import subprocess
from urllib.parse import urlparse, parse_qs
import json
import os
import socketserver
import sys
import threading
import webbrowser
from pathlib import Path

# 윈도우 터미널에서 한글이 깨지지 않게
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except AttributeError:
    pass

import build_data

PORT = 8766  # 11-22: 옛날 serve.py(8765)와 부딪히지 않게 바꿈
HERE = Path(__file__).resolve().parent


def find_claude():
    """claude 실행 파일 위치. 설치 직후 PATH가 아직 안 바뀐 터미널도 고려해 기본 설치 위치도 본다."""
    found = shutil.which("claude")
    if found:
        return found
    for p in (Path.home() / ".local" / "bin" / "claude.exe", Path.home() / ".local" / "bin" / "claude"):
        if p.exists():
            return str(p)
    return None


def claude_prompt(name):
    return (
        f"옵시디언 프로젝트 「{name}」를 이어서 하자.\n"
        f"폴더: {build_data.PROJECT_DIR}\\{name}\n"
        "이 폴더의 _카드.md · 할 일.md · 가장 최근 진행 기록을 읽고,\n"
        "지금 상태와 다음 할 일을 3줄로 정리해 줘. 노트는 내가 시키기 전에는 고치지 마."
    )


def open_claude(name):
    """프로젝트 이름을 받아 Claude Code 창을 연다. (성공 여부, 메시지)"""
    vault = Path(build_data.VAULT)
    project_root = vault / build_data.PROJECT_DIR
    names = {p.name for p in project_root.iterdir() if p.is_dir()} if project_root.is_dir() else set()
    if name not in names:  # 실제 프로젝트 폴더 이름만 받는다
        return False, "그런 프로젝트 폴더가 없어요."
    exe = find_claude()
    if not exe:
        return False, "Claude Code가 설치되어 있지 않아요. README의 '처음 한 번만 준비'를 봐 주세요."
    args = [exe, claude_prompt(name)]
    if os.name == "nt":
        subprocess.Popen(args, cwd=str(vault), creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        subprocess.Popen(args, cwd=str(vault))
    return True, "Claude Code 창을 열었어요."


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def do_GET(self):
        if self.path.split("?")[0] == "/data.json":
            try:
                build_data.build()
            except SystemExit as e:  # 볼트를 못 찾은 경우
                body = json.dumps({"error": str(e)}, ensure_ascii=False).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(body)
                return
        super().do_GET()

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        url = urlparse(self.path)
        # 다른 웹사이트가 몰래 부르지 못하게: 이 대시보드만 붙이는 헤더가 있어야 한다
        if url.path != "/open" or self.headers.get("X-Dashboard") != "1":
            self.send_json(403, {"ok": False, "message": "허용되지 않은 요청이에요."})
            return
        name = parse_qs(url.query).get("project", [""])[0]
        try:
            ok, msg = open_claude(name)
        except Exception as e:  # 실행 실패
            ok, msg = False, f"Claude Code를 열지 못했어요: {e}"
        self.send_json(200 if ok else 400, {"ok": ok, "message": msg})

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass  # 터미널을 조용하게


def main():
    os.chdir(HERE)
    url = f"http://127.0.0.1:{PORT}"
    # 윈도우에서 reuse를 켜면 같은 번호에 서버 두 개가 붙을 수 있다 → 끈다
    socketserver.ThreadingTCPServer.allow_reuse_address = os.name != "nt"
    try:
        httpd = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print(f"이미 켜져 있어요. 브라우저로 {url} 를 엽니다.")
        print("새로 켜고 싶으면: 열려 있는 터미널을 모두 닫고(VS Code 터미널 휴지통 아이콘) 다시 python serve.py")
        webbrowser.open(url)
        return
    with httpd:
        print(f"대시보드: {url}   (끄려면 Ctrl+C)")
        if not find_claude():
            print("※ Claude Code가 아직 없어요. 카드를 눌러도 창이 안 열려요 (README 참고).")
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n껐어요.")


if __name__ == "__main__":
    main()
