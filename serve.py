"""대시보드를 내 PC에서 연다.

    python serve.py

- 브라우저가 http://127.0.0.1:8765 로 저절로 열린다.
- 페이지가 data.json을 부를 때마다 볼트 노트를 다시 읽는다.
  → 노트를 고치거나 프로젝트 폴더를 추가하면, 페이지가 1분 안에(또는 새로고침하면 바로) 따라온다.
- 이 창(터미널)을 닫거나 Ctrl+C를 누르면 꺼진다. 늘 떠 있는 작업은 아니다.
- 내 PC 안(127.0.0.1)에서만 열린다. 같은 와이파이의 다른 기기에서는 보이지 않는다.
"""

import http.server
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

PORT = 8765
HERE = Path(__file__).resolve().parent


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

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        pass  # 터미널을 조용하게


def main():
    os.chdir(HERE)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as httpd:
        url = f"http://127.0.0.1:{PORT}"
        print(f"대시보드: {url}   (끄려면 Ctrl+C)")
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n껐어요.")


if __name__ == "__main__":
    main()
