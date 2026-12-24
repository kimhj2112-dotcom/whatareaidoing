// ==========================================================================
// 📷 할 일 사진 → 프로젝트별 Paseo 대화
//   1) 사진을 고르면 serve.py(POST /photo-tasks)가 Claude에게 읽혀 프로젝트별 할 일로 나눈다
//   2) 프로젝트 · 할 일을 화면에서 고친다 (한 줄에 할 일 하나, 체크를 끄면 안 보낸다)
//   3) 「보내기」 → POST /send-tasks: 프로젝트마다 열린 대화가 있으면 거기에, 없으면 새로 연다
// ==========================================================================
(function () {
  const panel = document.getElementById('photo-tasks');
  if (!panel) return;
  const esc = s => (typeof escapeHTML === 'function' ? escapeHTML(s) : String(s));

  panel.innerHTML = `
    <div class="photo-head">
      <h2 id="photo-title" class="section-title">📷 할 일 사진으로 보내기</h2>
      <p>프로젝트별 할 일을 적은 사진을 올리면, 프로젝트마다 나눠서 그 프로젝트의 Paseo · Claude 대화로 보내요. 보내기 전에 고칠 수 있어요.</p>
      <label class="photo-btn">사진 고르기
        <input type="file" accept="image/png,image/jpeg,image/webp,image/gif" hidden id="photo-input">
      </label>
    </div>
    <div class="photo-status" id="photo-status" role="status" aria-live="polite"></div>
    <div id="photo-body"></div>`;

  const input = panel.querySelector('#photo-input');
  const statusEl = panel.querySelector('#photo-status');
  const body = panel.querySelector('#photo-body');
  let projects = [];

  function setStatus(text, isError) {
    statusEl.textContent = text;
    statusEl.classList.toggle('is-error', !!isError);
  }

  input.addEventListener('change', async () => {
    const file = input.files[0];
    input.value = '';
    if (!file) return;
    body.innerHTML = `<img class="photo-preview" alt="올린 사진" src="${URL.createObjectURL(file)}">`;
    setStatus('Claude가 사진을 읽는 중… (30초~1분)');
    try {
      const res = await fetch('photo-tasks', {
        method: 'POST',
        headers: { 'X-Dashboard': '1', 'Content-Type': file.type || 'application/octet-stream' },
        body: file,
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.ok) throw new Error(data.message || '사진을 읽지 못했어요.');
      projects = data.projects || [];
      if (!data.groups.length) { setStatus('사진에서 할 일을 찾지 못했어요.', true); return; }
      const missing = data.groups.filter(g => !g.project).length;
      setStatus(`${data.groups.length}개 프로젝트로 나눴어요.` +
        (missing ? ` 프로젝트를 못 정한 묶음 ${missing}개는 직접 골라 주세요.` : ' 확인하고 보내기를 누르세요.'));
      renderGroups(data.groups);
    } catch (e) {
      setStatus(e.message === 'Failed to fetch' ? '대시보드 서버에 닿지 못했어요.' : e.message, true);
    }
  });

  function renderGroups(groups) {
    const options = sel => ['<option value="">— 프로젝트 고르기 —</option>']
      .concat(projects.map(p => `<option value="${esc(p)}"${p === sel ? ' selected' : ''}>${esc(p)}</option>`)).join('');
    const preview = body.querySelector('.photo-preview');
    body.innerHTML = (preview ? preview.outerHTML : '') + `
      <div class="photo-groups">${groups.map((g, i) => `
        <div class="photo-group" data-i="${i}">
          <div class="photo-group-top">
            <input type="checkbox" class="pg-on" checked aria-label="이 묶음 보내기">
            <select class="pg-project" aria-label="보낼 프로젝트">${options(g.project)}</select>
          </div>
          <span class="photo-written">사진에는: ${esc(g.written || '-')}</span>
          <textarea class="pg-tasks" rows="${Math.min(8, g.tasks.length + 1)}" aria-label="할 일 (한 줄에 하나)">${esc(g.tasks.join('\n'))}</textarea>
          <div class="photo-result"></div>
        </div>`).join('')}
      </div>
      <div class="photo-actions">
        <button class="photo-btn is-primary" id="photo-send">각 프로젝트로 보내기</button>
        <button class="photo-btn" id="photo-clear">지우기</button>
      </div>`;
    body.querySelectorAll('.photo-group').forEach(refreshGroup);
  }

  function refreshGroup(el) {
    const on = el.querySelector('.pg-on').checked;
    el.classList.toggle('is-off', !on);
    el.classList.toggle('is-missing', on && !el.querySelector('.pg-project').value);
  }

  body.addEventListener('change', e => {
    const g = e.target.closest('.photo-group');
    if (g) refreshGroup(g);
  });

  body.addEventListener('click', async e => {
    if (e.target.id === 'photo-clear') { body.innerHTML = ''; setStatus(''); return; }
    if (e.target.id !== 'photo-send') return;
    const button = e.target;

    // 같은 프로젝트로 고른 묶음은 하나로 합친다
    const merged = new Map();
    let missing = 0;
    body.querySelectorAll('.photo-group').forEach(el => {
      if (!el.querySelector('.pg-on').checked) return;
      const project = el.querySelector('.pg-project').value;
      const tasks = el.querySelector('.pg-tasks').value.split('\n').map(t => t.trim()).filter(Boolean);
      if (!tasks.length) return;
      if (!project) { missing++; return; }
      if (!merged.has(project)) merged.set(project, { project, tasks: [], els: [] });
      const m = merged.get(project);
      m.tasks.push(...tasks); m.els.push(el);
    });
    if (missing) { setStatus(`프로젝트를 안 고른 묶음이 ${missing}개 있어요. 고르거나 체크를 꺼 주세요.`, true); return; }
    if (!merged.size) { setStatus('보낼 할 일이 없어요.', true); return; }

    button.disabled = true;
    setStatus(`${merged.size}개 프로젝트로 보내는 중…`);
    try {
      const items = [...merged.values()];
      const res = await fetch('send-tasks', {
        method: 'POST',
        headers: { 'X-Dashboard': '1', 'Content-Type': 'application/json' },
        body: JSON.stringify(items.map(({ project, tasks }) => ({ project, tasks }))),
      });
      const data = await res.json().catch(() => ({}));
      const results = data.results || [];
      results.forEach(r => {
        const m = merged.get(r.project);
        if (!m) return;
        m.els.forEach(el => {
          const out = el.querySelector('.photo-result');
          out.textContent = (r.ok ? '✅ ' : '⚠️ ') + r.message;
          out.className = 'photo-result ' + (r.ok ? 'ok' : 'fail');
          if (r.ok) el.querySelector('.pg-on').checked = false; // 다시 눌러도 두 번 가지 않게
          refreshGroup(el);
        });
      });
      const okCount = results.filter(r => r.ok).length;
      setStatus(results.length
        ? `${okCount}/${results.length}개 프로젝트로 보냈어요. 대화는 Paseo 앱에서 이어 가요.`
        : (data.message || '보내지 못했어요.'), okCount < results.length || !results.length);
    } catch (err) {
      setStatus('대시보드 서버에 닿지 못했어요.', true);
    } finally {
      button.disabled = false;
    }
  });
})();
