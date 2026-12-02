@echo off
chcp 65001 >nul
rem 더블클릭하면 대시보드 서버를 켜고 브라우저를 연다. 끄려면 이 창에서 Ctrl+C 또는 창 닫기.
cd /d "%~dp0"
where python >nul 2>&1
if %errorlevel%==0 (
    python serve.py
) else (
    py serve.py
)
echo.
pause
