#!/usr/bin/env bash
# 리눅스 PC에 자동 동기화 3가지를 켠다. 여러 번 실행해도 괜찮다.
#   gdrive-mount   구글 드라이브 → ~/GoogleDrive (윈도우 G:\내 드라이브 자리)
#   vault-sync     옵시디언 볼트 ~/ObsidianVault ↔ 구글 드라이브, 5분마다
#   repo-sync      프로젝트 저장소 ↔ GitHub, 10분마다
set -eu
cd "$(dirname "$0")"
U=~/.config/systemd/user
mkdir -p "$U/whatareaidoing-autostart.service.d"
cp systemd/gdrive-mount.service systemd/vault-sync.service systemd/vault-sync.timer \
   systemd/repo-sync.service systemd/repo-sync.timer "$U/"
cp systemd/whatareaidoing-autostart.service.d/after-gdrive.conf "$U/whatareaidoing-autostart.service.d/"
systemctl --user daemon-reload
systemctl --user enable --now gdrive-mount.service vault-sync.timer repo-sync.timer
systemctl --user restart vault-sync.timer repo-sync.timer   # 타이머 설정을 바꿨을 때 새 설정으로
loginctl enable-linger "$USER" 2>/dev/null || true   # 로그인 전에도(재부팅 직후) 돌게
systemctl --user --no-pager list-timers vault-sync.timer repo-sync.timer
