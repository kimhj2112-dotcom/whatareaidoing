# whatareaidoing — 프로젝트 대시보드

옵시디언 볼트의 `1. Project/`를 읽어 진행 상황 · AI 비서 역할 · 연결 현황을 한 화면에 보여 준다.

## 여는 법

1. VS Code에서 이 폴더를 열고 터미널(Ctrl+`)에서 `python serve.py`
2. 브라우저가 http://127.0.0.1:8766 로 저절로 열린다 (이미 켜져 있으면 하나 더 켜지 않고 그 주소만 연다)
3. 끝낼 때는 터미널에서 Ctrl+C

## 서버 전부 켜기

`start-all.cmd`(리눅스 `./start-all.sh`)를 한 번 누르면 **모든 프로젝트 서버가 다시 열린다** — 켜져 있던 서버는 끄고 새 코드로 다시 켜고, 꺼진 서버는 켠다. 코드를 받은 뒤나 PC를 재시작한 뒤 누르면 된다. 서버가 하던 작업(글 · 영상 만들기 등)은 끊기니 끝난 뒤 누른다. 켜진 서버를 그대로 두려면 `python start_all.py --keep`, 한 서버만 다시 열려면 `python start_all.py <이름>`. 새 프로젝트는 `start_all.py`의 `SITES`에 한 줄 더한다.

폰 https 주소가 안 열리면 `tailscale-serve.cmd`를 더블클릭해 Tailscale 연결을 다시 연다.

## 폰 주소

폰에서 Tailscale을 켜고 연다. 그 프로젝트 서버가 그 PC에서 켜져 있어야 한다. 윈도우 PC(desktop-usrebh4)는 2026-12-17, 리눅스 PC(rea)는 2026-12-22에 21개 모두 응답 확인. 원본은 볼트 각 프로젝트 `_카드.md`의 **폰 주소** 줄이고, 카드를 누를 때 여는 주소도 거기서 읽는다.

| 프로젝트 | 윈도우 PC | 리눅스 PC |
|---|---|---|
| 프로젝트 대시보드 | https://desktop-usrebh4.tail2e5475.ts.net/ | https://rea.tail2e5475.ts.net/ |
| motionzip | https://desktop-usrebh4.tail2e5475.ts.net:8765/ | https://rea.tail2e5475.ts.net:8765/ |
| trendblog | https://desktop-usrebh4.tail2e5475.ts.net:8770/ | https://rea.tail2e5475.ts.net:8770/ |
| makeshort | https://desktop-usrebh4.tail2e5475.ts.net:8771/ | https://rea.tail2e5475.ts.net:8771/ |
| higsmake | https://desktop-usrebh4.tail2e5475.ts.net:8772/ | https://rea.tail2e5475.ts.net:8772/ |
| makelong | https://desktop-usrebh4.tail2e5475.ts.net:8773/ | https://rea.tail2e5475.ts.net:8773/ |
| makemusic | https://desktop-usrebh4.tail2e5475.ts.net:8774/ | https://rea.tail2e5475.ts.net:8774/ |
| writebetter | https://desktop-usrebh4.tail2e5475.ts.net:8775/ | https://rea.tail2e5475.ts.net:8775/ |
| adminoneroom | https://desktop-usrebh4.tail2e5475.ts.net:8777/ | https://rea.tail2e5475.ts.net:8777/ |
| skillwrite | https://desktop-usrebh4.tail2e5475.ts.net:5000/ | https://rea.tail2e5475.ts.net:5000/ |
| projectmerge | https://desktop-usrebh4.tail2e5475.ts.net:8800/ | https://rea.tail2e5475.ts.net:8800/ |
| moneylink | https://desktop-usrebh4.tail2e5475.ts.net:8810/ | https://rea.tail2e5475.ts.net:8810/ |
| skillallabout | https://desktop-usrebh4.tail2e5475.ts.net:8820/ | https://rea.tail2e5475.ts.net:8820/ |
| templitselec | https://desktop-usrebh4.tail2e5475.ts.net:8030/ | https://rea.tail2e5475.ts.net:8030/ |
| gitcontrol | https://desktop-usrebh4.tail2e5475.ts.net:8850/ | https://rea.tail2e5475.ts.net:8850/ |
| stylemake | https://desktop-usrebh4.tail2e5475.ts.net:8851/ | https://rea.tail2e5475.ts.net:8851/ |
| paseocont | https://desktop-usrebh4.tail2e5475.ts.net:8860/ | https://rea.tail2e5475.ts.net:8860/ |
| settingcom | https://desktop-usrebh4.tail2e5475.ts.net:8870/ | https://rea.tail2e5475.ts.net:8870/ |
| freesearch | https://desktop-usrebh4.tail2e5475.ts.net:8880/ | https://rea.tail2e5475.ts.net:8880/ |
| changehuman | https://desktop-usrebh4.tail2e5475.ts.net:8890/ | https://rea.tail2e5475.ts.net:8890/ |
| utubsearch | https://desktop-usrebh4.tail2e5475.ts.net:8897/ | https://rea.tail2e5475.ts.net:8897/ |
| detailpagemaker | http://100.106.67.91:8831/ | http://100.111.110.119:8831/ |
| makeup | http://100.106.67.91:8841/ | http://100.111.110.119:8841/ |
| stock | http://100.106.67.91:3001/ | http://100.111.110.119:3001/ |
| reaallabout | http://100.106.67.91:5173/ | http://100.111.110.119:5173/ |
| myfolder | http://100.106.67.91:5174/ | http://100.111.110.119:5174/ |
| writebase | http://100.106.67.91:5077/ | http://100.111.110.119:5077/ |
| allaboutdeploy | https://desktop-usrebh4.tail2e5475.ts.net:8781/ | https://rea.tail2e5475.ts.net:8781/ |

allaboutdeploy는 내 Tailscale 기기에서 PC와 똑같이 전체를 쓴다 (TV로 보기 /tv 는 없앰).

카드의 📱 · 💻 링크는 `_카드.md`에 윈도우 PC 주소로 적혀 있어도, 대시보드가 도는 PC의 Tailscale 주소로 바뀌어 나온다(`build_data.py`의 `localize`). 2026-12-21 리눅스 PC에서 링크 42개 모두 응답 확인(motionzip은 저장소를 받은 뒤 확인).

웹 화면이 없는 프로젝트(utubcopychange, 세컨브레인 만들기, 쇼츠 영상 제작, 주식 자동매매, 중고판매 자동화, 카톡 Claude 챗봇)는 폰 주소가 없다.

## 카드를 누르면

프로젝트 카드를 누르면(또는 Tab으로 고르고 Enter) **그 프로젝트 사이트가 새 창으로 열린다**. PC에서 보면(`127.0.0.1` · `localhost`) PC 주소, 폰에서 보면 폰 주소다. 주소는 볼트 `_카드.md`의 **PC 주소** · **폰 주소** 줄에서 읽는다.

카드 안의 **💬 Claude 대화** 버튼을 누르면 Paseo에 Claude 대화가 열린다. 웹 화면이 없는 프로젝트는 카드를 눌러도 이 대화가 열린다. 대화는 Paseo 앱(PC · 폰)에서 이어 간다.

- `serve.py`가 `paseo run`으로 Claude 에이전트를 볼트 폴더(`G:\내 드라이브\ObsidianVault`)에서 연다. 제목은 `대시보드 · <프로젝트 이름>`.
- 첫 말은 자동으로 보내진다: 볼트 CLAUDE.md와 그 프로젝트의 카드 · 할 일 · 최근 진행 기록을 읽고 3줄로 정리. 노트는 고치지 않는다.
- 권한은 `default`(매번 묻기) — 파일 읽기 같은 허락은 Paseo 앱에서 누른다.
- **같은 프로젝트를 다시 누르면 새로 만들지 않고** "이미 열린 대화가 있어요"라고 알려 준다. 새로 시작하고 싶으면 Paseo 앱에서 그 대화를 보관(archive)한 뒤 누른다.
- 폰에서 대시보드(`https://desktop-usrebh4.tail2e5475.ts.net`)를 열고 눌러도 대화는 PC에서 돈다. PC · `serve.py` · Paseo가 켜져 있어야 한다.
- 필요한 것: Paseo CLI(`npm install -g @getpaseo/cli`)와 Paseo 데몬(데스크톱 앱이 켜져 있으면 된다).

## 📷 할 일 사진 · 문서로 보내기 (자동 진행)

대시보드 맨 위 칸에 프로젝트별 할 일을 적은 **사진(메모 · 화이트보드 · 캡처) · PDF · TXT · MD · CSV · DOCX · ODT**를 끌어다 놓거나 「파일 고르기」로 고르면(여러 개 가능):

1. `serve.py`가 파일을 임시 폴더에 두고 Claude Code(`claude -p`, 구독 안 — API 요금 없음, 제미나이 안 씀)에게 읽힌다. 10초~1분. 파일은 끝나면 지운다(`photo_tasks.py`). DOCX · ODT는 글만 뽑아 읽힌다.
2. 프로젝트별 묶음으로 나눈다. 적힌 이름(예: 트렌드블로그)을 볼트 `1. Project/` 폴더 이름(trendblog)에 맞춘다.
3. **프로젝트가 정해진 묶음은 누르지 않아도 곧바로** 그 프로젝트의 `대시보드 · <이름>` Paseo 대화로 간다 — 있으면 거기에 이어서(돌고 있으면 끝난 뒤 차례로), 없으면 새로 연다. 같은 프로젝트 묶음은 합쳐서 보낸다.
   - **리눅스 PC(rea)의 Paseo로 먼저 보낸다** — 윈도우 PC 대시보드에서 올려도 `wss://rea.tail2e5475.ts.net:6767`(Tailscale)로 리눅스 데몬에 붙는다. 새 대화는 그 PC Paseo 목록의 **프로젝트 워크스페이스(저장소 폴더, 예: `~/makelong`)**에서 열리고, 워크스페이스가 없으면 볼트 폴더에서 연다. 리눅스 PC에 못 닿으면 그 PC의 Paseo로 보낸다. 다른 주소는 환경변수 `TASK_PASEO_HOST`. 볼트 이름과 저장소 이름이 다르면 `serve.py`의 `REPO_OF`에 적는다.
4. 대화는 Claude **auto 모드**로 스스로 끝까지 진행한다(카드로 열어 둔 대화도 auto로 바꾼다). 지시(`photo_tasks.APPROVAL_RULE`):
   - **결제 관련만 멈추고 승인을 묻는다** — 구매 · 결제 · 구독 · 유료 플랜, 결제 수단 연결, 요금이 나가는 API · 클라우드, 송금 · 환불. 그 일만 미뤄 두고 나머지는 계속한다. 승인은 Paseo 앱(PC · 폰)에서 답한다.
   - 지우기 · 강제 push · 밖으로 보내기처럼 되돌리기 어려운 일도 묻는다(안전장치). auto 모드의 자체 검사도 위험한 명령은 막는다.
5. 프로젝트를 못 정한 묶음(예: 「주식」 → stock? 주식 자동매매?)만 화면에 남는다 → 골라서 「남은 묶음 보내기」.
6. 폰에서도 된다(폰 대시보드 주소 → 파일 고르기). 처리는 PC에서 돈다. 필요한 것: Claude Code CLI(`claude`) + Paseo.

## 노트를 고치면

- 페이지는 **1분마다**, 그리고 **다른 창에 있다가 돌아올 때마다** 볼트 노트를 다시 읽는다. 바로 보고 싶으면 새로고침(F5).
- **새 프로젝트** — 볼트 `1. Project/`에 폴더를 만들면 카드가 생긴다. 폴더 안 `_카드.md`(끝점 · 끝 날짜)와 `할 일.md`(체크박스)를 읽는다.
- **끝난 프로젝트** — 폴더를 `4. Archives/`로 옮기면 카드가 빠진다.
- **AI 비서 · 연결** — 볼트 `1. Project/프로젝트 대시보드/AI 비서 · 연결 현황.md`의 두 표를 고친다 (열 순서는 그대로).

## 파일

| 파일 | 하는 일 |
|---|---|
| `serve.py` | 내 PC 안에서만 여는 작은 서버. data.json을 부를 때마다 볼트를 다시 읽고, 카드의 「Claude 대화」를 누르면 Paseo에 Claude 대화를 연다 |
| `photo_tasks.py` · `photo.js` | 할 일 사진 · 문서 → 프로젝트별 할 일(Claude가 읽음) → 각 프로젝트 Paseo 대화로 바로 보내 자동 진행(결제만 승인) |
| `start.cmd` · `start-all.cmd` | 더블클릭용. 대시보드만 켜기 · 서버 전부 다시 열기(`start_all.py`) |
| `build_data.py` | 볼트 노트 → `data.json`. 맨 위 `VAULT` 줄이 볼트 위치 |
| `index.html` · `style.css` · `app.js` | 화면 (디자인: 제미나이 `디자인/시안_v1.html`) |
| `data.json` | 자동으로 생기는 파일. GitHub에 올리지 않는다(`.gitignore`) |

파이썬 3 표준 라이브러리만 쓴다. 설치할 것 없음.

## 🐞 버그 수정 달력 (볼트)

`bug_calendar.py`가 프로젝트 저장소마다 **버그 · 오류를 고친 커밋**(제목에 fix · bug · error · 고침 · 수정 · 오류 · 에러 · 안 되던 …)을 날짜별로 모아 볼트에 쓴다.

- `2. Area of Responsibility/버그 수정 기록/_달력.md` — 달마다 몇 건 · 몇 날
- `…/2026-12.md` — 그달 달력(월~일). 고친 날 칸에 🐞건수 · 프로젝트, 누르면 그날 노트
- `…/2026-12/2026-12-27.md` — 그날 프로젝트별로 고친 것(시각 · 제목 · 본문 설명 · GitHub 커밋 링크)
- `repo_sync.py`가 10분마다 동기화를 끝낸 뒤 최근 31일을 다시 만든다. 내용이 같으면 파일을 건드리지 않는다.
- 두 PC가 같은 노트를 고치면 볼트가 부딪혀서 **리눅스 PC만 쓴다**. 윈도우에서 쓰려면 `BUG_CALENDAR_WRITER=1`(그러면 리눅스는 `BUG_CALENDAR_WRITER=0`).
- 손으로: `python bug_calendar.py --dry-run`(잡히는 것만 보기) · `--days 120`(더 거슬러 채우기) · `--force`(쓰는 PC가 아니어도 쓰기)
- 잘 잡히게: 고친 커밋은 제목에 `fix:`나 「고침」, 본문 첫 줄에 원인(`two-pc-rules.md`).

## 리눅스 컴퓨터에서 쓰기

1. 이 저장소 하나만 먼저 받는다 (비공개라 로그인 필요):
   ```bash
   sudo apt install -y gh && gh auth login
   gh repo clone kimhj2112-dotcom/whatareaidoing ~/whatareaidoing
   ```
2. `bash ~/whatareaidoing/setup-linux.sh` — 프로그램 설치, 모든 저장소 받기, 프로젝트별 설치를 한 번에 한다.
3. `.env` 파일(allaboutdeploy, skillwrite, writebase)은 GitHub에 없으니 윈도우 PC에서 직접 옮긴다.
4. 옵시디언 볼트는 `~/ObsidianVault`에 둔다. 다른 곳이면 `export VAULT_PATH=볼트경로`.
5. 실행: `./start-all.sh` (모두 다시 열기) · `./stop-all.sh` (모두 끄기) · `./start.sh` (대시보드만) · `./tailscale-serve.sh` (폰 주소)
6. 켤 때 저절로: 사용자 서비스 `whatareaidoing-autostart`가 PC가 켜지면 `autostart.sh`(꺼진 서버 켜기 `--keep` + 폰 주소 열기)를 부른다. 끄기: `systemctl --user disable whatareaidoing-autostart` · 기록: `journalctl --user -u whatareaidoing-autostart`

### 윈도우 · 리눅스 함께 쓸 때

- **구글 드라이브 폴더** — 윈도우는 `G:\내 드라이브`, 리눅스는 `~/GoogleDrive`를 기본으로 쓴다(rclone 등으로 그 자리에 연결). 프로젝트별로 바꾸려면 환경변수: trendblog `TRENDBLOG_DRIVE` · makelong `MAKELONG_MUSIC` · makemusic `MAKEMUSIC_DIR` · writebetter `WRITEBETTER_DRIVE` · writebase `DRIVE_DIR`/`MEMO_DIR` · allaboutdeploy `DRIVE_ROOT` · projectmerge `VAULT`(또는 `VAULT_PATH`).
- **줄바꿈 · 설치 폴더** — 모든 저장소에 `.gitattributes`(줄바꿈 고정)와 `.gitignore`(`.venv/` · `node_modules/` · `.env`)가 있어서, 리눅스에서 설치해도 git에 변경으로 잡히지 않는다.
- **작업 기록(`data/jobs.json` 등)** — 컴퓨터마다 따로 생기고 GitHub에 올라가지 않는다. 그래서 윈도우에서 만든 작업은 리눅스 화면에 안 보인다(반대도 같다).
- **같은 작업은 한 컴퓨터에서만** — 두 컴퓨터에서 같은 프로젝트 작업을 동시에 돌리면 구글 드라이브 · 볼트에 같은 파일을 서로 덮어쓴다.
- **코드를 고친 뒤** — 고친 컴퓨터에서 `git push`, 다른 컴퓨터에서 `git pull`. 양쪽에서 따로 고치면 pull이 막힌다.
- **윈도우 전용 기능** — 탐색기로 폴더 열기(화면 없는 리눅스에서는 '열 수 없어요'라고 알려 준다), 사진 OCR(adminoneroom), TV 보내기(writebase), Audacity(makemusic), 윈도우 알림은 리눅스에서 동작하지 않는다.
- **motionzip** — 2026-12-21부터 GitHub 비공개 저장소. 받은 영상(`videos/`)과 보관함 기록은 컴퓨터마다 따로 둔다.

## 두 PC에서 커밋하기

윈도우 노트북과 리눅스 PC 둘 다 이 저장소에 커밋한다. 서로 망가뜨리지 않게:

- **줄바꿈** — `.gitattributes`가 정한다. 저장소 안은 모두 LF, 윈도우 배치 파일(`.cmd` · `.bat` · `.ps1`)만 작업 폴더에서 CRLF. 윈도우 git 설정(`core.autocrlf`)과 상관없다.
- **PC마다 다른 값은 코드 안에서 나눈다** — `os.name == "nt"`(윈도우)로 갈라 쓴다. 볼트 위치(`build_data.py`), adminoneroom 포트(윈도우 8777 · 리눅스 8778, `start_all.py`), 서버 켜는 방식, `.venv` 경로. 한쪽 PC 값으로 덮어쓰지 않는다.
- **PC에만 있는 파일은 올리지 않는다** — `data.json`, `logs/`, `.env`, `.claude/settings.local.json`(`.gitignore`).
- **커밋 전에** `git pull`로 다른 PC의 커밋을 먼저 받는다.

## 옵시디언 볼트를 두 PC에서 같이 쓰기

- **윈도우** — 구글 드라이브 앱이 `G:\내 드라이브\ObsidianVault`를 알아서 맞춘다. 할 일 없음.
- **리눅스** — `./vault-sync.sh`가 `~/ObsidianVault` ↔ 구글 드라이브 `ObsidianVault`를 양쪽으로 맞춘다(rclone bisync, 리모트 이름 `gdrive:`).
  - 처음 한 번, 또는 `vault-sync-filters.txt`를 고친 뒤: `./vault-sync.sh --resync`
  - 바꾸지 않고 보기만: `./vault-sync.sh --dry-run` · 기록: `logs/vault-sync.log`
  - 한 번에 20% 넘게 지워지면 멈춘다(실수 방지). 확인 후 `--resync`.
- **충돌** — 동기화 사이에 같은 노트를 두 PC에서 고치면 지우지 않고 `노트.md..path1`(리눅스) · `노트.md..path2`(윈도우) 둘 다 남는다. 합친 뒤 원래 이름으로 하나만 두고 나머지를 지운다.
- **동기화하지 않는 것** — Obsidian 화면 배치(`.obsidian/workspace.json`, PC마다 다름), 구글 문서 바로가기(`.gdoc`). `vault-sync-filters.txt` 참고.
- **5분마다 저절로 (리눅스)** — 사용자 서비스 `vault-sync.timer`. 켜기:
  ```bash
  cp ~/whatareaidoing/systemd/vault-sync.* ~/.config/systemd/user/
  systemctl --user daemon-reload && systemctl --user enable --now vault-sync.timer
  ```
  끄기: `systemctl --user disable --now vault-sync.timer` · 기록: `journalctl --user -u vault-sync`
- 충돌을 줄이려면: 한 PC에서 일을 끝내면 1~2분 기다렸다가 다른 PC에서 시작한다(윈도우 드라이브 업로드 + 리눅스 5분 주기).

## 두 PC 자동 동기화 (한 번 켜 두면 끝)

| 무엇 | 윈도우 | 리눅스 |
|---|---|---|
| 프로젝트 코드 ↔ GitHub | `install-sync-windows.cmd` 더블클릭 → 10분마다 `repo_sync.py` | `./install-sync-linux.sh` → `repo-sync.timer` 10분마다 |
| 옵시디언 볼트 ↔ 구글 드라이브 | 구글 드라이브 앱 | `vault-sync.timer` 5분마다 |
| 구글 드라이브 폴더 | `G:\내 드라이브` | `~/GoogleDrive` (`gdrive-mount.service`, rclone mount) |

- **repo_sync.py가 하는 일** — 다른 PC가 올린 커밋 받기, 이 PC에서 커밋만 하고 안 올린 것 올리기. **커밋은 저절로 만들지 않는다** → 작업이 끝나면 커밋만 해 두면 10분 안에 다른 PC로 간다.
- **Paseo 목록** — 홈 폴더에 처음 보는 저장소가 생기면(새로 만들었거나 다른 PC에서 받아 옴) Paseo 워크스페이스를 하나 만들어 Paseo 앱 목록에 이름이 보이게 한다. 한 번만 하므로 앱에서 보관(archive)한 것은 다시 생기지 않는다(기록: `logs/paseo-known.json`).
- **손볼 게 생기면** — 양쪽에서 같은 곳을 고쳤거나 고치던 파일과 겹치면 건드리지 않고 `logs/repo-sync-problems.txt`에 적는다(리눅스는 알림도 뜬다). 그 저장소에서 `git pull --rebase` 후 직접 합친다.
- **코드를 받은 뒤 서버** — 켜져 있는 서버는 옛 코드로 계속 돈다. 바로 쓰려면 `start-all`을 한 번 누른다(모두 다시 열림) · 한 서버만이면 `python start_all.py <이름>`.
- 지금 한 번 돌리기: `python repo_sync.py` · 미리 보기: `python repo_sync.py --dry-run` · 기록: `logs/repo-sync.log`
