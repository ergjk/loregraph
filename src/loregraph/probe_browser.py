#!/usr/bin/env python3
"""Generate a self-contained browseable UI for P-01 extracted book data.

Input: aggregated JSON from fullbook_probe.py --save-json
Output: one offline HTML file (entities / assertions / graph / chapters), no CDN.
Technical-accumulation view only: not a product, no backend, data embedded.
"""
import argparse
import html
import json
import os
import sys


def _load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _escape_json_for_script(obj):
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


def build(book):
    chapters = book.get("chapters") or []
    entities = {}
    assertions = []
    chapter_meta = []
    predicates, modalities, types = {}, {}, {}
    for ch in chapters:
        no, title = ch.get("no"), str(ch.get("title") or "")
        err = ch.get("error")
        ch_asserts = ch.get("assertions") if isinstance(ch.get("assertions"), list) else []
        ch_entities = ch.get("entities") if isinstance(ch.get("entities"), list) else []
        for ent in ch_entities:
            name = str((ent or {}).get("name") or "").strip()
            if not name:
                continue
            etype = str((ent or {}).get("type") or "unknown")
            rec = entities.setdefault(name, {"name": name, "types": set(), "chapters": set(), "assertions": []})
            rec["types"].add(etype)
            rec["chapters"].add(no)
            types[etype] = types.get(etype, 0) + 1
        for a in ch_asserts:
            a = a or {}
            subj = str(a.get("subject") or "").strip()
            pred = str(a.get("predicate") or "").strip()
            obj = str(a.get("object") or "").strip()
            modal = str(a.get("modality") or "").strip()
            if not subj or not obj:
                continue
            rec = {"subject": subj, "predicate": pred, "object": obj, "modality": modal,
                   "chapter": no, "chapter_title": title}
            assertions.append(rec)
            predicates[pred] = predicates.get(pred, 0) + 1
            modalities[modal] = modalities.get(modal, 0) + 1
            for name in (subj, obj):
                if name not in entities:
                    entities[name] = {"name": name, "types": {"unknown"}, "chapters": {no}, "assertions": []}
                entities[name]["assertions"].append(rec)
        chapter_meta.append({"no": no, "title": title, "error": err,
                             "entities": len(ch_entities), "assertions": len(ch_asserts),
                             "events": len(ch.get("events") or [])})
    nodes = []
    for name, rec in entities.items():
        nodes.append({"id": name, "type": sorted(rec["types"])[0],
                      "degree": len(rec["assertions"]), "chapters": len(rec["chapters"])})
    edges = [{"source": a["subject"], "target": a["object"], "label": a["predicate"]}
             for a in assertions]
    data = {
        "meta": {"node": book.get("node", "P-01"), "not_a_demo": True,
                 "chapters_total": book.get("chapters_total", len(chapters)),
                 "chapters_saved": len(chapters)},
        "chapters": chapter_meta,
        "entities": [{"name": n, "type": sorted(r["types"])[0],
                      "types": sorted(r["types"]), "degree": len(r["assertions"]),
                      "chapters": sorted([c for c in r["chapters"] if c is not None])}
                     for n, r in entities.items()],
        "assertions": assertions,
        "graph": {"nodes": nodes, "edges": edges},
        "stats": {"entities": len(entities), "assertions": len(assertions),
                  "predicates": predicates, "modalities": modalities, "types": types,
                  "chapters_with_error": sum(1 for c in chapter_meta if c["error"])},
    }
    return data


def render(data):
    payload = _escape_json_for_script(data)
    page = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>P-01 全书浏览（实体 / 断言 / 图谱）</title>
