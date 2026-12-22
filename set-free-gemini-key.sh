#!/usr/bin/env bash
# 결제 없는 제미나이 API 키로 바꾼다 (Claude MCP · .env). 윈도우의 set-free-gemini-key.cmd와 같은 일
cd "$(dirname "$0")" || exit 1
exec python3 set_free_gemini_key.py
