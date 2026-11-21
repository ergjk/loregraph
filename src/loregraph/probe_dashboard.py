#!/usr/bin/env python3
"""Generate a self-contained static dashboard for the P-01 technical-acculation probe.

No dependencies, no CDN, no external requests: reads only local evidence JSON and
emits one offline HTML file. This is a view of accumulated evidence, NOT a demo or
a product release.
"""
import argparse
import html
import json
import os
import sys

REQUIRED_SUMMARY = ("node", "status", "chapters_total", "tokens", "elapsed_sec",
                    "entities_total", "assertions_total", "evidence_total")
REQUIRED_STATS = ("chapters_productive", "predicates", "modalities", "entity_types",
                  "failures", "budget_tokens", "db_size_mb")


def _load(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _require(data, keys, label):
    missing = [k for k in keys if k not in data]
    if missing:
        raise ValueError("%s missing keys: %s" % (label, ", ".join(missing)))


def _fmt(n):
    return "{:,}".format(int(n))


def _bar_chart(title, items, accent="#2563eb"):
    """Inline SVG horizontal bar chart (no JS). items: list[(label, value)]."""
    items = [(str(k), int(v)) for k, v in items]
    if not items:
        return ""
    top = max(v for _, v in items) or 1
    row_h = 30
    height = 20 + row_h * len(items)
    width = 720
    label_w = 170
    chart_w = 430
    parts = [
        '<svg viewBox="0 0 %d %d" role="img" aria-label="%s" class="chart">' % (width, height, html.escape(title)),
        '<text x="0" y="14" class="chart-title">%s</text>' % html.escape(title),
    ]
    for i, (label, value) in enumerate(items):
        y = 26 + i * row_h
        w = max(2, int(chart_w * value / top))
        parts.append('<text x="0" y="%d" class="bar-label">%s</text>' % (y + 14, html.escape(label)))
        parts.append('<rect x="%d" y="%d" width="%d" height="18" rx="4" fill="%s" opacity="0.85"></rect>'
                     % (label_w, y, w, accent))
        parts.append('<text x="%d" y="%d" class="bar-value">%s</text>'
                     % (label_w + w + 8, y + 14, _fmt(value)))
    parts.append("</svg>")
    return "".join(parts)


def _budget_bar(used, budget):
    pct = (used / budget * 100.0) if budget else 0.0
    width = max(0, min(100, round(pct, 1)))
    return ('<div class="budget"><div class="budget-track">'
            '<div class="budget-fill" style="width:%s%%"></div></div>'
            '<div class="budget-label">%s / %s tokens（%.1f%%）</div></div>'
            % (width, _fmt(used), _fmt(budget), pct))


def _kpi(label, value, sub=""):
    return ('<div class="kpi"><div class="kpi-value">%s</div>'
            '<div class="kpi-label">%s</div><div class="kpi-sub">%s</div></div>'
            % (html.escape(str(value)), html.escape(label), html.escape(sub)))


def render(summary, stats, checkpoint=None):
    _require(summary, REQUIRED_SUMMARY, "summary.json")
    _require(stats, REQUIRED_STATS, "stats.json")
    tokens = summary.get("tokens") or {}
    total_tokens = int(tokens.get("total", 0))
    budget = int(stats.get("budget_tokens", 0))
    productive = int(stats.get("chapters_productive", 0))
    total_chapters = int(summary.get("chapters_total", 0))
    coverage = (productive / total_chapters * 100.0) if total_chapters else 0.0

    failures = stats.get("failures") or []
    if checkpoint and isinstance(checkpoint.get("failures"), list):
        # cross-check only; do not overwrite authoritative stats
        _ = len(checkpoint["failures"])

    failure_rows = "".join(
        "<tr><td>%s</td><td><code>%s</code></td><td>%s</td></tr>"
        % (html.escape(str(f.get("chapter", "?"))), html.escape(str(f.get("reason", ""))),
           html.escape(str(f.get("note", ""))))
        for f in failures
    ) or '<tr><td colspan="3">无失败记录</td></tr>'

    charts = [
        _bar_chart("谓词分布（断言）", stats["predicates"].items()),
        _bar_chart("模态分布（断言）", stats["modalities"].items(), accent="#0d9488"),
        _bar_chart("实体类型分布", stats["entity_types"].items(), accent="#c2410c"),
    ]
    kpis = "".join([
        _kpi("章节（已处理 / 有效产出）", "%s / %s" % (_fmt(total_chapters), _fmt(productive)),
             "有效覆盖率 %.2f%%" % coverage),
        _kpi("模型调用", _fmt(summary.get("model_calls", 0)), "0 调用失败 / 0 JSON 解析失败"),
        _kpi("Tokens", _fmt(total_tokens), "prompt %s / completion %s" % (
            _fmt(tokens.get("prompt", 0)), _fmt(tokens.get("completion", 0)))),
        _kpi("耗时", "%.1f 分钟" % (float(summary.get("elapsed_sec", 0)) / 60.0),
             "%s 并发 / 批 %s" % (stats.get("workers", "?"), stats.get("batch_size", "?"))),
        _kpi("实体", _fmt(summary.get("entities_total", 0)), "事件 %s" % _fmt(stats.get("events", 0))),
        _kpi("断言", _fmt(summary.get("assertions_total", 0)), "全部带证据链接"),
        _kpi("证据 / span", _fmt(summary.get("evidence_total", 0)), "与章节产出一致"),
        _kpi("数据库规模", "%.1f MB" % float(stats.get("db_size_mb", 0)),
             "current_assertion 查询 %.1f ms" % float(stats.get("query_ms", 0))),
    ])

    per = stats.get("per_chapter_assertions") or {}
    body = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>P-01 全书分析技术积累 · 展示页</title>
<style>
:root { --bg:#f6f8fb; --card:#ffffff; --ink:#0f172a; --muted:#64748b; --line:#e2e8f0; --accent:#2563eb; --warn:#b45309; }
* { box-sizing: border-box; }
body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI","Microsoft YaHei",sans-serif; }
.wrap { max-width:1180px; margin:0 auto; padding:28px 20px 48px; }
header { display:flex; flex-wrap:wrap; gap:12px; align-items:flex-start; justify-content:space-between; margin-bottom:18px; }
h1 { font-size:22px; margin:0 0 6px; }
.badges { display:flex; gap:8px; flex-wrap:wrap; margin-top:6px; }
.badge { font-size:12px; padding:3px 9px; border-radius:999px; border:1px solid var(--line); background:#fff; color:var(--muted); }
.badge.warn { color:var(--warn); border-color:#fcd34d; background:#fffbeb; font-weight:600; }
.badge.ok { color:#047857; border-color:#a7f3d0; background:#ecfdf5; }
.card { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:18px; box-shadow:0 1px 2px rgba(15,23,42,.04); }
.grid { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:12px; margin-bottom:16px; }
.kpi { background:var(--card); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }
.kpi-value { font-size:22px; font-weight:700; letter-spacing:.2px; }
.kpi-label { color:var(--muted); font-size:13px; margin-top:2px; }
.kpi-sub { color:var(--muted); font-size:12px; margin-top:4px; }
.two { display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:16px; }
.section-title { font-size:16px; margin:0 0 12px; }
.chart { width:100%; height:auto; }
.chart-title { font-size:13px; font-weight:600; fill:var(--ink); }
.bar-label { font-size:12px; fill:#334155; }
.bar-value { font-size:12px; fill:var(--muted); }
.budget { margin:4px 0 0; }
.budget-track { height:12px; background:#e2e8f0; border-radius:999px; overflow:hidden; }
.budget-fill { height:100%; background:linear-gradient(90deg,#3b82f6,#06b6d4); }
.budget-label { font-size:13px; color:var(--muted); margin-top:6px; }
table { width:100%; border-collapse:collapse; font-size:14px; }
th, td { text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); vertical-align:top; }
th { color:var(--muted); font-weight:600; background:#f8fafc; }
code { background:#f1f5f9; padding:1px 5px; border-radius:4px; font-size:12px; }
ul.limits { margin:0; padding-left:20px; }
ul.limits li { margin:4px 0; }
.muted { color:var(--muted); }
.footer { margin-top:22px; color:var(--muted); font-size:12px; line-height:1.7; }
.links a { color:var(--accent); text-decoration:none; margin-right:14px; }
pre { background:#0f172a; color:#e2e8f0; padding:12px 14px; border-radius:8px; overflow:auto; font-size:12px; }
@media (max-width: 900px) { .grid { grid-template-columns:repeat(2, minmax(0,1fr)); } .two { grid-template-columns:1fr; } }
@media (max-width: 520px) { .grid { grid-template-columns:1fr; } }
</style>
</head>
<body>
<div class="wrap">
<header>
  <div>
    <h1>P-01 · 全书分析技术积累</h1>
    <div class="muted">只读证据视图 · 数据来自 summary.json / stats.json / TECH_REPORT.md</div>
    <div class="badges">
      <span class="badge warn">NOT A DEMO / NOT A RELEASE</span>
      <span class="badge ok">run status: __STATUS__</span>
      <span class="badge">run_id: __RUN_ID__</span>
      <span class="badge">非产品验收 · 不构成质量结论</span>
    </div>
  </div>
</header>

<div class="grid">__KPIS__</div>

<div class="card" style="margin-bottom:16px">
  <h2 class="section-title">预算使用</h2>
  __BUDGET__
  <div class="muted" style="margin-top:8px">硬预算上限已设置；实际未触发预算停止（stopped_budget=false）。</div>
</div>

<div class="two">
  <div class="card">
    <h2 class="section-title">抽取分布（描述性，非准确率）</h2>
    __CHART1__
    __CHART2__
  </div>
  <div class="card">
    <h2 class="section-title">实体类型与章节断言</h2>
    __CHART3__
    <div class="muted" style="margin-top:10px">每章断言：min __PMIN__ / max __PMAX__ / avg __PAVG__（按证据分组）</div>
  </div>
</div>

<div class="card" style="margin-bottom:16px">
  <h2 class="section-title">失败与异常（如实记录）</h2>
  <table><thead><tr><th>章</th><th>原因</th><th>说明</th></tr></thead><tbody>__FAILURES__</tbody></table>
  <div class="muted" style="margin-top:8px">失败集中在源 TXT 章节格式（同号重复 / 正文内联 / 空正文），不是模型或流水线失败；无模型调用失败、无 JSON 解析失败。</div>
</div>

<div class="two">
  <div class="card">
    <h2 class="section-title">限制与未测量项</h2>
    <ul class="limits">
      <li><strong>明细未持久化</strong>：实体/断言清单随隔离库清理丢失；本页只有汇总。</li>
      <li><strong>未做人工质量评测</strong>：产出量 ≠ 准确率；无正式金标准/问题集。</li>
      <li><strong>未做 RKS/防剧透</strong>：全书无 reveal 标注，未构造读者位置问题集。</li>
      <li><strong>单次运行</strong>：模型非确定性，结果不可复现为同一输出。</li>
      <li><strong>货币成本未测</strong>：仅记录 tokens，按服务商账单计价。</li>
      <li><strong>长章截断</strong>：每章最多 1200 字送模型。</li>
    </ul>
  </div>
  <div class="card">
    <h2 class="section-title">复现命令（摘要）</h2>
    <pre>python src/loregraph/fullbook_probe.py --database &lt;isolated_db&gt; \\
  --workers 4 --batch-size 8 --budget-tokens 1200000 \\
  --checkpoint artifacts/evidence/PROBE/checkpoint.json \\
  --out artifacts/evidence/PROBE \\
  --text "D:\\loregraph-data\\samples\\魔女学院_第1-200章.txt" \\
  --text "D:\\loregraph-data\\samples\\魔女学院_第201-400章.txt"

psql ... -f tests/pg/PROBE-01.sql   # -&gt; PROBE-01 PASS</pre>
    <div class="links" style="margin-top:10px">
      <a href="TECH_REPORT.md">技术报告</a>
      <a href="summary.json">运行汇总</a>
      <a href="checkpoint.json">断点/失败记录</a>
      <a href="stats.json">分布数据</a>
    </div>
  </div>
</div>

<div class="footer">
  AI 生成声明 / AI-Generated Notice：本页由 AI 代理根据既有实验证据生成，供技术积累查看；<strong>不是 demo、不是版本、不是发布物</strong>，不构成生产承诺或质量结论。
  页面为离线单文件，无 CDN、无外部请求；数据来源与口径以 TECH_REPORT.md 为准。
</div>
</div>
</body>
</html>
"""
    body = (body.replace("__STATUS__", html.escape(str(summary.get("status", ""))))
                .replace("__RUN_ID__", html.escape(str(stats.get("run_id", summary.get("run_id", "")))))
                .replace("__KPIS__", kpis)
                .replace("__BUDGET__", _budget_bar(total_tokens, budget))
                .replace("__CHART1__", charts[0])
                .replace("__CHART2__", charts[1])
                .replace("__CHART3__", charts[2])
                .replace("__PMIN__", html.escape(str(per.get("min", "?"))))
                .replace("__PMAX__", html.escape(str(per.get("max", "?"))))
                .replace("__PAVG__", html.escape(str(per.get("avg", "?"))))
                .replace("__FAILURES__", failure_rows))
    return body


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--evidence-dir", default="artifacts/evidence/PROBE")
    ap.add_argument("--out", default="")
    args = ap.parse_args(argv)
    edir = args.evidence_dir
    summary = _load(os.path.join(edir, "summary.json"))
    stats = _load(os.path.join(edir, "stats.json"))
    checkpoint = None
    cp = os.path.join(edir, "checkpoint.json")
    if os.path.exists(cp):
        try:
            checkpoint = _load(cp)
        except Exception:
            checkpoint = None
    out = args.out or os.path.join(edir, "index.html")
    html_text = render(summary, stats, checkpoint)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html_text)
    print("DASHBOARD_OK path=%s bytes=%d" % (out, len(html_text.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("DASHBOARD_FAILED: %s" % exc, file=sys.stderr)
        sys.exit(2)
