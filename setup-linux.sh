#!/usr/bin/env bash
# 새 리눅스 컴퓨터 준비: 프로그램 설치 → GitHub 로그인 → 모든 저장소 받기 → 프로젝트별 설치.
# 여러 번 실행해도 괜찮다. 이미 받은 저장소는 최신으로 당겨 오기만 한다.
#
# 쓰는 법 (Ubuntu/Debian 계열):
#   bash setup-linux.sh
set -u

OWNER="kimhj2112-dotcom"
DEST="$HOME"   # start_all.py가 홈 폴더 바로 아래에서 프로젝트를 찾는다

say() { printf '\n\033[1m== %s\033[0m\n' "$*"; }

say "1/5 필요한 프로그램 설치 (git, gh, python, node)"
sudo apt update
sudo apt install -y git gh python3 python3-venv python3-pip nodejs npm curl

say "2/5 GitHub 로그인"
if gh auth status >/dev/null 2>&1; then
  echo "이미 로그인돼 있어요."
else
  echo "GitHub.com → HTTPS → Yes → Login with a web browser 순서로 고르세요."
  gh auth login || { echo "로그인에 실패했어요. 다시 실행해 주세요."; exit 1; }
fi
gh auth setup-git

say "3/5 저장소 받기 → $DEST"
mapfile -t REPOS < <(gh repo list "$OWNER" --limit 200 --json name -q '.[].name')
for name in "${REPOS[@]}"; do
  if [ -d "$DEST/$name/.git" ]; then
    echo "  최신으로  $name"
    git -C "$DEST/$name" pull --ff-only -q || echo "  ! $name: pull 실패 (직접 확인 필요)"
  else
    echo "  받는 중  $name"
    gh repo clone "$OWNER/$name" "$DEST/$name" -- -q || echo "  ! $name: clone 실패"
  fi
done

# makemusic은 작업 브랜치가 lyria4-flowmusic이다
if [ -d "$DEST/makemusic/.git" ]; then
  git -C "$DEST/makemusic" checkout -q lyria4-flowmusic 2>/dev/null && echo "  makemusic → lyria4-flowmusic 브랜치"
fi

say "4/5 프로젝트별 설치 (파이썬 .venv, npm install)"
for name in "${REPOS[@]}"; do
  dir="$DEST/$name"
  [ -d "$dir" ] || continue
  if [ -f "$dir/requirements.txt" ]; then
    echo "  pip  $name"
    [ -x "$dir/.venv/bin/python" ] || python3 -m venv "$dir/.venv"
    "$dir/.venv/bin/pip" install -q -r "$dir/requirements.txt" || echo "  ! $name: pip 설치 실패"
  fi
  for pkg in "$dir/package.json" "$dir/my-app/package.json"; do
    if [ -f "$pkg" ]; then
      echo "  npm  $name/$(basename "$(dirname "$pkg")")"
      # npm ci: package-lock.json을 고치지 않는다(리눅스 npm이 윈도우와 다르게 다시 써서 git에 변경으로 잡히던 문제)
      (cd "$(dirname "$pkg")" && { npm ci --silent || { npm install --silent && git checkout -q -- package-lock.json 2>/dev/null; }; }) || echo "  ! $name: npm 설치 실패"
    fi
  done
done

say "5/5 실행 파일 권한"
chmod +x "$DEST/whatareaidoing/"*.sh 2>/dev/null

cat <<'EOF'

끝났어요. 남은 일:
  1) .env 파일 옮기기 (GitHub에 안 올라감): allaboutdeploy, skillwrite, writebase
     예) scp T470@<윈도우PC주소>:C:/Users/T470/writebase/.env ~/writebase/
  2) 옵시디언 볼트를 ~/ObsidianVault 에 두기 (다른 곳이면: export VAULT_PATH=볼트경로)
     구글 드라이브(윈도우 G:\내 드라이브)는 ~/GoogleDrive 에 연결 (rclone 등)
  3) 서버 켜기:   ~/whatareaidoing/start-all.sh
     대시보드만:  ~/whatareaidoing/start.sh
EOF
