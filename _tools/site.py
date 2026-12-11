"""ANT 자료실(편집 시범판) 빌드·운영 도구
  init  <pw>                         새 사이트 상태 생성(salt 고정)
  add   <pw> <docid> <html> <note> [title area sub]   문서 새 버전 추가
  build <pw> <outdir>                전체 암호화 출력
  decode <pw> <code-or-file>         접수 코드 복호화(JSON 출력)
  pull  <pw> <site_dir>              게시된 암호화 파일에서 state.json·docs 복원(새 작업 환경용)
  user  add <pw> <email> <userpw> [--root]   사용자 등록(회사 메일 + 개인 비밀번호), --root 는 관리자(참고 자료 X-HUB 열람)
  user  del <pw> <email>             사용자 삭제
  user  list <pw>                    등록 사용자 목록
상태 파일 state.json: salt, 문서·버전 목록, 암호화 파일 이름(비밀번호는 저장하지 않음)
"""
import sys, os, json, secrets, base64, gzip, shutil, unicodedata, datetime
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, 'state.json')
ITER = 600_000

def rawkey(pw, salt):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(unicodedata.normalize('NFC', pw).encode())

def key(pw, salt):
    return AESGCM(rawkey(pw, salt))

def norm_email(e):
    return unicodedata.normalize('NFC', e.strip().lower())

def user_hash(salt_b64, email):
    import hashlib
    return hashlib.sha256((salt_b64 + ':' + norm_email(email)).encode()).hexdigest()

def rootkey_raw(pw, salt):
    return rawkey(pw + '\nroot', salt)

def wrap_root(pw, salt_b64, email, upw):
    salt = base64.b64decode(salt_b64)
    uk = rawkey(norm_email(email) + '\n' + upw, salt)
    iv = secrets.token_bytes(12)
    return base64.b64encode(iv + AESGCM(uk).encrypt(iv, rootkey_raw(pw, salt), None)).decode()

def wrap_for(pw, salt_b64, email, upw):
    """사이트 내용 열쇠를 사용자 열쇠(메일+비밀번호)로 감싼다"""
    salt = base64.b64decode(salt_b64)
    ck = rawkey(pw, salt)
    uk = rawkey(norm_email(email) + '\n' + upw, salt)
    iv = secrets.token_bytes(12)
    return base64.b64encode(iv + AESGCM(uk).encrypt(iv, ck, None)).decode()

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
    man = {'title': st['title'], 'motto': st['motto'], 'tally': st['tally'], 'members': [u['email'] for u in st.get('users', [])], 'docs': []}
    rk = AESGCM(rootkey_raw(pw, base64.b64decode(st['salt'])))
    rman = {'docs': [], 'roots': [u['email'] for u in st.get('users', []) if u.get('root')]}
    st.setdefault('rmanifest', secrets.token_hex(8) + '.bin')
    for d in st['docs']:
        isroot = bool(d.get('ref') or d.get('root'))   # 참고 자료 = 관리자 전용 (별도 열쇠)
        kk = rk if isroot else k
        vs = []
        for ver in d['versions']:
            html = open(os.path.join(HERE, ver['src']), encoding='utf-8').read()
            open(os.path.join(out, ver['f']), 'wb').write(seal(kk, html.encode()))
            vs.append({k2: ver[k2] for k2 in ('v', 'f', 'date', 'note')})
        (rman if isroot else man)['docs'].append(dict({'id': d['id'], 'title': d['title'], 'area': d['area'], 'sub': d['sub'], 'versions': vs}, **{x: d[x] for x in ('hide', 'app', 'ref') if d.get(x)}))
    open(os.path.join(out, st['manifest']), 'wb').write(seal(k, json.dumps(man, ensure_ascii=False).encode()))
    open(os.path.join(out, st['rmanifest']), 'wb').write(seal(rk, json.dumps(rman, ensure_ascii=False).encode()))
    save(st)
    assert st.get('users'), '등록된 사용자가 없습니다 — user add 먼저'
    cfg = {'salt': st['salt'], 'iter': ITER, 'm': st['manifest'], 'rm': st['rmanifest'], 'idleMin': 30, 'auth': 2,
           'users': [dict({'h': u['h'], 'w': u['w']}, **({'wr': u['wr']} if u.get('root') and u.get('wr') else {})) for u in st['users']]}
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
    st = {'salt': cfg['salt'], 'manifest': cfg['m'], 'title': man['title'], 'motto': man['motto'], 'tally': man.get('tally', ''), 'docs': [], 'users': []}
    hw = {u['h']: u for u in cfg.get('users', [])}
    rman = {'docs': [], 'roots': []}
    if cfg.get('rm'):
        st['rmanifest'] = cfg['rm']
        rk = AESGCM(rootkey_raw(pw, base64.b64decode(cfg['salt'])))
        raw = open(os.path.join(sd, cfg['rm']), 'rb').read()
        rman = json.loads(rk.decrypt(raw[:12], raw[12:], None))
    for em in man.get('members', []):
        h = user_hash(cfg['salt'], em)
        if h in hw:
            u = {'email': em, 'h': h, 'w': hw[h]['w']}
            if em in rman.get('roots', []) and hw[h].get('wr'): u.update(root=True, wr=hw[h]['wr'])
            st['users'].append(u)
    for d in man['docs'] + [dict(x, _root=1) for x in rman['docs']]:
        kk = rk if d.get('_root') else k
        vs = []
        for ver in d['versions']:
            dst = os.path.join(HERE, 'docs', d['id'], 'v%d.html' % ver['v'])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            raw = open(os.path.join(sd, ver['f']), 'rb').read()
            open(dst, 'wb').write(kk.decrypt(raw[:12], raw[12:], None))
            vs.append(dict(ver, src=os.path.relpath(dst, HERE)))
        st['docs'].append(dict({'id': d['id'], 'title': d['title'], 'area': d['area'], 'sub': d['sub'], 'versions': vs}, **{x: d[x] for x in ('hide', 'app', 'ref') if d.get(x)}))
    st['chk'] = base64.b64encode(seal(k, b'ANT')).decode()
    save(st)
    print('pulled', [(d['id'], len(d['versions'])) for d in st['docs']])

elif cmd == 'user':
    sub, pw = sys.argv[2], sys.argv[3]
    st = load()
    k = key(pw, base64.b64decode(st['salt']))
    if st.get('chk'):   # 사이트 비밀번호 확인 (틀리면 여기서 중단)
        c = base64.b64decode(st['chk']); k.decrypt(c[:12], c[12:], None)
    else:
        sys.exit('먼저 pull 로 상태를 복원하세요')
    st.setdefault('users', [])
    if sub == 'add':
        email, upw = sys.argv[4], sys.argv[5]
        isroot = '--root' in sys.argv[6:]
        assert '@' in email, '메일 주소 형식'
        h = user_hash(st['salt'], email)
        st['users'] = [u for u in st['users'] if u['h'] != h]
        u = {'email': norm_email(email), 'h': h, 'w': wrap_for(pw, st['salt'], email, upw)}
        if isroot: u.update(root=True, wr=wrap_root(pw, st['salt'], email, upw))
        st['users'].append(u)
        save(st); print('user added', norm_email(email))
    elif sub == 'del':
        h = user_hash(st['salt'], sys.argv[4]); n = len(st['users'])
        st['users'] = [u for u in st['users'] if u['h'] != h]; save(st); print('user deleted' if len(st['users']) < n else 'not found')
    elif sub == 'list':
        print('\n'.join(u['email'] + (' (root)' if u.get('root') else '') for u in st['users']) or '(없음)')

