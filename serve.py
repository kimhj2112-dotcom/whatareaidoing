"""대시보드를 내 PC에서 연다.

    python serve.py

- 브라우저가 http://127.0.0.1:8766 로 저절로 열린다.
- 페이지가 data.json을 부를 때마다 볼트 노트를 다시 읽는다.
  → 노트를 고치거나 프로젝트 폴더를 추가하면, 페이지가 1분 안에(또는 새로고침하면 바로) 따라온다.
- 이 창(터미널)을 닫거나 Ctrl+C를 누르면 꺼진다. 늘 떠 있는 작업은 아니다.
- 내 PC 안(127.0.0.1)에서만 열린다. 폰에서는 Tailscale(`tailscale serve`)을 거쳐 본다.
- 프로젝트 카드의 「Claude 대화」를 누르면 이 서버가 Paseo에 Claude 에이전트(볼트 폴더)를 연다.
  대화는 Paseo 앱(PC · 폰)에서 이어 간다. 같은 프로젝트를 다시 누르면 새로 만들지 않는다.
- 📷 할 일 사진 · 문서를 올리면 Claude(`claude -p`)가 읽어 프로젝트별 할 일로 나누고,
  곧바로 그 프로젝트의 Paseo 대화로 각각 전달한다 (photo_tasks.py). 리눅스 PC(rea)의 Paseo를 먼저 쓰고,
  그 프로젝트 워크스페이스(저장소 폴더)에서 연다 — 리눅스 PC에 못 닿으면 이 PC의 Paseo로. 대화는 auto 모드로
  스스로 진행하고, 결제 관련 일만 멈춰서 사용자 승인을 받는다.
"""

import http.server
import shutil
import subprocess
from urllib.parse import urlparse, parse_qs, unquote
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
import photo_tasks
import gemini_gate

PORT = 8766  # 11-22: 옛날 serve.py(8765)와 부딪히지 않게 바꿈
HERE = Path(__file__).resolve().parent


AGENT_LABEL = "source=dashboard"  # 대시보드가 만든 Paseo 에이전트 표시
TASK_MODE = "auto"  # 사진 · 문서로 보낸 할 일: Claude auto 모드로 스스로 진행 (결제만 승인 — photo_tasks.APPROVAL_RULE)
# 사진 · 문서로 보낸 할 일은 리눅스 PC(rea)의 Paseo에서 먼저 돈다 — 그 프로젝트 워크스페이스(저장소 폴더)에서.
# 리눅스 PC에서는 이 PC 데몬(None), 윈도우 PC에서는 Tailscale로 리눅스 데몬에 붙는다.
# 다른 주소를 쓰려면 환경변수 TASK_PASEO_HOST, 리눅스 PC에 못 닿으면 이 PC의 Paseo로 보낸다.
TASK_HOST = os.environ.get("TASK_PASEO_HOST") or ("wss://rea.tail2e5475.ts.net:6767" if os.name == "nt" else None)


def find_paseo():
    """paseo CLI를 부를 명령 목록. 윈도우의 paseo.cmd는 줄바꿈 · 한글 인자를 망가뜨려서
    node로 paseo 스크립트를 직접 부른다."""
    node = shutil.which("node")
    script = Path(os.environ.get("APPDATA", "")) / "npm" / "node_modules" / "@getpaseo" / "cli" / "bin" / "paseo"
    if node and script.exists():
        return [node, "--disable-warning=DEP0040", str(script)]
    exe = shutil.which("paseo")
    return [exe] if exe else None


def paseo(args, timeout=60, host=None):
    """paseo 명령을 돌리고 JSON 결과를 돌려준다. host가 있으면 그 PC의 Paseo 데몬에 붙는다."""
    base = find_paseo()
    if not base:
        raise RuntimeError("Paseo CLI가 없어요. (npm install -g @getpaseo/cli)")
    # serve.py가 Paseo 에이전트의 터미널 안에서 켜졌으면 그 에이전트의 하위 작업으로 붙고
    # --cwd도 무시된다 → 에이전트 표시 변수는 빼고 부른다
    env = {k: v for k, v in os.environ.items()
           if k not in ("PASEO_AGENT_ID", "PASEO_WORKSPACE_ID", "PASEO_AGENT_CWD")}
    r = subprocess.run(
        base + args + ["--json"] + (["--host", host] if host else []), capture_output=True, text=True, encoding="utf-8", env=env,
        errors="replace", timeout=timeout,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:] or "paseo 실행 실패")
    return json.loads(r.stdout)


def agent_title(name):
    return f"대시보드 · {name}"


