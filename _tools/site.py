"""ANT 자료실(편집 시범판) 빌드·운영 도구
  init  <pw>                         새 사이트 상태 생성(salt 고정)
  add   <pw> <docid> <html> <note> [title area sub]   문서 새 버전 추가
  build <pw> <outdir>                전체 암호화 출력
  decode <pw> <code-or-file>         접수 코드 복호화(JSON 출력)
  pull  <pw> <site_dir>              게시된 암호화 파일에서 state.json·docs 복원(새 작업 환경용)
상태 파일 state.json: salt, 문서·버전 목록, 암호화 파일 이름(비밀번호는 저장하지 않음)
"""
import sys, os, json, secrets, base64, gzip, shutil, unicodedata, datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, 'state.json')
ITER = 600_000

def key(pw, salt):
    return AESGCM(PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER)
                  .derive(unicodedata.normalize('NFC', pw).encode()))

def seal(k, b):
    iv = secrets.token_bytes(12)
    return iv + k.encrypt(iv, b, None)

def load():
    return json.load(open(STATE, encoding='utf-8'))

def save(st):
    json.dump(st, open(STATE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

cmd = sys.argv[1]
if cmd == 'init':
    save({'salt': base64.b64encode(secrets.token_bytes(16)).decode(), 'manifest': secrets.token_hex(8) + '.bin',
          'title': 'ANT 자료실', 'motto': '인류의 상상력을 현실로 만든다', 'tally': '', 'docs': []})
    print('init ok')

elif cmd == 'add':
    pw, docid, src, note = sys.argv[2:6]
    st = load()
    d = next((x for x in st['docs'] if x['id'] == docid), None)
    if d is None:
        title, area, sub = sys.argv[6:9]
        d = {'id': docid, 'title': title, 'area': area, 'sub': sub, 'versions': []}
        st['docs'].append(d)
    v = len(d['versions']) + 1
    dst = os.path.join(HERE, 'docs', docid, 'v%d.html' % v)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)
    d['versions'].append({'v': v, 'src': os.path.relpath(dst, HERE), 'f': secrets.token_hex(8) + '.bin',
                          'date': datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%y.%m.%d %H%M'), 'note': note})
    save(st)
    print('added', docid, 'v%d' % v)

elif cmd == 'build':
    pw, out = sys.argv[2:4]
    st = load()
    k = key(pw, base64.b64decode(st['salt']))
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    man = {'title': st['title'], 'motto': st['motto'], 'tally': st['tally'], 'docs': []}
    for d in st['docs']:
        vs = []
        for ver in d['versions']:
            html = open(os.path.join(HERE, ver['src']), encoding='utf-8').read()
            open(os.path.join(out, ver['f']), 'wb').write(seal(k, html.encode()))
            vs.append({k2: ver[k2] for k2 in ('v', 'f', 'date', 'note')})
        man['docs'].append(dict({'id': d['id'], 'title': d['title'], 'area': d['area'], 'sub': d['sub'], 'versions': vs}, **({'hide': d['hide']} if d.get('hide') else {}), **({'app': d['app']} if d.get('app') else {})))
    open(os.path.join(out, st['manifest']), 'wb').write(seal(k, json.dumps(man, ensure_ascii=False).encode()))
    cfg = {'salt': st['salt'], 'iter': ITER, 'm': st['manifest'], 'idleMin': 30}
    tpl = open(os.path.join(HERE, 'index.tpl.html'), encoding='utf-8').read()
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('/*CFG*/{}', json.dumps(cfg)))
    print('built', sorted(os.listdir(out)))

elif cmd == 'decode':
    pw, code = sys.argv[2:4]
    if os.path.exists(code):
        code = open(code, encoding='utf-8').read()
    code = ''.join(code.split())
    head, b = code.split('.', 1)
    assert head in ('ANT1z', 'ANT1p'), head
    st = load()
    raw = base64.b64decode(b)
    pt = key(pw, base64.b64decode(st['salt'])).decrypt(raw[:12], raw[12:], None)
    if head == 'ANT1z':
        pt = gzip.decompress(pt)
    print(json.dumps(json.loads(pt), ensure_ascii=False, indent=1))

elif cmd == 'pull':
    import re
    pw, sd = sys.argv[2:4]
    idx = open(os.path.join(sd, 'index.html'), encoding='utf-8').read()
    cfg = json.loads(re.search(r'const CFG = (\{.*?\});', idx).group(1))
    k = key(pw, base64.b64decode(cfg['salt']))
    def opn(f):
        raw = open(os.path.join(sd, f), 'rb').read()
        return k.decrypt(raw[:12], raw[12:], None)
    man = json.loads(opn(cfg['m']))
    st = {'salt': cfg['salt'], 'manifest': cfg['m'], 'title': man['title'], 'motto': man['motto'], 'tally': man.get('tally', ''), 'docs': []}
    for d in man['docs']:
        vs = []
        for ver in d['versions']:
            dst = os.path.join(HERE, 'docs', d['id'], 'v%d.html' % ver['v'])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, 'wb').write(opn(ver['f']))
            vs.append(dict(ver, src=os.path.relpath(dst, HERE)))
        st['docs'].append(dict({'id': d['id'], 'title': d['title'], 'area': d['area'], 'sub': d['sub'], 'versions': vs}, **({'hide': d['hide']} if d.get('hide') else {}), **({'app': d['app']} if d.get('app') else {})))
    save(st)
    print('pulled', [(d['id'], len(d['versions'])) for d in st['docs']])
