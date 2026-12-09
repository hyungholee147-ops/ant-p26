"""허브 보강자료 1건 → 독립 HTML 문서 (시범 문서 v1)"""
import json, sys, html
src, docid, out = sys.argv[1], sys.argv[2], sys.argv[3]
r = [x for x in json.load(open(src, encoding='utf-8')) if x['docid'] == docid][0]
secs = [(p['h'], p['html'], False) for p in r['body']] + [(p['title'], p['html'], True) for p in r['annex']]
toc = ''.join('<a href="#s%d">%s</a>' % (i, html.escape(h)) for i, (h, _, _) in enumerate(secs))
body = ''.join('<section id="s%d"><h2%s>%s</h2>%s</section>' % (i, ' class="ax"' if ax else '', html.escape(h), b)
               for i, (h, b, ax) in enumerate(secs))
page = '''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<style>
:root{--ink:#141B2D;--muted:#5B667A;--line:#D5DBE6;--accent:#1F4FA3;--accent-ink:#163C80;--head:#F1F4F9}
*{box-sizing:border-box}
body{margin:0;background:#fff;color:var(--ink);font:15px/1.65 'Pretendard','Apple SD Gothic Neo','Malgun Gothic','맑은 고딕',sans-serif;word-break:keep-all;overflow-wrap:break-word}
.wrap{max-width:960px;margin:0 auto;padding:28px 24px 60px}
header{border-top:5px solid var(--accent);padding-top:18px;margin-bottom:8px}
header .id{font-size:12.5px;font-weight:700;color:var(--accent-ink);letter-spacing:.04em}
header h1{font-size:24px;line-height:1.35;margin:6px 0 4px}
header .meta{font-size:13px;color:var(--muted)}
nav{display:flex;flex-wrap:wrap;gap:6px;margin:14px 0 6px}
nav a{font-size:12.5px;color:var(--accent-ink);text-decoration:none;border:1px solid var(--line);padding:3px 8px;white-space:nowrap}
section h2{font-size:18px;margin:30px 0 10px;padding-bottom:6px;border-bottom:2px solid var(--accent);color:var(--accent-ink)}
section h2.ax{border-bottom-color:var(--muted);color:var(--ink)}
.rd-h2{font-weight:700;font-size:15px;margin:18px 0 8px;padding-left:10px;border-left:4px solid var(--accent)}
.kpi{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px;margin:12px 0}
.kpi>div{border:1px solid var(--line);border-top:3px solid var(--accent);padding:12px 14px;line-height:1.45}
.kpi b{display:block;font-size:19px;color:var(--accent-ink)}
.kpi small{display:block;font-size:12.5px;color:var(--muted);margin-top:4px}
table.t{border-collapse:collapse;width:100%%;font-size:13.5px;line-height:1.55;margin:10px 0}
table.t th,table.t td{border:1px solid var(--line);padding:6px 9px;vertical-align:middle;text-align:left}
table.t th{background:var(--head);font-weight:700;white-space:nowrap}
table.t td:first-child{white-space:nowrap;font-weight:600;background:#FAFBFD}
table.t td ul{padding-left:1em;margin:0}
ul{padding-left:1.1em;margin:4px 0} li{margin:2px 0} p{margin:6px 0}
.rd-fnote{font-size:12.5px;color:var(--muted)}
@media (max-width:760px){.wrap{padding:18px 14px 40px}.kpi{grid-template-columns:repeat(2,minmax(0,1fr))}section{overflow-x:auto}}
</style></head>
<body><div class="wrap">
<header><div class="id">%(id)s</div><h1>%(title)s</h1><div class="meta">ANT팀 보강자료</div></header>
<nav>%(toc)s</nav>
%(body)s
</div></body></html>''' % {'title': html.escape(r['title']), 'id': r['docid'], 'toc': toc, 'body': body}
open(out, 'w', encoding='utf-8').write(page)
print(out, len(page))