def claude_prompt(name):
    return (
        f"옵시디언 프로젝트 「{name}」를 이어서 하자.\n"
        f"폴더: {Path(build_data.PROJECT_DIR) / name}\n"
        "먼저 볼트의 CLAUDE.md를 읽고, 이 폴더의 _카드.md · 할 일.md · 가장 최근 진행 기록을 읽은 뒤\n"
        "지금 상태와 다음 할 일을 3줄로 정리해 줘. 노트는 내가 시키기 전에는 고치지 마."
    )


def project_names():
    """볼트 1. Project/ 안의 실제 프로젝트 폴더 이름들"""
    root = Path(build_data.VAULT) / build_data.PROJECT_DIR
    return sorted(p.name for p in root.iterdir() if p.is_dir()) if root.is_dir() else []


def find_agent(title, host=None):
    """대시보드가 연 Paseo 에이전트 중 제목이 같은 것 (없으면 None)"""
    for agent in paseo(["ls", "-g", "--label", AGENT_LABEL], host=host):
        if agent.get("name") == title:
            return agent
    return None


def start_agent(name, prompt, mode="default", host=None, cwd=None):
    paseo([
        "run", "--no-wait", "--provider", "claude", "--mode", mode,
        "--title", agent_title(name), "--label", AGENT_LABEL, "--cwd", cwd or str(Path(build_data.VAULT)),
        prompt,
    ], timeout=120, host=host)


REPO_OF = {"프로젝트 대시보드": "whatareaidoing"}  # 볼트 폴더 이름과 저장소 이름이 다른 프로젝트


def task_place(name, host):
    """할 일을 돌릴 곳: (저장소 폴더, 볼트 폴더) — 그 PC의 Paseo 워크스페이스 목록에서 찾는다.
    프로젝트 이름과 같은 워크스페이스(Paseo 프로젝트)가 있으면 그 폴더, 없으면 볼트 폴더."""
    name = REPO_OF.get(name, name)
    spaces = paseo(["workspace", "ls"], timeout=60, host=host) or []
    vault = next((w["cwd"] for w in spaces if w.get("project") == "ObsidianVault" and w.get("cwd")), None)
    if not vault:
        vault = str(Path(build_data.VAULT)) if not host else None
    def tail(path):
        return path.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1].lower()
    repo = next((w["cwd"] for w in spaces
                 if w.get("cwd") and (str(w.get("project", "")).lower() == name.lower() or tail(w["cwd"]) == name.lower())
                 and "/.paseo/" not in w["cwd"].replace("\\", "/")), None)
    return repo, vault


def open_paseo(name):
    """프로젝트 이름을 받아 Paseo에 Claude 에이전트를 연다. (성공 여부, 메시지)
    같은 프로젝트로 이미 연 에이전트가 있으면 새로 만들지 않고 그 대화를 쓴다."""
    if name not in project_names():  # 실제 프로젝트 폴더 이름만 받는다
        return False, "그런 프로젝트 폴더가 없어요."

    title = agent_title(name)
    if find_agent(title):
        return True, f"Paseo에 이미 열린 대화가 있어요 — 「{title}」"
    start_agent(name, claude_prompt(name))
    return True, f"Paseo에 Claude 대화를 열었어요 — 「{title}」"


def send_tasks(name, tasks):
    """할 일 목록을 그 프로젝트의 Paseo 대화로 보낸다. 리눅스 PC(TASK_HOST)를 먼저 쓰고,
    닿지 않으면 이 PC의 Paseo로 보낸다. 대화가 있으면 거기에 이어서(돌고 있으면 끝난 뒤 차례로),
    없으면 그 프로젝트 워크스페이스(저장소 폴더)에서 새로 연다. (성공 여부, 메시지)"""
    if name not in project_names():
        return False, f"「{name}」 — 그런 프로젝트 폴더가 없어요."
    tasks = [t.strip() for t in tasks if t and t.strip()]
    if not tasks:
        return False, f"「{name}」 — 보낼 할 일이 없어요."
    hosts = [TASK_HOST, None] if TASK_HOST else [None]
    error = None
    for host in hosts:
        where = "리눅스 PC" if host else ("이 PC" if os.name == "nt" else "리눅스 PC(이 PC)")
        try:
            ok, msg = send_tasks_to(name, tasks, host)
            note = " (리눅스 PC에 닿지 못해 이 PC로)" if error else ""
            return ok, f"{where} · {msg}{note}"
        except (RuntimeError, ValueError, OSError, subprocess.TimeoutExpired) as e:
            error = e
    raise RuntimeError(str(error))


