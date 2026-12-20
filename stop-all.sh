#!/usr/bin/env bash
# start-all.sh가 켠 서버를 모두 끈다. (logs/*.pid에 적힌 것만 끈다)
cd "$(dirname "$0")/logs" 2>/dev/null || { echo "켜 둔 서버가 없어요."; exit 0; }
for f in *.pid; do
  [ -e "$f" ] || { echo "켜 둔 서버가 없어요."; break; }
  pid=$(cat "$f")
  if kill -- "-$pid" 2>/dev/null; then echo "  껐음  ${f%.pid}"; else echo "  이미 꺼짐  ${f%.pid}"; fi
  rm -f "$f"
done
