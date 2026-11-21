'use strict';
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const S = {books: [], meta: null, book: null, entities: [], assertions: [], chapters: [], stats: {}, preds: {}, mods: {}, types: {},
           filter: {page: 0, pageSize: 100, rows: [], chapterFilter: null}, graph: null, graphState: null};

function api(path) { return fetch(path, {cache: 'no-store'}).then(r => { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }); }

function show(view) {
  $('shelfView').classList.toggle('hidden', view !== 'shelf');
  $('bookView').classList.toggle('hidden', view !== 'book');
  $('backShelf').classList.toggle('hidden', view !== 'book');
}

function switchTab(name) {
  document.querySelectorAll('.tab').forEach(t => t.classList.toggle('active', t.dataset.p === name));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'p-' + name));
  if (name === 'graph') drawGraph();
  if (name === 'search') runSearch();
}

function addOptions(sel, values, placeholder) {
  sel.innerHTML = '<option value="">' + esc(placeholder) + '</option>' + values.map(v => `<option value="${esc(v)}">${esc(v)}</option>`).join('');
}

async function loadShelf() {
  try {
    const d = await api('/api/books');
    S.books = d.books || [];
    $('shelf').innerHTML = S.books.map(b => `
      <div class="bookcard" data-id="${esc(b.id)}">
        <h3>${esc(b.title || b.id)}</h3>
        <div class="muted">${esc(b.author || '')}${b.author ? ' · ' : ''}${b.chapters ?? '?'} 章</div>
        <span class="tag">技术积累 · 只读</span>
        <div class="nums"><span>实体 ${b.entities ?? '?'}</span><span>断言 ${b.assertions ?? '?'}</span></div>
      </div>`).join('');
    $('shelfEmpty').classList.toggle('hidden', S.books.length > 0);
    $('shelf').querySelectorAll('.bookcard').forEach(el => el.onclick = () => openBook(el.dataset.id));
    show('shelf');
  } catch (e) { $('shelfEmpty').textContent = '无法加载书库：' + e.message; $('shelfEmpty').classList.remove('hidden'); }
}

function aggregate(book) {
  const ents = new Map(), asserts = [], preds = {}, mods = {}, types = {};
  const chapters = (book.chapters || []).map(ch => ({no: ch.no, title: ch.title || '', error: ch.error || null,
    entities: (ch.entities || []).length, assertions: (ch.assertions || []).length, events: (ch.events || []).length}));
  for (const ch of book.chapters || []) {
    for (const e of ch.entities || []) {
      const name = String(e.name || '').trim(); if (!name) continue;
      const type = String(e.type || 'unknown');
      const rec = ents.get(name) || {name, types: new Set(), assertions: []};
      rec.types.add(type); ents.set(name, rec);
      types[type] = (types[type] || 0) + 1;
    }
    for (const a of ch.assertions || []) {
      const subj = String(a.subject || '').trim(), obj = String(a.object || '').trim();
      if (!subj || !obj) continue;
      const rec = {subject: subj, predicate: String(a.predicate || ''), object: obj,
                   modality: String(a.modality || ''), quote: String(a.quote || ''), chapter: ch.no, chapter_title: ch.title || ''};
      asserts.push(rec);
      preds[rec.predicate] = (preds[rec.predicate] || 0) + 1;
      mods[rec.modality] = (mods[rec.modality] || 0) + 1;
      for (const n of [subj, obj]) {
        if (!ents.has(n)) ents.set(n, {name: n, types: new Set(['unknown']), assertions: []});
        ents.get(n).assertions.push(rec);
      }
    }
  }
  S.entities = [...ents.values()].map(e => ({name: e.name, type: [...e.types][0], types: [...e.types], degree: e.assertions.length}));
  S.assertions = asserts;
  S.chapters = chapters;
  S.stats = book.stats || {};
  S.preds = preds; S.mods = mods; S.types = types;
}

async function openBook(id) {
  try {
    const d = await api('/api/books/' + encodeURIComponent(id));
    S.meta = d.meta; S.book = d.book; S.graph = null; S.graphState = null; S.filter.page = 0; aggregate(d.book);
    $('bookTitle').textContent = S.meta.title || id;
    $('bookMeta').textContent = `${S.meta.author || ''}${S.meta.author ? ' · ' : ''}${S.chapters.length} 章 · 实体 ${S.entities.length} · 断言 ${S.assertions.length}（AI 抽取，未经人工校对）`;
    $('bookBadges').innerHTML = '<span class="badge warn">NOT A DEMO / NOT A RELEASE</span><span class="badge">技术积累</span><span class="badge">引文 ≤200 字</span>';
    show('book');
    switchTab('overview');
    renderOverview(); renderEntities(); renderAssertions(); renderChapters(); fillFilters();
    $('footStatus').textContent = '当前：' + (S.meta.title || id);
  } catch (e) { alert('打开书籍失败：' + e.message); }
}

