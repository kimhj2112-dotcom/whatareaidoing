@echo off
chcp 65001 >nul
echo ================================================
echo  Claude Code 설치 (공식 설치 파일: claude.ai)
echo ================================================
echo.
echo [1/2] 설치 중... 진행 표시 없이 1~2분 걸릴 수 있어요.
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://claude.ai/install.ps1 | iex"
echo.
echo [2/2] 설치 확인
"%USERPROFILE%\.local\bin\claude.exe" --version > "%~dp0install-log.txt" 2>&1
type "%~dp0install-log.txt"
echo.
echo 버전 숫자가 보이면 설치 끝. 이 창은 닫아도 돼요.
pause
