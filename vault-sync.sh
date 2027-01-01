#!/usr/bin/env bash
# 옵시디언 볼트 양방향 동기화: 리눅스 ~/ObsidianVault  <->  구글 드라이브 ObsidianVault
# 윈도우는 구글 드라이브 앱이 G:\내 드라이브\ObsidianVault 를 알아서 맞춘다. 이 스크립트는 리눅스 쪽만 한다.
#
#   ./vault-sync.sh            보통 동기화 (사용자 서비스 타이머가 5분마다 부른다)
#   ./vault-sync.sh --resync   처음 한 번, 또는 필터를 고친 뒤 / 오류로 멈춘 뒤 한 번
#   ./vault-sync.sh --dry-run  바꾸지 않고 무엇을 할지만 보기
#
# 두 PC에서 같은 노트를 동기화 사이에 둘 다 고치면 지우지 않고 둘 다 남긴다:
#   노트.md..path1 (리눅스 판본) · 노트.md..path2 (구글 드라이브=윈도우 판본) → 사람이 합치고 하나를 지운다.
set -u
cd "$(dirname "$0")" || exit 1

LOCAL="${VAULT_PATH:-$HOME/ObsidianVault}"
REMOTE="${VAULT_REMOTE:-gdrive:ObsidianVault}"
LOG_DIR="$PWD/logs"
mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/vault-sync.log"

# 한 번에 하나만 (타이머와 손으로 부른 것이 겹치지 않게)
exec 9>"$LOG_DIR/vault-sync.lock"
flock -n 9 || { echo "이미 동기화 중이에요."; exit 0; }

[ -d "$LOCAL" ] || { echo "볼트 폴더가 없어요: $LOCAL"; exit 1; }

# --fast-list: 폴더마다 따로 묻지 않고 목록을 한 번에 받는다 (드라이브 요청 제한에 걸려 15분을 넘기면 강제로 끊기고 --resync가 필요해진다)
echo "===== $(date '+%F %T') $*" >>"$LOG"
rclone bisync "$LOCAL" "$REMOTE" \
  --filters-file "$PWD/vault-sync-filters.txt" \
  --drive-skip-gdocs \
  --fast-list \
  --max-delete 20 \
  --log-file "$LOG" --log-level NOTICE \
  "$@"
rc=$?

if [ $rc -ne 0 ]; then
  echo "동기화 실패 (코드 $rc). 기록: $LOG"
  echo "내용을 확인한 뒤 ./vault-sync.sh --resync 로 다시 맞추세요."
  command -v notify-send >/dev/null && notify-send "옵시디언 볼트 동기화 실패" "기록: $LOG" 2>/dev/null
  exit $rc
fi

# 충돌로 생긴 두 판본이 있으면 알려 준다
conflicts=$(find "$LOCAL" -name '*..path1' -o -name '*..path2' 2>/dev/null | head -5)
if [ -n "$conflicts" ]; then
  echo "충돌 판본이 있어요 (둘 다 남겨 둠):"; echo "$conflicts"
  command -v notify-send >/dev/null && notify-send "옵시디언 볼트: 충돌 판본 있음" "$conflicts" 2>/dev/null
fi
exit 0
