// 회의록(app 문서) 처리: 회차 선택 → 넘침 검사 → 판 저장 → Word · HTML 출력
// node meet_tool.js <in.html> <sid> [--check] [--version "메모"] [--docx out.docx] [--html out.html]
const {chromium} = require('playwright'); const fs = require('fs'), path = require('path');
const [,, inp, sid, ...rest] = process.argv; const opt = {};
for(let i = 0; i < rest.length; i++){ const k = rest[i].replace(/^--/, ''); opt[k] = (rest[i+1] && !rest[i+1].startsWith('--')) ? rest[++i] : true; }
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:1500, height:1000}});
  const errs = []; p.on('pageerror', e => errs.push(e.message)); let memo = '';
  p.on('dialog', d => d.accept(memo));
  await p.goto('file://' + path.resolve(inp)); await p.waitForTimeout(800);
  if(!(await p.evaluate(id => window.__ttm.select(id), sid))){ console.log('회차 없음', sid); process.exit(2); }
  await p.waitForTimeout(500);
  const over = await p.evaluate(() => window.__ttm.overflow());
  console.log('pages', over.length, 'overflow', JSON.stringify(over));
  const wraps = await p.evaluate(() => document.querySelectorAll('.ln.wrapx').length); console.log('wrapx', wraps);
  if(opt.version){ memo = String(opt.version); await p.click('#bVer'); await p.waitForTimeout(800); console.log('version', await p.textContent('#vLab')); }
  if(opt.docx){ const b64 = await p.evaluate(() => window.__ttm.docxB64()); fs.writeFileSync(opt.docx, Buffer.from(b64, 'base64')); console.log('docx', opt.docx, await p.evaluate(() => window.__ttm.docxName())); }
  if(opt.html){ fs.writeFileSync(opt.html, await p.evaluate(() => window.__ttm.html())); console.log('html', opt.html); }
  if(errs.length) console.log('ERR', errs);
  await b.close();
})();
