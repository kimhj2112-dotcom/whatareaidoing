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
- **무료 키를 아직 안 넣었으면**(대시보드 `gemini.html`에 「아직 무료 키를 넣지 않았어요」) 지금 `GEMINI_API_KEY`에는 결제가 붙어 있다 → 제미나이 MCP(`mcp__gemini__*`)도 쓰지 않는다. 1번(웹) · 3번으로.
- 유료 MCP 도구(이미지 · 이미지 편집 · 영상 · 음성 · 딥리서치 · `gemini-search` · `gemini-run-code`)는 두 PC의 Claude 설정에서 막아 두었다(`permissions.deny`).

## 2-1. 돈이 드는 작업은 사용자 승인 — 결제 관문 `gemini_gate.py`
- 프로젝트 코드의 제미나이 호출은 `gemini_gate.py`를 거친다. 이미지 · 노래(Lyria, `make_song.py` 포함) · 영상, 그리고 무료 키가 없을 때의 글 작업은 **승인 없이는 멈춘다** (종료 코드 3 또는 「돈이 드는 제미나이 작업이라 멈췄어요 …」 메시지).
- 그러면 **사용자에게 무엇 · 얼마인지 말하고 기다린다.** 승인은 사용자가 대시보드 「제미나이 결제 승인」(`http://127.0.0.1:8766/gemini.html`, 폰은 대시보드 주소 뒤에 `/gemini.html`)에서 누른다. 승인되면 같은 작업을 다시 한다.
- **Claude는 승인을 스스로 하지 않는다** — `gemini.html` · `/api/gemini`를 누르거나 부르지 않고, `~/.config/gemini-gate/`를 고치지 않는다. 유료가 아닌 다른 방법(1번 · 3번)이 있으면 그쪽을 먼저 쓴다.

## 3. 크롬이 안 될 때 — 제미나이 없이
- **검색** → Claude 웹검색(WebSearch)과 WebFetch.
- **이미지** → Pexels(무료) 먼저. 메타 AI(meta.ai, 무료)는 그 프로젝트 지시서가 허락할 때만.
- 글 작성(writebetter 등)에서는 제미나이 MCP(`mcp__gemini__*`)를 **쓰지 않는다.** 위 방법으로 하고, 무엇으로 대신했는지 작업 기록(note)에 남긴다.