function renderOverview() {
  const kpis = [
    ['章节', S.chapters.length], ['实体', S.entities.length], ['断言', S.assertions.length],
    ['谓词种类', Object.keys(S.preds).length], ['模态种类', Object.keys(S.mods).length], ['实体类型', Object.keys(S.types).length]
  ];
  $('kpis').innerHTML = kpis.map(k => `<div class="kpi"><b>${esc(k[1])}</b><span>${esc(k[0])}</span></div>`).join('');
  const max = Math.max(1, ...Object.values(S.preds));
  $('predBars').innerHTML = '<div class="bars">' + Object.entries(S.preds).sort((a,b)=>b[1]-a[1]).map(([k,v]) =>
    `<div class="bar"><span>${esc(k)}</span><div class="track"><div class="fill" style="width:${Math.round(v/max*100)}%"></div></div><span class="muted">${v}</span></div>`).join('') + '</div>';
}

let curEnt = null;
function renderEntities() {
  const q = $('entQ').value.trim().toLowerCase(), t = $('entType').value;
  const rows = S.entities.filter(e => (!t || e.type === t) && (!q || e.name.toLowerCase().includes(q)))
    .sort((a,b) => b.degree - a.degree).slice(0, 500);
  $('entCount').textContent = rows.length + ' 个';
  $('entList').innerHTML = rows.map(e => `<div class="item ${curEnt===e.name?'active':''}" data-n="${esc(e.name)}">
      <span class="tag">${esc(e.type)}</span><b>${esc(e.name)}</b> <span class="muted">· ${e.degree} 条</span></div>`).join('')
      || '<p class="muted" style="padding:10px">无匹配</p>';
  $('entList').querySelectorAll('.item').forEach(el => el.onclick = () => { curEnt = el.dataset.n; renderEntities(); renderEntityDetail(curEnt); });
}
function renderEntityDetail(name) {
  const rows = S.assertions.filter(a => a.subject === name || a.object === name).slice(0, 300);
  $('entDetail').innerHTML = `<h3>${esc(name)}</h3><p class="muted">${rows.length} 条相关断言</p>` +
    '<div class="list" style="max-height:460px">' + rows.map(a =>
      `<div class="item" style="cursor:default"><span class="tag">第${esc(a.chapter)}章</span>${esc(a.subject)} <b>${esc(a.predicate)}</b> ${esc(a.object)} <span class="muted">· ${esc(a.modality)}</span>${a.quote ? `<p class="quote">${esc(a.quote)}</p>` : ''}</div>`
    ).join('') + '</div>';
}

function renderAssertions() {
  const q = $('asQ').value.trim().toLowerCase();
  const p = $('asPred').value, m = $('asModal').value, ch = $('asChapter').value;
  let rows = S.assertions.filter(a => (!p || a.predicate === p) && (!m || a.modality === m) &&
    (!ch || String(a.chapter) === ch) && (!q || (a.subject + ' ' + a.predicate + ' ' + a.object).toLowerCase().includes(q)));
  S.filter.rows = rows;
  const pages = Math.max(1, Math.ceil(rows.length / S.filter.pageSize));
  S.filter.page = Math.min(S.filter.page, pages - 1);
  const start = S.filter.page * S.filter.pageSize;
  const pageRows = rows.slice(start, start + S.filter.pageSize);
  $('asCount').textContent = rows.length + ' 条';
  $('asPage').textContent = `第 ${S.filter.page + 1}/${pages} 页`;
  $('asBody').innerHTML = pageRows.map((a, i) =>
    `<tr data-i="${start + i}"><td>${esc(a.chapter)}</td><td>${esc(a.subject)}</td><td>${esc(a.predicate)}</td><td>${esc(a.object)}</td><td>${esc(a.modality)}</td></tr>`).join('')
    || '<tr><td colspan="5" class="muted">无匹配</td></tr>';
  $('asBody').querySelectorAll('tr[data-i]').forEach(tr => tr.onclick = () => showQuote(rows[+tr.dataset.i]));
}
function showQuote(a) {
  $('quoteBox').classList.remove('hidden');
  $('quoteText').textContent = a.quote || '（该断言无可用引文：抽取时未定位到原文片段）';
  $('quoteText').dataset.meta = `第${a.chapter}章 · ${a.subject} ${a.predicate} ${a.object}`;
}

