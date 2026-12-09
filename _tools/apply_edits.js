// 접수된 직접 수정(edits)을 브라우저와 같은 방식으로 원본 HTML에 적용
// node apply_edits.js <src.html> <payload.json> <out.html>
const {chromium} = require('playwright');
const fs = require('fs');
(async () => {
  const [, , src, payf, out] = process.argv;
  const pay = JSON.parse(fs.readFileSync(payf, 'utf8'));
  const html = fs.readFileSync(src, 'utf8');
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent(html, {waitUntil: 'load'});
  const res = await p.evaluate(edits => {
    const byPath = (root, path) => { let el = root; if (path === '') return el; for (const n of path.split('/')) el = el && el.children[+n]; return el || null; };
    const r = [];
    for (const e of edits) {
      const el = byPath(document.body, e.path);
      if (!el) { r.push({path: e.path, ok: false, why: 'no element'}); continue; }
      if (el.innerHTML !== e.before) { r.push({path: e.path, ok: false, why: 'original changed'}); continue; }
      el.innerHTML = e.after; r.push({path: e.path, ok: true});
    }
    return r;
  }, pay.edits || []);
  const doctype = /^\s*<!doctype[^>]*>/i.exec(html);
  const outHtml = (doctype ? doctype[0] : '<!doctype html>') + '\n' + await p.evaluate(() => document.documentElement.outerHTML);
  fs.writeFileSync(out, outHtml);
  console.log(JSON.stringify(res));
  await b.close();
})();
