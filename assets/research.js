(() => {
  const P = window.PAPERS || [];
  const $ = s => document.querySelector(s);
  const res = $('#results'), count = $('#count'), q = $('#q');
  const slug = s => s.toLowerCase().replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '');
  const params = new URLSearchParams(location.search);
  const state = { theme: params.get('theme') || '', stage: params.get('stage') || '', q: params.get('q') || '' };
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const PIPE = ['revise_resubmit', 'submitted'];
  const ORDER = { revise_resubmit: 0, submitted: 1, working_paper: 2, in_progress: 3, permanent_wp: 4 };

  function item(p) {
    let meta;
    if (p.kind === 'article') meta = `<cite>${esc(p.venue)}</cite>${p.volume ? ' ' + esc(p.volume) : ''}`;
    else if (p.stage === 'permanent_wp') meta = `${esc(p.venue)}, ${p.year}`;
    else meta = `<span class="tag t-${p.stage}">${esc(p.stage_label)}${p.round ? ', round ' + p.round : ''}</span>${p.venue ? ' <cite>' + esc(p.venue) + '</cite>' : ''}`;
    return `<li class="paper">${p.link ? `<a class="ptitle" href="${esc(p.link)}">${esc(p.title)}</a>` : `<span class="ptitle">${esc(p.title)}</span>`}
      <span class="pmeta">${meta}${p.authors ? `<span class="auth">${esc(p.authors)}</span>` : ''}</span></li>`;
  }

  function render() {
    const words = state.q.toLowerCase().split(/\s+/).filter(Boolean);
    const list = P.filter(p => p.kind !== 'chapter')
      .filter(p => !state.theme || p.themes.some(t => slug(t) === state.theme))
      .filter(p => !state.stage || (state.stage === 'pipeline' ? PIPE.includes(p.stage) : state.stage === 'in_progress' ? ['working_paper', 'in_progress', 'permanent_wp'].includes(p.stage) : p.stage === state.stage))
      .filter(p => words.every(w => `${p.title} ${p.authors} ${p.venue}`.toLowerCase().includes(w)));

    const working = list.filter(p => p.kind === 'working').sort((a, b) => ORDER[a.stage] - ORDER[b.stage]);
    const pubs = list.filter(p => p.kind === 'article');
    const byYear = {};
    pubs.forEach(p => (byYear[p.year] ||= []).push(p));
    let html = '';
    if (working.length) html += `<div class="yeargroup"><h3>Working</h3><ul class="papers">${working.map(item).join('')}</ul></div>`;
    Object.keys(byYear).sort((a, b) => (isNaN(b) ? 1e9 : b) - (isNaN(a) ? 1e9 : a)).forEach(y => {
      html += `<div class="yeargroup"><h3>${y}</h3><ul class="papers">${byYear[y].map(item).join('')}</ul></div>`;
    });
    res.innerHTML = html || `<p class="empty muted">No papers match. Clear the search or choose another theme.</p>`;
    count.textContent = `Showing ${list.length} of ${P.filter(p => p.kind !== 'chapter').length} papers`;

    document.querySelectorAll('#themes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.theme === state.theme));
    document.querySelectorAll('#stages button').forEach(b => b.setAttribute('aria-pressed', b.dataset.stage === state.stage));
    const u = new URLSearchParams();
    Object.entries(state).forEach(([k, v]) => v && u.set(k, v));
    history.replaceState(null, '', u.toString() ? '?' + u : location.pathname);
  }

  document.querySelectorAll('#themes button').forEach(b => b.addEventListener('click', () => { state.theme = b.dataset.theme; render(); }));
  document.querySelectorAll('#stages button').forEach(b => b.addEventListener('click', () => { state.stage = b.dataset.stage; render(); }));
  q.value = state.q;
  q.addEventListener('input', () => { state.q = q.value.trim(); render(); });
  render();
})();
