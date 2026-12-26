#!/usr/bin/env bash
# PC가 켜질 때 systemd(사용자 서비스 whatareaidoing-autostart)가 부른다.
# Tailscale이 준비될 때까지 기다렸다가 서버를 모두 켜고 폰 주소(https)를 연다.
cd "$(dirname "$0")" || exit 0
for _ in $(seq 60); do
  tailscale ip -4 >/dev/null 2>&1 && break
  sleep 2
done
python3 start_all.py --keep || true   # 켜진 서버는 그대로(--keep). 일부가 안 켜져도(예: motionzip 없음) 켜진 서버는 그대로 둔다
./tailscale-serve.sh || true
exit 0