def send_tasks_to(name, tasks, host):
    repo, vault = task_place(name, host)
    vault_root = Path(vault) if vault else Path(build_data.VAULT)
    folder = (vault_root / build_data.PROJECT_DIR / name).as_posix() if host else str(vault_root / build_data.PROJECT_DIR / name)
    vault_md = (vault_root / "CLAUDE.md").as_posix() if host else str(vault_root / "CLAUDE.md")
    agent = find_agent(agent_title(name), host)
    if agent:
        try:
            try:  # 카드로 연 대화(default 모드)도 자동 진행으로 바꾼다
                paseo(["agent", "mode", agent["id"], TASK_MODE], timeout=60, host=host)
            except (RuntimeError, ValueError):
                pass  # 닫힌 대화 등 — 보내기에서 다시 판단
            paseo(["send", "--no-wait", "--behavior", "queue", agent["id"],
                   photo_tasks.task_prompt(name, folder, tasks, first=False, vault_md=vault_md, repo=repo)],
                  timeout=120, host=host)
            return True, f"「{name}」 열려 있던 대화에 {len(tasks)}개 보냈어요."
        except RuntimeError:
            pass  # 닫혀서 이어 붙일 수 없는 대화 → 새로 연다
    start_agent(name, photo_tasks.task_prompt(name, folder, tasks, first=True, vault_md=vault_md, repo=repo),
                mode=TASK_MODE, host=host, cwd=repo or vault)
    place = f"워크스페이스 {repo}" if repo else "볼트 폴더"
    return True, f"「{name}」 새 대화({place})를 열고 {len(tasks)}개 보냈어요."


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(HERE), **kwargs)

    def do_GET(self):
        if self.path.split("?")[0] == "/api/gemini":  # 제미나이 결제 승인 화면(gemini.html)이 읽는다
            self.send_json(200, gemini_gate.state())
            return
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
        if self.headers.get("X-Dashboard") != "1":
            self.send_json(403, {"ok": False, "message": "허용되지 않은 요청이에요."})
            return
        if url.path == "/open":
            name = parse_qs(url.query).get("project", [""])[0]
            try:
                ok, msg = open_paseo(name)
            except Exception as e:  # 실행 실패
                ok, msg = False, f"Paseo에 대화를 열지 못했어요: {e}"
            self.send_json(200 if ok else 400, {"ok": ok, "message": msg})
        elif url.path == "/photo-tasks":
            self.handle_photo()
        elif url.path == "/send-tasks":
            self.handle_send()
        elif url.path == "/api/gemini":  # 제미나이 결제 승인 · 거절 · 승인 취소 — 사람이 화면에서 누른 것만
            q = parse_qs(url.query)
            rid, how = q.get("id", [""])[0], q.get("how", [""])[0]
            if how == "revoke":
                ok = gemini_gate.revoke(rid)
            elif how in ("once", "today", "deny"):
                ok = gemini_gate.decide(rid, how)
            else:
                ok = False
            self.send_json(200 if ok else 400, {"ok": ok, **gemini_gate.state()})
        else:
            self.send_json(404, {"ok": False, "message": "없는 주소예요."})

    def read_body(self, limit):
        size = int(self.headers.get("Content-Length") or 0)
        if size <= 0 or size > limit:
            return None
        return self.rfile.read(size)

    def handle_photo(self):
        """사진 · 문서(본문 그대로) → 프로젝트별 할 일 목록"""
        body = self.read_body(photo_tasks.MAX_IMAGE_BYTES)
        if body is None:
            self.send_json(400, {"ok": False, "message": "파일이 없거나 너무 커요 (20MB까지)."})
            return
        try:
            groups = photo_tasks.read_photo(body, self.headers.get("Content-Type", ""), project_names(),
                                            unquote(self.headers.get("X-Filename", "")))
        except Exception as e:
            self.send_json(500, {"ok": False, "message": f"파일을 읽지 못했어요: {e}"})
            return
        self.send_json(200, {"ok": True, "groups": groups, "projects": project_names()})

    def handle_send(self):
        """[{project, tasks:[...]}] → 프로젝트마다 Paseo 대화로 보내기"""
        try:
            items = json.loads(self.read_body(1_000_000) or b"[]")
        except ValueError:
            items = []
        results = []
        for item in items if isinstance(items, list) else []:
            name = str(item.get("project", ""))
            try:
                ok, msg = send_tasks(name, [str(t) for t in item.get("tasks", [])])
            except Exception as e:
                ok, msg = False, f"「{name}」 보내지 못했어요: {e}"
            results.append({"project": name, "ok": ok, "message": msg})
        if not results:
            self.send_json(400, {"ok": False, "message": "보낼 프로젝트가 없어요.", "results": []})
            return
        self.send_json(200, {"ok": all(r["ok"] for r in results), "results": results})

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
        if not find_paseo():
            print("※ Paseo CLI가 없어요. 카드를 눌러도 대화가 안 열려요 (README 참고).")
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n껐어요.")


if __name__ == "__main__":
    main()
