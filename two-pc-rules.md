# 두 PC 규칙 — 윈도우 노트북(DESKTOP-USREBH4) · 리눅스 PC(rea)

두 PC 모두 홈 폴더의 CLAUDE.md가 이 파일을 불러온다. 고치면 git으로 두 PC에 같이 간다.

- **코드는 GitHub로 맞춘다.** 작업 시작 전 그 저장소에서 `git pull --rebase`, 일이 끝나면 커밋하고 `git push`. `repo_sync.py`가 10분마다 *커밋된 것만* 주고받는다 — 커밋 안 한 변경은 다른 PC로 가지 않는다.
- **같은 프로젝트를 두 PC에서 동시에 고치지 않는다.** 시작 전에 `git log -3 origin/<브랜치>`로 다른 PC의 최근 커밋을, `~/whatareaidoing/logs/repo-sync-problems.txt`로 막힌 것을 본다. 다른 PC에서 방금(30분 안) 커밋이 있으면 사용자에게 알린다.
- **PC마다 다른 값은 코드에서 나눈다.** 경로 · 포트 · 실행 방식은 `os.name == "nt"`로 갈라 쓴다. 한쪽 PC 값으로 덮어쓰지 않는다. 경로를 새로 박지 않는다.
- **PC에만 있는 것은 올리지 않는다** — `.env` · `.venv/` · `node_modules/` · `logs/` · 작업 기록(`data/jobs.json` 등).
- **새 브랜치를 GitHub에 올리는 것은 사용자가 정한다** (공개 저장소도 있다).
- **볼트 · 구글 드라이브** — 윈도우 `G:\내 드라이브\…`, 리눅스 `~/ObsidianVault`(5분마다 양방향) · `~/GoogleDrive`(rclone mount). 같은 노트를 두 PC에서 몇 분 안에 고치지 않는다. `노트.md..path1` / `..path2`는 충돌본 → 지우지 말고 사용자에게 알린다.
- **실행 오류 · 버그를 고친 커밋은 제목에 `fix:` 또는 「고침」을 넣고, 본문 첫 줄에 원인을 적는다.** `bug_calendar.py`가 이것을 모아 볼트 `2. Area of Responsibility/버그 수정 기록/`에 날짜별 노트와 월 달력으로 남긴다(10분마다, 리눅스 PC가 쓴다).
- **켜져 있는 서버는 옛 코드로 돈다.** 코드를 받은 뒤 바로 써야 하면 그 서버만 껐다 켠다.
- 자세히: `~/whatareaidoing/README.md`의 「두 PC」 절.

@~/whatareaidoing/gemini-free-rules.md