function renderChapters() {
  $('chBody').innerHTML = S.chapters.map(c =>
    `<tr data-ch="${esc(c.no)}"><td>${esc(c.no)}</td><td>${esc(c.title)}</td><td>${c.entities}</td><td>${c.assertions}</td><td>${c.events}</td></tr>`).join('');
  $('chBody').querySelectorAll('tr').forEach(tr => tr.onclick = () => {
    switchTab('assertions');
    $('asChapter').value = tr.dataset.ch;
    S.filter.page = 0;
    renderAssertions();
  });
}

function runSearch() {
  const q = $('globalQ').value.trim().toLowerCase();
  const ents = q ? S.entities.filter(e => e.name.toLowerCase().includes(q)).slice(0, 100) : [];
  const as = q ? S.assertions.filter(a => (a.subject + ' ' + a.predicate + ' ' + a.object + ' ' + (a.quote || '')).toLowerCase().includes(q)).slice(0, 100) : [];
  const chs = q ? S.chapters.filter(c => String(c.title).toLowerCase().includes(q) || String(c.no) === q) : [];
  $('searchEntities').innerHTML = '<h3>实体</h3>' + (ents.map(e => `<div class="item" data-n="${esc(e.name)}"><b>${esc(e.name)}</b> <span class="muted">${esc(e.type)}</span></div>`).join('') || '<p class="muted">无</p>');
  $('searchAssertions').innerHTML = '<h3>断言</h3>' + (as.map(a => `<div class="item"><span class="tag">第${esc(a.chapter)}章</span>${esc(a.subject)} <b>${esc(a.predicate)}</b> ${esc(a.object)}${a.quote ? `<p class="quote">${esc(a.quote)}</p>` : ''}</div>`).join('') || '<p class="muted">无</p>');
  $('searchChapters').innerHTML = '<h3>章节</h3>' + (chs.map(c => `<div class="item" data-ch="${esc(c.no)}"><b>第${esc(c.no)}章</b> ${esc(c.title)}</div>`).join('') || '<p class="muted">无</p>');
  $('searchEntities').querySelectorAll('[data-n]').forEach(el => el.onclick = () => { switchTab('entities'); $('entQ').value = el.dataset.n; renderEntities(); renderEntityDetail(el.dataset.n); });
  $('searchChapters').querySelectorAll('[data-ch]').forEach(el => el.onclick = () => { switchTab('chapters'); });
}

