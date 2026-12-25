// ==========================================================================
// 📷 할 일 사진 · 문서 → 프로젝트별 Paseo 대화 (자동)
//   1) 파일을 끌어다 놓거나 고르면(여러 개 가능) serve.py(POST /photo-tasks)가 Claude에게 읽혀
//      프로젝트별 할 일로 나눈다
//   2) 프로젝트가 정해진 묶음은 곧바로 POST /send-tasks: 그 프로젝트의 Paseo 대화로 보내고,
//      대화는 auto 모드로 스스로 진행한다 (결제 관련만 멈추고 승인을 묻는다 — photo_tasks.py)
//   3) 프로젝트를 못 정한 묶음만 화면에 남는다 → 골라서 「보내기」
// ==========================================================================
(function () {
  const panel = document.getElementById('photo-tasks');
  if (!panel) return;
  const esc = s => (typeof escapeHTML === 'function' ? escapeHTML(s) : String(s));
  const ACCEPT = 'image/png,image/jpeg,image/webp,image/gif,application/pdf,.pdf,.txt,.md,.markdown,.csv,.docx,.odt';

  panel.innerHTML = `
    <div class="photo-head">
      <h2 id="photo-title" class="section-title">📷 할 일 사진 · 문서로 보내기</h2>
      <p>프로젝트별 할 일을 적은 사진 · 문서(PDF · TXT · MD · DOCX · ODT)를 여기에 끌어다 놓거나 고르면,
        프로젝트마다 나눠 그 프로젝트의 Paseo · Claude 대화로 바로 보내고 자동으로 진행해요.
        <b>결제 관련 일만</b> Paseo에서 승인을 물어봐요.</p>
      <label class="photo-btn">파일 고르기
        <input type="file" accept="${ACCEPT}" multiple hidden id="photo-input">
      </label>
    </div>
    <div class="photo-status" id="photo-status" role="status" aria-live="polite"></div>
    <div id="photo-body"></div>`;

  const input = panel.querySelector('#photo-input');
  const statusEl = panel.querySelector('#photo-status');
  const body = panel.querySelector('#photo-body');
  let projects = [];
  let busy = false;

  function setStatus(text, isError) {
    statusEl.textContent = text;
    statusEl.classList.toggle('is-error', !!isError);
  }

  input.addEventListener('change', () => {
    const files = [...input.files];
    input.value = '';
    handleFiles(files);
  });

  // 끌어다 놓기
  ['dragenter', 'dragover'].forEach(t => panel.addEventListener(t, e => {
    e.preventDefault(); panel.classList.add('is-drop');
  }));
  ['dragleave', 'drop'].forEach(t => panel.addEventListener(t, e => {
    e.preventDefault();
    if (t === 'dragleave' && panel.contains(e.relatedTarget)) return;
    panel.classList.remove('is-drop');
  }));
  panel.addEventListener('drop', e => handleFiles([...(e.dataTransfer?.files || [])]));

  async function handleFiles(files) {
    if (!files.length) return;
    if (busy) { setStatus('앞의 파일을 처리하는 중이에요. 끝난 뒤 다시 넣어 주세요.', true); return; }
    busy = true;
    body.innerHTML = '';
    try {
      for (let i = 0; i < files.length; i++) await handleFile(files[i], `(${i + 1}/${files.length}) `);
    } finally {
      busy = false;
    }
  }

  async function handleFile(file, prefix) {
    const box = document.createElement('div');
    box.className = 'photo-file';
    const isImage = (file.type || '').startsWith('image/');
    box.innerHTML = (isImage ? `<img class="photo-preview" alt="올린 사진" src="${URL.createObjectURL(file)}">` : '') +
      `<div class="photo-file-name">📄 ${esc(file.name)}</div><div class="photo-file-body"></div>`;
    body.appendChild(box);
    const fileBody = box.querySelector('.photo-file-body');

    setStatus(`${prefix}Claude가 「${file.name}」을 읽는 중… (30초~1분)`);
    let data;
    try {
      const res = await fetch('photo-tasks', {
        method: 'POST',
        headers: {
          'X-Dashboard': '1',
          'Content-Type': file.type || 'application/octet-stream',
          'X-Filename': encodeURIComponent(file.name),
        },
        body: file,
      });
      data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) throw new Error(data.message || '파일을 읽지 못했어요.');
    } catch (e) {
      fileBody.innerHTML = `<div class="photo-result fail">⚠️ ${esc(e.message === 'Failed to fetch' ? '대시보드 서버에 닿지 못했어요.' : e.message)}</div>`;
      setStatus(`${prefix}「${file.name}」을 읽지 못했어요.`, true);
      return;
    }
    projects = data.projects || [];
    if (!data.groups.length) {
      fileBody.innerHTML = '<div class="photo-result fail">⚠️ 할 일을 찾지 못했어요.</div>';
      setStatus(`${prefix}「${file.name}」에서 할 일을 찾지 못했어요.`, true);
      return;
    }

    renderGroups(fileBody, data.groups);
    const ready = [...fileBody.querySelectorAll('.photo-group')].filter(el => el.querySelector('.pg-project').value);
    const missing = data.groups.length - ready.length;
    if (ready.length) {
      setStatus(`${prefix}${ready.length}개 프로젝트로 바로 보내는 중…`);
      await sendGroups(fileBody, ready);
    }
    const sent = fileBody.querySelectorAll('.photo-result.ok').length;
    setStatus(`${prefix}「${file.name}」 — ${sent}개 프로젝트로 보내 자동 진행 중이에요.` +
      (missing ? ` 프로젝트를 못 정한 묶음 ${missing}개는 골라서 「보내기」를 눌러 주세요.` : ' 결제 관련만 Paseo에서 승인을 물어봐요.'),
      !!missing || sent < ready.length);
  }

  function renderGroups(container, groups) {
    const options = sel => ['<option value="">— 프로젝트 고르기 —</option>']
      .concat(projects.map(p => `<option value="${esc(p)}"${p === sel ? ' selected' : ''}>${esc(p)}</option>`)).join('');
    container.innerHTML = `
      <div class="photo-groups">${groups.map(g => `
        <div class="photo-group">
          <div class="photo-group-top">
            <input type="checkbox" class="pg-on" checked aria-label="이 묶음 보내기">
            <select class="pg-project" aria-label="보낼 프로젝트">${options(g.project)}</select>
          </div>
          <span class="photo-written">적힌 이름: ${esc(g.written || '-')}</span>
          <textarea class="pg-tasks" rows="${Math.min(8, g.tasks.length + 1)}" aria-label="할 일 (한 줄에 하나)">${esc(g.tasks.join('\n'))}</textarea>
          <div class="photo-result"></div>
        </div>`).join('')}
      </div>
      <div class="photo-actions" hidden>
        <button class="photo-btn is-primary photo-send">남은 묶음 보내기</button>
      </div>`;
    container.querySelectorAll('.photo-group').forEach(refreshGroup);
  }

  function refreshGroup(el) {
    const on = el.querySelector('.pg-on').checked;
    el.classList.toggle('is-off', !on);
    el.classList.toggle('is-missing', on && !el.querySelector('.pg-project').value);
    // 아직 안 보낸 묶음이 있으면 「남은 묶음 보내기」를 보인다
    const file = el.closest('.photo-file-body');
    const left = [...file.querySelectorAll('.photo-group')].some(g =>
      g.querySelector('.pg-on').checked && !g.querySelector('.photo-result.ok'));
    file.querySelector('.photo-actions').hidden = !left;
  }

  body.addEventListener('change', e => {
    const g = e.target.closest('.photo-group');
    if (g) refreshGroup(g);
  });

  body.addEventListener('click', async e => {
    const button = e.target.closest('.photo-send');
    if (!button) return;
    const file = button.closest('.photo-file-body');
    const els = [...file.querySelectorAll('.photo-group')].filter(el =>
      el.querySelector('.pg-on').checked && !el.querySelector('.photo-result.ok'));
    const missing = els.filter(el => !el.querySelector('.pg-project').value).length;
    if (missing) { setStatus(`프로젝트를 안 고른 묶음이 ${missing}개 있어요. 고르거나 체크를 꺼 주세요.`, true); return; }
    if (!els.length) { setStatus('보낼 할 일이 없어요.', true); return; }
    button.disabled = true;
    setStatus('보내는 중…');
    await sendGroups(file, els);
    button.disabled = false;
    const fail = els.filter(el => !el.querySelector('.photo-result.ok')).length;
    setStatus(fail ? `${fail}개 묶음을 보내지 못했어요.` : '보냈어요. 결제 관련만 Paseo에서 승인을 물어봐요.', !!fail);
  });

  // 묶음들 → 같은 프로젝트끼리 합쳐 /send-tasks
  async function sendGroups(container, els) {
    const merged = new Map();
    els.forEach(el => {
      const project = el.querySelector('.pg-project').value;
      const tasks = el.querySelector('.pg-tasks').value.split('\n').map(t => t.trim()).filter(Boolean);
      if (!project || !tasks.length) return;
      if (!merged.has(project)) merged.set(project, { project, tasks: [], els: [] });
      const m = merged.get(project);
      m.tasks.push(...tasks); m.els.push(el);
    });
    if (!merged.size) return;
    let results = [];
    try {
      const res = await fetch('send-tasks', {
        method: 'POST',
        headers: { 'X-Dashboard': '1', 'Content-Type': 'application/json' },
        body: JSON.stringify([...merged.values()].map(({ project, tasks }) => ({ project, tasks }))),
      });
      const data = await res.json().catch(() => ({}));
      results = data.results || [];
      if (!results.length) results = [...merged.keys()].map(p => ({ project: p, ok: false, message: data.message || '보내지 못했어요.' }));
    } catch (err) {
      results = [...merged.keys()].map(p => ({ project: p, ok: false, message: '대시보드 서버에 닿지 못했어요.' }));
    }
    results.forEach(r => {
      const m = merged.get(r.project);
      if (!m) return;
      m.els.forEach(el => {
        const out = el.querySelector('.photo-result');
        out.textContent = (r.ok ? '✅ ' : '⚠️ ') + r.message;
        out.className = 'photo-result ' + (r.ok ? 'ok' : 'fail');
        if (r.ok) { // 다시 눌러도 두 번 가지 않게
          el.querySelectorAll('input, select, textarea').forEach(x => { x.disabled = true; });
        }
        refreshGroup(el);
      });
    });
  }
})();
