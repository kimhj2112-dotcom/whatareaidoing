@echo off

chcp 65001 >nul

title tailscale serve 다시 열기

echo 폰 주소(Tailscale https)를 다시 엽니다...

echo.

tailscale serve --bg --https=443 http://127.0.0.1:8766

tailscale serve --bg --https=5000 http://127.0.0.1:5000

tailscale serve --bg --https=8765 http://127.0.0.1:8765

tailscale serve --bg --https=8770 http://127.0.0.1:8770

tailscale serve --bg --https=8771 http://127.0.0.1:8771

tailscale serve --bg --https=8772 http://127.0.0.1:8772

tailscale serve --bg --https=8773 http://127.0.0.1:8773

tailscale serve --bg --https=8774 http://127.0.0.1:8774

tailscale serve --bg --https=8775 http://127.0.0.1:8775

tailscale serve --bg --https=8777 http://127.0.0.1:8777

tailscale serve --bg --https=8800 http://127.0.0.1:8800

tailscale serve --bg --https=8810 http://127.0.0.1:8811

tailscale serve --bg --https=8820 http://127.0.0.1:8821
tailscale serve --bg --https=8030 http://127.0.0.1:8030
tailscale serve --bg --https=8850 http://127.0.0.1:8850
tailscale serve --bg --https=8851 http://127.0.0.1:8851
tailscale serve --bg --https=8860 http://127.0.0.1:8860
tailscale serve --bg --https=8870 http://127.0.0.1:8870
tailscale serve --bg --https=8880 http://127.0.0.1:8880
tailscale serve --bg --https=8890 http://127.0.0.1:8890
tailscale serve --bg --https=8897 http://127.0.0.1:8897
tailscale serve --bg --https=8781 http://127.0.0.1:8780

echo.

echo ===== 지금 열린 주소 =====

tailscale serve status

echo.

pause