// ---------------- graph ----------------
function buildGraph() {
  const nodes = S.entities.filter(e => e.degree > 0).sort((a,b)=>b.degree-a.degree).slice(0, 400);
  const ids = new Set(nodes.map(n => n.name));
  const edges = S.assertions.filter(a => ids.has(a.subject) && ids.has(a.target || a.object))
    .map(a => ({source: a.subject, target: a.object, label: a.predicate})).slice(0, 1200);
  S.graph = {nodes: nodes.map(n => ({id: n.name, type: n.type, degree: n.degree})), edges};
  const pos = (window.GraphAnalysis && GraphAnalysis.forceLayout)
    ? GraphAnalysis.forceLayout(S.graph) : null;
  S.graphState = {nodes: S.graph.nodes.map(n => {
    const p = pos && pos.get(n.id) || {x: (Math.random()-.5)*400, y: (Math.random()-.5)*400};
    return {...n, x: p.x, y: p.y, vx: 0, vy: 0};
  }), edges: S.graph.edges, view: {x: 0, y: 0, k: 1}, drag: null, hover: null};
}
const canvas = $('graph'), ctx = canvas.getContext('2d');
function drawGraph() {
  if (!S.graph) buildGraph();
  const st = S.graphState; const dpr = window.devicePixelRatio || 1;
  const rect = canvas.getBoundingClientRect();
  canvas.width = rect.width * dpr; canvas.height = 560 * dpr;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const W = rect.width, H = 560;
  ctx.clearRect(0, 0, W, H);
  ctx.save(); ctx.translate(W/2 + st.view.x, H/2 + st.view.y); ctx.scale(st.view.k, st.view.k);
  const byId = new Map(st.nodes.map(n => [n.id, n]));
  ctx.strokeStyle = 'rgba(148,163,184,.35)'; ctx.lineWidth = 1;
  for (const e of st.edges) { const a = byId.get(e.source), b = byId.get(e.target); if (!a || !b) continue;
    ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke(); }
  const colors = {person:'#60a5fa', place:'#34d399', org:'#fbbf24', item:'#f472b6', unknown:'#94a3b8'};
  for (const n of st.nodes) {
    const r = Math.min(14, 4 + Math.sqrt(n.degree || 1) * 2);
    ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, Math.PI * 2);
    ctx.fillStyle = colors[n.type] || colors.unknown; ctx.fill();
    ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 1; ctx.stroke();
    if (n === st.hover) { ctx.fillStyle = '#fff'; ctx.font = '12px sans-serif'; ctx.fillText(n.id, n.x + r + 4, n.y + 4); }
  }
  ctx.restore();
  $('graphCount').textContent = `节点 ${st.nodes.length} / 边 ${st.edges.length}`;
}
canvas.addEventListener('mousemove', ev => {
  if (!S.graphState) return;
  const rect = canvas.getBoundingClientRect(); const x = ev.clientX - rect.left, y = ev.clientY - rect.top;
  const st = S.graphState; const wx = (x - rect.width/2 - st.view.x)/st.view.k, wy = (y - 280 - st.view.y)/st.view.k;
  st.hover = st.nodes.find(n => Math.hypot(n.x-wx, n.y-wy) < 16) || null;
  canvas.style.cursor = st.hover ? 'pointer' : (st.drag ? 'grabbing' : 'grab');
  drawGraph();
});
canvas.addEventListener('wheel', ev => { if (!S.graphState) return; ev.preventDefault();
  S.graphState.view.k = Math.max(.3, Math.min(3, S.graphState.view.k * (ev.deltaY < 0 ? 1.1 : .9))); drawGraph(); }, {passive:false});
canvas.addEventListener('mousedown', ev => { if (!S.graphState) return;
  const r = canvas.getBoundingClientRect(); S.graphState.drag = {x:ev.clientX, y:ev.clientY, ox:S.graphState.view.x, oy:S.graphState.view.y}; });
window.addEventListener('mouseup', () => { if (S.graphState) S.graphState.drag = null; });
window.addEventListener('mousemove', ev => { if (!S.graphState || !S.graphState.drag) return;
  S.graphState.view.x = S.graphState.drag.ox + ev.clientX - S.graphState.drag.x;
  S.graphState.view.y = S.graphState.drag.oy + ev.clientY - S.graphState.drag.y; drawGraph(); });
canvas.addEventListener('click', () => { if (S.graphState && S.graphState.hover) { switchTab('entities'); $('entQ').value = S.graphState.hover.id; renderEntities(); renderEntityDetail(S.graphState.hover.id); } });
window.addEventListener('resize', () => { if (S.graph) drawGraph(); });

// ---------------- wiring ----------------
document.querySelectorAll('.tab').forEach(t => t.onclick = () => switchTab(t.dataset.p));
$('backShelf').onclick = () => { show('shelf'); $('footStatus').textContent = ''; };
$('entQ').oninput = renderEntities; $('entType').onchange = renderEntities;
$('asQ').oninput = () => { S.filter.page = 0; renderAssertions(); };
$('asPred').onchange = $('asModal').onchange = $('asChapter').onchange = () => { S.filter.page = 0; renderAssertions(); };
$('asPrev').onclick = () => { S.filter.page = Math.max(0, S.filter.page - 1); renderAssertions(); };
$('asNext').onclick = () => { S.filter.page = Math.min(Math.ceil(S.filter.rows.length / S.filter.pageSize) - 1, S.filter.page + 1); renderAssertions(); };
$('globalBtn').onclick = runSearch; $('globalQ').onkeydown = e => { if (e.key === 'Enter') runSearch(); };

function fillFilters() {
  addOptions($('entType'), Object.keys(S.types).sort(), '全部类型');
  addOptions($('asPred'), Object.keys(S.preds).sort(), '全部谓词');
  addOptions($('asModal'), Object.keys(S.mods).sort(), '全部模态');
  $('asChapter').innerHTML = '<option value="">全部章节</option>' + S.chapters.map(c => `<option value="${esc(c.no)}">第${esc(c.no)}章</option>`).join('');
}

loadShelf();
