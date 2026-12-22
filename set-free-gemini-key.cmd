@echo off
chcp 65001 >nul
rem 더블클릭: 결제 없는 제미나이 API 키로 바꾼다 (Claude MCP · .env · 사용자 환경변수).
cd /d "%~dp0"
python set_free_gemini_key.py
pause
