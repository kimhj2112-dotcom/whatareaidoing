# 제미나이 무료로만 쓰기 — 모든 프로젝트 공통

제미나이로 **검색 · 이미지 생성 · 글 초안** 같은 일을 할 때 돈이 나가지 않게 아래 순서를 따른다.
프로젝트 지시서에 더 엄격한 규칙이 있으면 그것을 따른다 (예: makelong은 메타 AI를 열지 않는다).

## 1. 먼저 — 제미나이 웹을 크롬으로 (기본)
- Claude in Chrome(`mcp__claude-in-chrome__*`, 사용자가 로그인한 크롬)의 새 탭에서 https://gemini.google.com/app 을 쓴다.
  개인 구글 계정의 무료 사용량 안이라 API 비용이 없다.
- 무료 사용량이 끝났다는 화면, 유료 플랜 권유, 결제 화면이 뜨면 **누르지 않고** 3번으로 넘어간다.

## 2. API 키 · MCP를 쓸 때 — 결제 없는 키만
- `~/.claude.json`의 `gemini` MCP와 스크립트의 `GEMINI_API_KEY`는 **결제 계정을 연결하지 않은 프로젝트의 키**여야 한다 (무료 등급만 됨 → 유료 모델은 돈 대신 실패).
  키 바꾸기: 윈도우 `~/whatareaidoing/set-free-gemini-key.cmd` 더블클릭 / 리눅스 `~/whatareaidoing/set-free-gemini-key.sh`. PC마다 한 번씩 (키는 PC에만 저장).
  윈도우 · 리눅스 모두 이 규칙이 같다 — 이 파일은 `two-pc-rules.md`가 불러오므로 두 PC의 모든 프로젝트에 적용된다.
- 이름에 `pro-image` · `imagen` · `veo` 가 들어간 모델, 그리고 Pro 모델은 고르지 않는다. 기본 · flash · flash-lite 만.
- 429(할당량) · 403 · billing 오류가 나면 **다른 모델로 돌려 다시 시도하지 않는다.** 결제를 켜거나 키를 바꾸지 말고 3번으로 넘어간다.
- 예외: 지시서가 사용자가 허락한 요금이라고 적어 둔 것(배경음악 `make_song.py` · `song.py`, 곡당 약 0.08달러)만 그대로 둔다.

## 3. 크롬이 안 될 때 — 제미나이 없이
- **검색** → Claude 웹검색(WebSearch)과 WebFetch.
- **이미지** → Pexels(무료) 먼저. 메타 AI(meta.ai, 무료)는 그 프로젝트 지시서가 허락할 때만.
- 글 작성(writebetter 등)에서는 제미나이 MCP(`mcp__gemini__*`)를 **쓰지 않는다.** 위 방법으로 하고, 무엇으로 대신했는지 작업 기록(note)에 남긴다.
