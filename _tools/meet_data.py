"""회의록(app 문서) 데이터 꺼내기·넣기
  python3 meet_data.py extract <회의록.html> <out.json>
  python3 meet_data.py inject  <회의록.html> <in.json> <out.html>   # 앱 코드는 그대로, 데이터만 교체
"""
import sys, json
OPEN = '<script type="application/json" id="tdata">'
def split(h):
    i = h.index(OPEN) + len(OPEN); j = h.index('</script>', i)
    return h[:i], h[i:j], h[j:]
cmd = sys.argv[1]
if cmd == 'extract':
    a, d, b = split(open(sys.argv[2], encoding='utf-8').read())
    json.dump(json.loads(d), open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('extracted')
elif cmd == 'inject':
    a, d, b = split(open(sys.argv[2], encoding='utf-8').read())
    S = json.load(open(sys.argv[3], encoding='utf-8'))
    open(sys.argv[4], 'w', encoding='utf-8').write(a + json.dumps(S, ensure_ascii=False).replace('<', '\\u003c') + b)
    print('injected')
