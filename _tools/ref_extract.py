"""참고 자료(보고보강 허브 HTML)에서 보고서별 텍스트 추출 — 회의록 지시 처리 때 근거 자료로 씀
  python3 ref_extract.py <허브.html> <출력폴더>
  → <출력폴더>/index.tsv (문서번호, 제목, 날짜, 구분, 파일) + 보고서별 .txt
  원본 메모 · 지시(raw, ask, memo, mail, email)는 사용자의 작업 지시라서 넣지 않음
"""
import sys, os, json, re, html
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
tag = '<script type="application/json" id="state-conf">'
i = s.index(tag) + len(tag); j = s.index('</script>', i)
S = json.loads(s[i:j])
def txt(h):
    if not isinstance(h, str): return ''
    h = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', '', h)
    h = re.sub(r'(?i)</(td|th)>', ' | ', h)
    h = re.sub(r'(?i)<br\s*/?>|</(p|div|li|tr|h[1-6]|section)>', '\n', h)
    h = re.sub(r'<[^>]+>', '', h)
    h = html.unescape(h)
    h = re.sub(r'[ \t ]+', ' ', h)
    return re.sub(r'\n\s*\n+', '\n', h).strip()
os.makedirs(out, exist_ok=True)
rows = []
for r in S.get('reports', []):
    did = r.get('docid') or r.get('id')
    parts = ['# [%s] %s' % (did, r.get('title', '')), '날짜: %s · 구분: %s %s · 보고 대상: %s' % (r.get('date', ''), r.get('area', ''), r.get('sub', ''), r.get('to', ''))]
    if r.get('purpose'): parts += ['## 개요', txt(r['purpose'])]
    for b in r.get('body') or []:
        if isinstance(b, dict): parts += ['## ' + txt(b.get('h', '')), txt(b.get('html', ''))]
    for a in r.get('annex') or []:
        if isinstance(a, dict): parts += ['## [별첨] ' + txt(a.get('h', a.get('title', ''))), txt(a.get('html', ''))]
    fn = re.sub(r'[^A-Za-z0-9가-힣_-]', '_', did) + '.txt'
    open(os.path.join(out, fn), 'w', encoding='utf-8').write('\n'.join(p for p in parts if p) + '\n')
    rows.append('\t'.join([did, r.get('title', ''), r.get('date', ''), (r.get('cat') or '') + ' ' + (r.get('sub') or ''), fn]))
open(os.path.join(out, 'index.tsv'), 'w', encoding='utf-8').write('\n'.join(rows) + '\n')
print('extracted', len(rows))
