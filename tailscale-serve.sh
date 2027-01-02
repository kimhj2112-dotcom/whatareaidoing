#!/usr/bin/env bash
# 폰 주소(Tailscale https)를 다시 연다. (윈도우의 tailscale-serve.cmd와 같은 일)
# 처음 한 번은 sudo 없이 쓰도록:  sudo tailscale set --operator=$USER
set -u
echo "폰 주소(Tailscale https)를 다시 엽니다..."
while read -r https local; do
  tailscale serve --bg --https="$https" "http://127.0.0.1:$local"
done <<'EOF'
443 8766
5000 5000
8765 8765
8770 8770
8771 8771
8772 8772
8773 8773
8774 8774
8775 8775
8777 8778
8800 8800
8810 8811
8820 8821
8030 8030
8790 8790
8850 8850
8851 8851
8860 8860
8870 8870
8880 8880
8890 8890
8897 8897
8781 8780
EOF
echo
echo "===== 지금 열린 주소 ====="
tailscale serve status
