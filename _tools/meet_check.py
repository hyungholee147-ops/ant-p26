"""회의록 회차의 줄 길이 · 각주 폭 · 표 너비 검사 (바탕체 · 돋움체 고정폭 기준)
  python3 meet_check.py <data.json> <sid>      → 문제 없으면 OK, 있으면 줄마다 출력
"""
import sys, json, re, html
def cols(s):
    n = 0
    for ch in s:
        c = ord(ch); n += 2 if (c >= 0x1100 and not (0xFF61 <= c <= 0xFFDC)) or c == 0xB7 else 1
    return n
def plain(t): return html.unescape(re.sub('<[^>]+>', '', t))
PRE = {'sq': '□', 'dash': '-', 'dot': '·', 'bul': '•', 'ref': '※'}
S = json.load(open(sys.argv[1], encoding='utf-8')); sid = sys.argv[2]
C = S['cfg']; ss = next(x for x in S['sessions'] if x['id'] == sid)
body, tbl, note = C['body'], C['tbl'], C['note']
cw = ((210 - 2 * C['mLR']) if C.get('layout') == 'plain' else (210 - 2 * C['mLR'] - C['colSch'] - 4.4)) / 25.4 * 72      # pt
bad = []
for pi, p in enumerate(ss['pages']):
    for b in p['blocks']:
        if b['t'] == 'tbl':
            need = [0] * len(b['cols'])
            for r in b['rows']:
                for ci, c in enumerate(r):
                    if c and (c.get('cs') or 1) == 1:
                        for L in plain(c['text']).split('\n'): need[ci] = max(need[ci], cols(L) * tbl / 2 + 10)
            if sum(need) > cw: bad.append((pi + 1, b['id'], '표 너비 초과 %.0fpt > %.0fpt (칸별 %s)' % (sum(need), cw, [round(x) for x in need])))
            continue
        pre = PRE[b['t']] + ' ' if b['t'] in PRE else ''
        ind = b['ind'] if b.get('ind') is not None else {'dash': 0, 'dot': 1, 'bul': 1, 'ref': 2}.get(b['t'], 0)
        fs = C.get('refSize', 11) if b['t'] == 'ref' else (C.get('capSize', body) if b['t'] == 'cap' else body)
        hc = 1 if b['t'] == 'hdr' else (0 if b['t'] == 'cap' else ind + cols(pre))
        iL = C.get('indL0', 0) if b['t'] in ('hdr', 'sq', 'cap') else C['indL']
        avail = cw - iL * (C.get('gCp') or body) - hc * fs / 2 - 1
        for k, L in enumerate(plain(b['text']).split('\n')):
            if cols(L) * fs / 2 > avail: bad.append((pi + 1, b['id'], '줄 넘침 %d칸 > %d칸: %s' % (cols(L), int(avail / (fs / 2)), L)))
for n in ss['notes']:
    for L in plain(n['text']).split('\n'):
        if (n.get('dx') or 0) + cols(L) * note / 2 * 25.4 / 72 + 2 > 147.5: bad.append(('-', n['id'], '각주 폭 초과: %s' % L))
print('OK' if not bad else '\n'.join(map(str, bad)))
