#!/usr/bin/env bash
# 대시보드 서버를 켜고 브라우저를 연다. 끄려면 Ctrl+C. (윈도우의 start.cmd와 같은 일)
cd "$(dirname "$0")" || exit 1
exec python3 serve.py