<style>
:root{--bg:#f6f8fb;--card:#fff;--ink:#0f172a;--muted:#64748b;--line:#e2e8f0;--accent:#2563eb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1280px;margin:0 auto;padding:22px 18px 40px}
header{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:flex-start;margin-bottom:14px}
h1{font-size:20px;margin:0 0 4px}.muted{color:var(--muted)}
.badges{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.badge{font-size:11px;padding:2px 8px;border-radius:999px;border:1px solid var(--line);background:#fff;color:var(--muted)}
.badge.warn{color:#b45309;border-color:#fcd34d;background:#fffbeb}
.tabs{display:flex;gap:6px;flex-wrap:wrap;margin:12px 0 16px}
.tab{padding:7px 14px;border-radius:8px;border:1px solid var(--line);background:#fff;cursor:pointer;font-size:13px;color:var(--ink)}
.tab.active{background:var(--accent);border-color:var(--accent);color:#fff}
.panel{display:none}.panel.active{display:block}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin-bottom:14px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.kpi b{font-size:20px}.kpi div:first-child{font-size:12px;color:var(--muted)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;margin-bottom:14px}
.row{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:10px;align-items:center}
input,select{padding:7px 10px;border:1px solid var(--line);border-radius:7px;font-size:13px;background:#fff;color:var(--ink)}
input{min-width:220px;flex:1}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:7px 9px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);background:#f8fafc;position:sticky;top:0}
.list{max-height:520px;overflow:auto}
.two{display:grid;grid-template-columns:1.1fr .9fr;gap:14px}
.item{padding:8px 10px;border-bottom:1px solid var(--line);cursor:pointer}
.item:hover{background:#f8fafc}.item.active{background:#eff6ff}
.tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:6px;background:#f1f5f9;color:#334155;margin-right:4px}
canvas{width:100%;height:520px;background:#0f172a;border-radius:10px;cursor:grab;display:block}
.tip{position:fixed;pointer-events:none;background:#111827;color:#fff;font-size:12px;padding:4px 8px;border-radius:6px;display:none;z-index:9}
.footer{margin-top:18px;color:var(--muted);font-size:12px}
a{color:var(--accent);text-decoration:none;margin-right:12px}
pre{background:#0f172a;color:#e2e8f0;padding:10px;border-radius:8px;overflow:auto;font-size:12px}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.two{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <h1>P-01 · 全书浏览（实体 / 断言 / 图谱）</h1>
    <div class="muted" id="meta">技术积累视图 · 非产品 · 数据来自 fullbook_probe.py --save-json</div>
    <div class="badges"><span class="badge warn">NOT A DEMO / NOT A RELEASE</span><span class="badge">数据嵌入式 · 无外部请求</span><span class="badge">只读</span></div>
  </div>
</header>

<div class="tabs">
  <div class="tab active" data-p="overview">概览</div>
  <div class="tab" data-p="entities">实体</div>
  <div class="tab" data-p="assertions">断言</div>
  <div class="tab" data-p="graph">图谱</div>
  <div class="tab" data-p="chapters">章节</div>
</div>

<div class="panel active" id="p-overview">
  <div class="grid" id="kpis"></div>
  <div class="two">
    <div class="card"><div class="row"><b>谓词分布</b></div><div id="preds"></div></div>
    <div class="card"><div class="row"><b>说明</b></div>
      <div class="muted">实体与断言来自逐章模型抽取；图谱边为断言的主客体关系。数字是产出量，不是准确率；无人工金标准评测。</div>
      <div class="muted" style="margin-top:8px">明细来源：<code>book.json</code>（每章实体/事件/断言）。原文未入库。</div>
    </div>
  </div>
</div>

<div class="panel" id="p-entities">
  <div class="row"><input id="ent-search" placeholder="搜索实体名…"><select id="ent-type"><option value="">全部类型</option></select><span class="muted" id="ent-count"></span></div>
  <div class="two">
    <div class="card list" id="ent-list"></div>
    <div class="card"><div id="ent-detail" class="muted">选择左侧实体查看详情</div></div>
  </div>
</div>

<div class="panel" id="p-assertions">
  <div class="row"><input id="as-search" placeholder="搜索主体/客体/谓词…"><select id="as-pred"><option value="">全部谓词</option></select><select id="as-modal"><option value="">全部模态</option></select><span class="muted" id="as-count"></span></div>
  <div class="card list"><table><thead><tr><th>章</th><th>主体</th><th>谓词</th><th>客体</th><th>模态</th></tr></thead><tbody id="as-body"></tbody></table></div>
</div>

<div class="panel" id="p-graph">
  <div class="row"><span class="muted">拖拽节点；滚轮缩放；悬停看名称。只画有断言关系的实体。</span><span class="muted" id="graph-count"></span></div>
  <canvas id="graph"></canvas>
  <div class="tip" id="tip"></div>
</div>

<div class="panel" id="p-chapters">
  <div class="card"><table><thead><tr><th>章</th><th>标题</th><th>实体</th><th>断言</th><th>事件</th><th>状态</th></tr></thead><tbody id="ch-body"></tbody></table></div>
</div>

<div class="footer">
  AI 生成声明：本页由 AI 代理生成的技术积累视图，非产品/测试版/发布物；数据为模型抽取，未经人工校对。
  <span id="links"></span>
</div>
</div>
<script id="book-data" type="application/json">__PAYLOAD__</script>
<script>
(function(){
  const DATA = JSON.parse(document.getElementById('book-data').textContent);
  const S = DATA.stats, M = DATA.meta;
  const $ = (id) => document.getElementById(id);
  document.getElementById('meta').textContent =
    `技术积累视图 · 非产品 · 章节 ${M.chapters_saved}/${M.chapters_total} · 实体 ${S.entities} · 断言 ${S.assertions}`;

  // tabs
  document.querySelectorAll('.tab').forEach(t => t.onclick = () => {
    document.querySelectorAll('.tab').forEach(x=>x.classList.remove('active'));
    document.querySelectorAll('.panel').forEach(x=>x.classList.remove('active'));
    t.classList.add('active'); $('p-' + t.dataset.p).classList.add('active');
    if (t.dataset.p === 'graph') drawGraph();
  });

  // overview
  const kpis = [
    ['章节（有数据/总）', M.chapters_saved + ' / ' + M.chapters_total],
    ['实体', S.entities], ['断言', S.assertions],
    ['失败章节', S.chapters_with_error],
    ['谓词种类', Object.keys(S.predicates).length],
    ['模态种类', Object.keys(S.modalities).length],
    ['实体类型', Object.keys(S.types).length],
    ['图谱边', DATA.graph.edges.length],
  ];
  $('kpis').innerHTML = kpis.map(k => `<div class="kpi"><div>${k[0]}</div><b>${k[1]}</b></div>`).join('');
  const maxP = Math.max(1, ...Object.values(S.predicates));
  $('preds').innerHTML = Object.entries(S.predicates).sort((a,b)=>b[1]-a[1]).map(([k,v]) =>
    `<div style="display:flex;align-items:center;gap:8px;margin:6px 0"><span style="width:130px;font-size:12px">${esc(k)}</span>`+
    `<div style="flex:1;background:#e2e8f0;border-radius:6px;height:14px"><div style="width:${Math.round(v/maxP*100)}%;background:#2563eb;height:14px;border-radius:6px"></div></div>`+
    `<span style="font-size:12px;color:#64748b">${v}</span></div>`).join('');

  function esc(s){return String(s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

  // entities
  const typeSel = $('ent-type');
  const types = [...new Set(DATA.entities.map(e=>e.type))].sort();
  types.forEach(t => { const o=document.createElement('option'); o.value=t; o.textContent=t; typeSel.appendChild(o); });
  let curEnt = null;
  function renderEntities(){
    const q = $('ent-search').value.trim().toLowerCase();
    const t = typeSel.value;
    const rows = DATA.entities.filter(e => (!t || e.type===t) && (!q || e.name.toLowerCase().includes(q)))
      .sort((a,b)=>b.degree-a.degree).slice(0,500);
    $('ent-count').textContent = rows.length + ' 个（最多显示 500）';
    $('ent-list').innerHTML = rows.map(e =>
      `<div class="item ${curEnt===e.name?'active':''}" data-name="${esc(e.name)}"><span class="tag">${esc(e.type)}</span><b>${esc(e.name)}</b> <span class="muted">· ${e.degree} 条断言</span></div>`
    ).join('') || '<div class="muted" style="padding:10px">无匹配实体</div>';
    $('ent-list').querySelectorAll('.item').forEach(el => el.onclick = () => { curEnt = el.dataset.name; renderEntities(); renderEntityDetail(curEnt); });
  }
  function renderEntityDetail(name){
    const e = DATA.entities.find(x=>x.name===name); if(!e) return;
    const asserts = DATA.assertions.filter(a=>a.subject===name || a.object===name).slice(0,300);
    $('ent-detail').innerHTML = `<h3 style="margin:0 0 6px">${esc(name)}</h3>`+
      `<div class="muted">类型：${e.types.map(esc).join(', ')} · 覆盖章节：${e.chapters.length} · 断言：${e.degree}</div>`+
      `<div class="list" style="max-height:420px;margin-top:10px">${asserts.map(a =>
        `<div class="item" style="cursor:default"><span class="tag">第${a.chapter}章</span> ${esc(a.subject)} <b>${esc(a.predicate)}</b> ${esc(a.object)} <span class="muted">· ${esc(a.modality)}</span></div>`).join('') || '<div class="muted">无</div>'}</div>`;
  }
  $('ent-search').oninput = renderEntities; typeSel.onchange = renderEntities;
  renderEntities();

  // assertions
  const predSel = $('as-pred'), modSel = $('as-modal');
  Object.keys(S.predicates).sort().forEach(p => { const o=document.createElement('option'); o.value=p;o.textContent=p;predSel.appendChild(o); });
  Object.keys(S.modalities).sort().forEach(p => { const o=document.createElement('option'); o.value=p;o.textContent=p;modSel.appendChild(o); });
  function renderAssertions(){
    const q = $('as-search').value.trim().toLowerCase();
    const p = predSel.value, m = modSel.value;
    const rows = DATA.assertions.filter(a =>
      (!p || a.predicate===p) && (!m || a.modality===m) &&
      (!q || (a.subject+' '+a.predicate+' '+a.object).toLowerCase().includes(q)));
    $('as-count').textContent = rows.length + ' 条';
    $('as-body').innerHTML = rows.slice(0,800).map(a =>
      `<tr><td>${a.chapter}</td><td>${esc(a.subject)}</td><td>${esc(a.predicate)}</td><td>${esc(a.object)}</td><td>${esc(a.modality)}</td></tr>`).join('')
      || '<tr><td colspan="5" class="muted">无匹配</td></tr>';
  }
  $('as-search').oninput = renderAssertions; predSel.onchange=renderAssertions; modSel.onchange=renderAssertions;
  renderAssertions();

  // chapters
  $('ch-body').innerHTML = DATA.chapters.slice().sort((a,b)=>a.no-b.no).map(c =>
    `<tr><td>${c.no}</td><td>${esc(c.title)}</td><td>${c.entities}</td><td>${c.assertions}</td><td>${c.events}</td>`+
    `<td>${c.error ? '<span style="color:#b45309">'+esc(c.error)+'</span>' : 'OK'}</td></tr>`).join('');

  // links
  $('links').innerHTML = ['../TECH_REPORT.md','../summary.json'].map(x=>`<a href="${x}">${x.replace('../','')}</a>`).join('');

  // graph
  const canvas = $('graph'), ctx = canvas.getContext('2d'), tip = $('tip');
  let nodes = [], edges = [], W=800, H=520, view={x:0,y:0,k:1}, drag=null, hover=null;
  function resize(){ const r=canvas.getBoundingClientRect(); W=canvas.width=r.width*devicePixelRatio; H=canvas.height=r.height*devicePixelRatio; ctx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0); W=canvas.width/devicePixelRatio; H=canvas.height/devicePixelRatio; }
  function initGraph(){
    const by = new Map();
    DATA.graph.nodes.forEach(n => by.set(n.id, {id:n.id, type:n.type, degree:n.degree, x:(Math.random()-.5)*W*.8, y:(Math.random()-.5)*H*.8, vx:0, vy:0}));
    nodes = [...by.values()].filter(n => (n.degree||0) > 0).slice(0, 400);
    const ids = new Set(nodes.map(n=>n.id));
    edges = DATA.graph.edges.filter(e => ids.has(e.source) && ids.has(e.target)).slice(0, 1200);
    $('graph-count').textContent = `节点 ${nodes.length} / 边 ${edges.length}（最多 400/1200）`;
  }
  function step(){
    for (let i=0;i<120;i++){
      for (const n of nodes){ n.vx*=.85; n.vy*=.85; }
      for (let a=0;a<nodes.length;a++) for (let b=a+1;b<nodes.length;b++){
        const A=nodes[a],B=nodes[b]; let dx=B.x-A.x, dy=B.y-A.y; let d=Math.hypot(dx,dy)||1;
        if(d>260) continue; const f=1200/(d*d); A.vx-=dx/d*f; A.vy-=dy/d*f; B.vx+=dx/d*f; B.vy+=dy/d*f;
      }
      for (const e of edges){ const A=nodes.find(n=>n.id===e.source), B=nodes.find(n=>n.id===e.target); if(!A||!B) continue;
        let dx=B.x-A.x, dy=B.y-A.y; let d=Math.hypot(dx,dy)||1; const f=(d-80)*.006; A.vx+=dx/d*f; A.vy+=dy/d*f; B.vx-=dx/d*f; B.vy-=dy/d*f; }
      for (const n of nodes){ n.x+=n.vx; n.y+=n.vy; n.x=Math.max(-W*.45,Math.min(W*.45,n.x)); n.y=Math.max(-H*.45,Math.min(H*.45,n.y)); }
    }
  }
  function drawGraph(){
    resize(); if(!nodes.length) initGraph(); step();
    const colors={person:'#60a5fa',place:'#34d399',org:'#fbbf24',item:'#f472b6',unknown:'#94a3b8'};
    ctx.clearRect(0,0,W,H); ctx.save(); ctx.translate(W/2+view.x, H/2+view.y); ctx.scale(view.k,view.k);
    for (const e of edges){ const A=nodes.find(n=>n.id===e.source), B=nodes.find(n=>n.id===e.target); if(!A||!B) continue;
      ctx.strokeStyle='rgba(148,163,184,.35)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(A.x,A.y); ctx.lineTo(B.x,B.y); ctx.stroke(); }
    for (const n of nodes){ const r=Math.min(16,4+Math.sqrt(n.degree||1)*2); ctx.beginPath(); ctx.arc(n.x,n.y,r,0,Math.PI*2); ctx.fillStyle=colors[n.type]||colors.unknown; ctx.fill(); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1; ctx.stroke();
      if(n===hover){ ctx.fillStyle='#fff'; ctx.font='12px sans-serif'; ctx.fillText(n.id,n.x+r+4,n.y+4); } }
    ctx.restore();
  }
  canvas.addEventListener('mousemove', ev=>{ const r=canvas.getBoundingClientRect(); const x=ev.clientX-r.left, y=ev.clientY-r.top;
    const wx=(x-W/2-view.x)/view.k, wy=(y-H/2-view.y)/view.k; hover=nodes.find(n=>Math.hypot(n.x-wx,n.y-wy)<16)||null;
    if(hover){ tip.style.display='block'; tip.style.left=(ev.clientX+10)+'px'; tip.style.top=(ev.clientY+10)+'px'; tip.textContent=hover.id+' ('+hover.type+')'; } else tip.style.display='none'; drawGraph(); });
  canvas.addEventListener('wheel', ev=>{ ev.preventDefault(); view.k=Math.max(.3,Math.min(2.5,view.k*(ev.deltaY<0?1.1:.9))); drawGraph(); }, {passive:false});
  canvas.addEventListener('mousedown', ev=>{ const r=canvas.getBoundingClientRect(); drag={x:ev.clientX,y:ev.clientY,ox:view.x,oy:view.y}; });
  window.addEventListener('mouseup', ()=>drag=null);
  window.addEventListener('mousemove', ev=>{ if(!drag) return; view.x=drag.ox+ev.clientX-drag.x; view.y=drag.oy+ev.clientY-drag.y; drawGraph(); });
  window.addEventListener('resize', ()=>{ if($('p-graph').classList.contains('active')) drawGraph(); });
})();
</script>
</body>
</html>"""
    return page.replace("__PAYLOAD__", payload)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True, help="aggregated JSON from fullbook_probe.py --save-json")
    ap.add_argument("--out", default="artifacts/evidence/PROBE/browse/index.html")
    args = ap.parse_args(argv)
    book = _load(args.book)
    data = build(book)
    page = render(data)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(page)
    print("BROWSE_OK path=%s bytes=%d entities=%d assertions=%d chapters=%d"
          % (args.out, len(page.encode("utf-8")), data["stats"]["entities"],
             data["stats"]["assertions"], len(data["chapters"])))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("BROWSE_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(2)
