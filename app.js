// ==========================================================================
// 2. 유틸리티 함수 (날짜 포맷, D-day 계산, 상태 매핑, XSS 방지)
// ==========================================================================

/** HTML 이스케이프 처리 */
function escapeHTML(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/** 오늘 날짜 문자열 반환 (예: 2026-11-22 (일)) */
function getTodayFormatted() {
  const now = new Date();
  const days = ['일', '월', '화', '수', '목', '금', '토'];
  const yyyy = now.getFullYear();
  const mm = String(now.getMonth() + 1).padStart(2, '0');
  const dd = String(now.getDate()).padStart(2, '0');
  const dayName = days[now.getDay()];
  return `${yyyy}-${mm}-${dd} (${dayName})`;
}

/** 목표일 기준 D-day 텍스트 및 기한 초과 여부 반환 */
function calcDDay(dueStr) {
  if (!dueStr) return { label: '날짜 미정', isOverdue: false };
  const today = new Date();
  today.setHours(0, 0, 0, 0);

  const [y, m, d] = dueStr.split('-').map(Number);
  const dueDate = new Date(y, m - 1, d);
  dueDate.setHours(0, 0, 0, 0);

  const diffDays = Math.round((dueDate - today) / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return { label: 'D-Day', isOverdue: false };
  if (diffDays > 0) return { label: `D-${diffDays}`, isOverdue: false };
  return { label: `D+${Math.abs(diffDays)}`, isOverdue: true };
}

/** 상태 이모지를 CSS 클래스 및 한국어 라벨로 매핑 */
function getStatusInfo(symbol) {
  switch (symbol) {
    case '✅':
      return { className: 'status-ok', label: '✅ 됨' };
    case '⚠️':
    case '⚠':
      return { className: 'status-warn', label: '⚠️ 막힘' };
    case '❌':
      return { className: 'status-no', label: '❌ 아직' };
    case '⏸':
    case '⏸️':
      return { className: 'status-hold', label: '⏸ 보류' };
    default:
      return { className: 'status-no', label: escapeHTML(symbol) };
  }
}

// 카드를 누르면 여는 사이트: PC에서 보면 PC 주소, 폰(Tailscale)에서 보면 폰 주소. 웹 화면이 없으면 빈칸
const ON_PC = ['127.0.0.1', 'localhost'].includes(location.hostname);
function siteOf(project) {
  const url = (ON_PC && project.pcUrl) || project.phoneUrl || '';
  return { url, label: ON_PC && project.pcUrl ? '💻 PC 주소' : '📱 폰 주소' };
}

// ==========================================================================
// 2-1. 카드의 「Claude 대화」 버튼 (웹 화면이 없는 프로젝트는 카드 자체) → Paseo의 Claude 대화
//   누르면 serve.py(POST /open)가 Paseo에 Claude 에이전트를 볼트 폴더에서 연다.
//   - 대화는 Paseo 앱(PC · 폰)에서 이어 간다. 폰에서 대시보드를 눌러도 PC에서 돈다
//   - 같은 프로젝트를 다시 누르면 새로 만들지 않고 이미 연 대화를 알려 준다
// ==========================================================================
let toastTimer;
function showToast(message, isError) {
  let toast = document.querySelector('.toast');
  if (!toast) {
    toast = document.createElement('div');
    toast.className = 'toast';
    toast.setAttribute('role', 'status');
    toast.setAttribute('aria-live', 'polite');
    document.body.appendChild(toast);
  }
  toast.textContent = message;
  toast.classList.toggle('is-error', !!isError);
  toast.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('is-visible'), 5000);
}

async function openInPaseo(name) {
  try {
    const res = await fetch('open?project=' + encodeURIComponent(name), {
      method: 'POST',
      headers: { 'X-Dashboard': '1' },
    });
    const body = await res.json().catch(() => ({}));
    showToast(body.message || (res.ok ? 'Paseo에 대화를 열었어요.' : '대화를 열지 못했어요.'), !res.ok);
  } catch (e) {
    showToast('대시보드 서버에 닿지 못했어요. serve.py가 켜져 있는지 봐 주세요.', true);
  }
}

// ==========================================================================
// 3. 대시보드 렌더링 엔진
// ==========================================================================
function renderDashboard(data) {
  const app = document.getElementById('app');

  // 요약 통계 계산
  const projectCount = data.projects.length;
  const totalDone = data.projects.reduce((acc, p) => acc + p.done, 0);
  const totalTasks = data.projects.reduce((acc, p) => acc + p.total, 0);
  const completionRate = totalTasks > 0 ? Math.round((totalDone / totalTasks) * 100) : 0;
  const blockedConnections = data.connections.filter(c => String(c.status).startsWith('⚠')).length;

  // 1. 맨 위 요약 줄 HTML
  const summaryHTML = `
    <header class="summary-bar" aria-label="전체 요약">
      <div class="summary-item">
        <span class="summary-label">오늘 날짜</span>
        <span class="summary-value">${escapeHTML(getTodayFormatted())}</span>
      </div>
      <div class="summary-item">
        <span class="summary-label">진행 중 프로젝트</span>
        <span class="summary-value">${projectCount}개</span>
      </div>
      <div class="summary-item">
        <span class="summary-label">전체 할 일 완료율</span>
        <span class="summary-value">${completionRate}% <small style="font-size:14px;font-weight:500;color:var(--text-secondary);">(${totalDone}/${totalTasks})</small></span>
      </div>
      <div class="summary-item">
        <span class="summary-label">막힌 연결 (⚠️)</span>
        <span class="summary-value ${blockedConnections > 0 ? 'has-warning' : ''}">${blockedConnections}건</span>
      </div>
      <a class="summary-item" href="phone.html" style="text-decoration:none;color:inherit;">
        <span class="summary-label">바로 가기</span>
        <span class="summary-value">📱 폰 주소 모음</span>
      </a>
    </header>
  `;

  // 2. 프로젝트 카드 5장 HTML
  const projectsCardsHTML = data.projects.map(project => {
    const percent = project.total > 0 ? Math.round((project.done / project.total) * 100) : 0;
    const dday = calcDDay(project.due);
    const suggestionClass = project.dueIsSuggestion ? 'is-suggestion' : '';
    const overdueClass = dday.isOverdue ? 'is-overdue' : '';
    const dueSuffix = project.dueIsSuggestion ? ' (제안)' : '';
    const site = siteOf(project);
    const hint = site.url ? site.label : 'Paseo · Claude에서 열기';

    return `
      <article class="project-card is-link" role="link" tabindex="0"
        data-project="${escapeHTML(project.name)}"
        data-url="${escapeHTML(site.url)}"
        title="${site.url ? escapeHTML(site.url) : '웹 화면이 없어서 Paseo에 Claude 대화가 열려요'}"
        aria-label="${escapeHTML(project.name)} — ${hint}">
        <div class="project-top">
          <div class="project-title-row">
            <h3 class="project-name">${escapeHTML(project.name)}</h3>
            <span class="due-badge ${suggestionClass} ${overdueClass}" title="목표일${dueSuffix}">
              ${project.due ? escapeHTML(project.due) + ' · ' : ''}${dday.label}${project.due ? dueSuffix : ''}
            </span>
          </div>
          <p class="project-goal">${escapeHTML(project.goal)}</p>
        </div>

        <div class="progress-area">
          <div class="progress-info">
            <span>진행률 ${percent}%</span>
            <span>${project.total ? project.done + ' / ' + project.total : '-'}</span>
          </div>
          <div class="progress-track" role="progressbar" aria-valuenow="${percent}" aria-valuemin="0" aria-valuemax="100">
            <div class="progress-bar" style="width: ${percent}%;"></div>
          </div>
        </div>

        <div class="project-footer">
          <div class="next-task ${project.next ? '' : 'is-empty'}">
            <span class="next-label">다음</span>
            <span>${project.next ? escapeHTML(project.next) : (project.total ? '할 일 모두 끝' : '할 일 노트 없음')}</span>
          </div>
          <div class="card-bottom-row">
            <span class="open-hint">${hint} <span class="launch-arrow" aria-hidden="true">↗</span></span>
            ${site.url ? '<button type="button" class="phone-link paseo-btn" title="Paseo에 Claude 대화를 열어요">💬 Claude 대화</button>' : ''}
            <span class="last-edited">마지막 노트 수정: ${escapeHTML(project.lastEdited)}</span>
          </div>
        </div>
      </article>
    `;
  }).join('');

  const projectsSectionHTML = `
    <section class="section" aria-labelledby="sec-projects">
      <div class="section-header">
        <h2 id="sec-projects" class="section-title">진행 중인 프로젝트</h2>
      </div>
      <div class="projects-grid">
        ${projectsCardsHTML}
      </div>
    </section>
  `;

  // 3. AI 비서 역할 카드 HTML
  const assistantsCardsHTML = data.assistants.map(assistant => {
    const statusInfo = getStatusInfo(assistant.status);
    return `
      <article class="assistant-card">
        <div class="assistant-header">
          <div class="assistant-name-wrap">
            <h3 class="assistant-name">${escapeHTML(assistant.name)}</h3>
            <span class="where-badge">${escapeHTML(assistant.where)}</span>
          </div>
          <span class="status-badge ${statusInfo.className}">${statusInfo.label}</span>
        </div>
        <p class="assistant-role">${escapeHTML(assistant.role)}</p>
        <div class="assistant-projects">
          쓰는 프로젝트: <span>${escapeHTML(assistant.projects)}</span>
        </div>
      </article>
    `;
  }).join('');

  const assistantsSectionHTML = `
    <section class="section" aria-labelledby="sec-assistants">
      <div class="section-header">
        <h2 id="sec-assistants" class="section-title">AI 비서 역할</h2>
      </div>
      <div class="assistants-grid">
        ${assistantsCardsHTML}
      </div>
    </section>
  `;

  // 4. 연결 현황 HTML
  const connectionsCardsHTML = data.connections.map(conn => {
    const statusInfo = getStatusInfo(conn.status);
    const memoHTML = conn.memo && conn.memo.trim() !== ''
      ? `<span class="conn-memo">${escapeHTML(conn.memo)}</span>`
      : '';

    return `
      <article class="connection-card ${statusInfo.className}">
        <div class="conn-top">
          <h3 class="conn-name">${escapeHTML(conn.name)}</h3>
          <span class="status-badge ${statusInfo.className}">${statusInfo.label}</span>
        </div>
        <div class="conn-link">${escapeHTML(conn.link)}</div>
        <div class="conn-bottom">
          <span class="conn-used">사용처: ${escapeHTML(conn.usedBy)}</span>
          ${memoHTML}
        </div>
      </article>
    `;
  }).join('');

  const connectionsSectionHTML = `
    <section class="section" aria-labelledby="sec-connections">
      <div class="section-header">
        <h2 id="sec-connections" class="section-title">연결 현황</h2>
      </div>
      <div class="connections-grid">
        ${connectionsCardsHTML}
      </div>
    </section>
  `;

  // 5. 맨 아래 마지막 갱신 시각 HTML
  const footerHTML = `
    <footer class="footer-updated">
      마지막 갱신 시각: ${escapeHTML(data.updated)}
    </footer>
  `;

  // 전체 조립
  app.innerHTML = summaryHTML + projectsSectionHTML + assistantsSectionHTML + connectionsSectionHTML + footerHTML;
}

// ==========================================================================
// 4. data.json 읽기 — serve.py가 부를 때마다 볼트 노트를 다시 읽는다
// ==========================================================================
const REFRESH_MS = 60 * 1000; // 1분마다 다시 읽기

function showMessage(text) {
  document.getElementById('app').innerHTML = `<div class="status-box">${text}</div>`;
}

async function load() {
  try {
    const res = await fetch('data.json?t=' + Date.now(), { cache: 'no-store' });
    const data = await res.json();
    if (data.error) {
      showMessage(escapeHTML(data.error));
      return;
    }
    renderDashboard(data);
    showGeminiBanner();
  } catch (e) {
    showMessage('데이터를 읽지 못했어요.<br>VS Code 터미널에서 <code>python serve.py</code>를 실행하면 이 페이지가 저절로 열려요.');
  }
}

// 제미나이 결제 승인을 기다리는 것이 있으면 맨 위에 알림 (누르면 gemini.html)
async function showGeminiBanner() {
  try {
    const res = await fetch('api/gemini?t=' + Date.now(), { cache: 'no-store' });
    const g = await res.json();
    const n = Object.keys(g.pending || {}).length;
    document.querySelector('.gemini-banner')?.remove();
    if (!n) return;
    const a = document.createElement('a');
    a.className = 'gemini-banner phone-link';
    a.href = 'gemini.html';
    a.textContent = `💳 제미나이 결제 승인 기다리는 것 ${n}건 — 눌러서 보기`;
    document.getElementById('app').prepend(a);
  } catch (e) { /* 옛 serve.py면 조용히 넘어간다 */ }
}

// 카드 클릭 / Enter · Space → 그 프로젝트 사이트를 새 창으로 (웹 화면이 없으면 Paseo의 Claude 대화)
// 누르는 순간 효과(눌림 + 상단 빔)를 잠깐 보여 준다
const OPEN_DELAY_MS = 300;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

function openCard(card) {
  if (!card || card.classList.contains('is-opening')) return;
  if (!card.dataset.url) {
    openChat(card);
    return;
  }
  card.classList.add('is-opening');
  window.open(card.dataset.url, '_blank', 'noopener'); // 누른 순간 바로 열어야 폰에서 팝업으로 막히지 않는다
  setTimeout(() => card.classList.remove('is-opening'), reduceMotion.matches ? 0 : OPEN_DELAY_MS);
}

function openChat(card) {
  if (!card || card.classList.contains('is-opening')) return;
  card.classList.add('is-opening');
  showToast('Paseo에 Claude 대화를 여는 중…');
  const started = Date.now();
  openInPaseo(card.dataset.project).finally(() => {
    const wait = Math.max(0, (reduceMotion.matches ? 0 : OPEN_DELAY_MS) - (Date.now() - started));
    setTimeout(() => card.classList.remove('is-opening'), wait);
  });
}

document.addEventListener('click', (e) => {
  const chat = e.target.closest('.paseo-btn');
  if (chat) {
    openChat(chat.closest('.project-card'));
    return;
  }
  if (e.target.closest('.phone-link')) return; // 결제 승인 알림 등은 그 링크만 연다
  openCard(e.target.closest('.project-card.is-link'));
});

document.addEventListener('keydown', (e) => {
  if (e.key !== 'Enter' && e.key !== ' ') return;
  if (e.target.closest && e.target.closest('.phone-link')) return;
  const card = e.target.closest && e.target.closest('.project-card.is-link');
  if (!card) return;
  e.preventDefault();
  openCard(card);
});

document.addEventListener('DOMContentLoaded', () => {
  load();
  setInterval(load, REFRESH_MS);
  // 다른 창에 있다가 돌아오면 바로 다시 읽기
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') load();
  });
});
