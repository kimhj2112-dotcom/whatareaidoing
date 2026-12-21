@echo off
chcp 65001 >nul
rem 윈도우에서 10분마다 저장소를 GitHub와 맞춘다 (repo_sync.py). 다시 실행하면 덮어쓴다.
rem 끄기: schtasks /Delete /TN whatareaidoing-repo-sync /F
set "PYW="
for /f "delims=" %%p in ('where pythonw 2^>nul') do if not defined PYW set "PYW=%%p"
if not defined PYW (echo pythonw를 찾지 못했어요. & pause & exit /b 1)
schtasks /Create /F /TN whatareaidoing-repo-sync /SC MINUTE /MO 10 /TR "\"%PYW%\" \"%~dp0repo_sync.py\""
echo.
echo 켰어요. 기록: %~dp0logs\repo-sync.log
pause
