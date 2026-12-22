"""결제 없는 프로젝트에서 만든 제미나이 API 키로 바꾼다 (윈도우 · 리눅스 공통).

실행: 윈도우 set-free-gemini-key.cmd 더블클릭 / 리눅스 ./set-free-gemini-key.sh
바꾸는 곳 (이 PC 것만):
  1. ~/.claude.json 의 gemini MCP 키 (전역 + 프로젝트별 모두)   — 바꾸기 전 .bak 으로 복사
  2. 저장소들(이 폴더의 형제 폴더) .env 에 있는 GEMINI_API_KEY= 줄
  3. 윈도우: 사용자 환경변수 GEMINI_API_KEY
     리눅스: ~/.config/environment.d/60-gemini.conf (나만 읽기) + .bashrc · .profile 에서 읽기
  → 모든 프로젝트가 GEMINI_API_KEY 를 이 값으로 읽는다. 프로젝트마다 따로 넣을 필요 없다.
음악용 GEMINI_MUSIC_KEY 는 건드리지 않는다 (사용자가 허락한 유료 키).
키는 화면 · 로그 · 저장소 어디에도 남기지 않는다.
"""
import getpass
import json
import os
import re
import shutil
import sys
import urllib.error
import urllib.request
from pathlib import Path

NAME = "GEMINI_API_KEY"
KEY_RE = re.compile(r"(AIza|AQ\.)[\w.-]{30,200}", re.A)
HOME = Path.home()
REPOS = Path(__file__).resolve().parent.parent


def check(key):
    """키가 살아 있는지 모델 목록으로 확인 (목록 조회는 요금 없음)."""
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=1",
                                 headers={"x-goog-api-key": key})
    try:
        urllib.request.urlopen(req, timeout=30).close()
    except urllib.error.HTTPError as e:
        return f"구글이 이 키를 받아 주지 않아요 ({e.code}). 키를 다시 복사해 주세요."
    except OSError:
        return "구글에 연결하지 못했어요. 인터넷을 확인하고 다시 실행하세요."
    return None


def set_claude_json(key):
    path = HOME / ".claude.json"
    if not path.is_file():
        return "~/.claude.json 없음 (건너뜀)"
    data = json.loads(path.read_text(encoding="utf-8"))
    places = [data.get("mcpServers")] + [p.get("mcpServers") for p in data.get("projects", {}).values()]
    n = 0
    for servers in places:
        for name, cfg in (servers or {}).items():
            if "gemini" in name.lower() and NAME in cfg.get("env", {}):
                cfg["env"][NAME] = key
                n += 1
    if not n:
        return "~/.claude.json 에 gemini MCP 키가 없음 (건너뜀)"
    shutil.copy2(path, path.with_name(".claude.json.bak"))
    tmp = path.with_name(".claude.json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)
    return f"~/.claude.json gemini MCP 키 {n}곳 (이전 파일: ~/.claude.json.bak)"


def set_env_files(key):
    done = []
    for env in sorted(REPOS.glob("*/.env")):
        rows = env.read_text(encoding="utf-8").splitlines()
        new = [f"{NAME}={key}" if r.partition("=")[0].strip() == NAME else r for r in rows]
        if new != rows:
            env.write_text("\n".join(new) + "\n", encoding="utf-8")
            done.append(env.parent.name)
    return ".env: " + (", ".join(done) if done else "고칠 곳 없음")


def set_windows_env(key):
    import ctypes
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, NAME, 0, winreg.REG_SZ, key)
    # 새로 여는 창이 바로 새 값을 보도록 알림
    ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x1A, 0, "Environment", 2, 5000, None)
    return "윈도우 사용자 환경변수 GEMINI_API_KEY"


LINUX_ENV = HOME / ".config" / "environment.d" / "60-gemini.conf"  # systemd 사용자 서비스(Paseo 등)도 읽는다
SOURCE_LINE = f'[ -f "{LINUX_ENV}" ] && {{ set -a; . "{LINUX_ENV}"; set +a; }}  # 제미나이 무료 키 (set-free-gemini-key)'


def set_linux_env(key):
    """리눅스: 키 파일 하나(나만 읽기)에 두고, 터미널(.bashrc · .profile)이 그것을 읽게 한다."""
    LINUX_ENV.parent.mkdir(parents=True, exist_ok=True)
    rows = [r for r in (LINUX_ENV.read_text(encoding="utf-8").splitlines() if LINUX_ENV.is_file() else [])
            if r.partition("=")[0].strip() != NAME]
    fd = os.open(LINUX_ENV, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write("\n".join(rows + [f"{NAME}={key}"]) + "\n")
    os.chmod(LINUX_ENV, 0o600)
    for rc in (HOME / ".bashrc", HOME / ".profile"):
        text = rc.read_text(encoding="utf-8") if rc.is_file() else ""
        if str(LINUX_ENV) not in text:
            rc.write_text(text.rstrip("\n") + "\n\n" + SOURCE_LINE + "\n", encoding="utf-8")
    return f"리눅스 사용자 환경변수 GEMINI_API_KEY ({LINUX_ENV.relative_to(HOME)} · .bashrc · .profile)"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    print("AI Studio 에서 '결제 계정을 연결하지 않은 프로젝트'로 만든 키여야 합니다.")
    print("(AI Studio → API 키 화면에서 그 키의 요금제가 '무료 등급(Free tier)'인지 확인)\n")
    key = getpass.getpass("키를 붙여 넣고 Enter (화면에 보이지 않아요): ").strip()
    if not KEY_RE.fullmatch(key):
        return print("API 키 모양이 아니에요. AI Studio 에서 키를 다시 복사해 주세요.")
    problem = check(key)
    if problem:
        return print(problem)
    results = [set_claude_json(key), set_env_files(key)]
    if os.name == "nt":
        results.append(set_windows_env(key))
    else:
        results.append(set_linux_env(key))
    print("\n바꾼 곳:")
    for r in results:
        print(" -", r)
    if not os.environ.get("GEMINI_MUSIC_KEY") and os.name == "nt":
        print("\n참고: 음악용 GEMINI_MUSIC_KEY 가 없어서, 배경음악도 이 무료 키로 시도하다 실패할 수 있어요.")
    print("\n열려 있는 Claude Code · 터미널 · 서버를 껐다 켜야 새 키를 씁니다.")


if __name__ == "__main__":
    main()
