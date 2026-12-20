import fs from 'fs';
const PORT = 9222;
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
async function cdp(ws, method, params = {}) {
  const id = ++cdp.id;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout ' + method)), 90000);
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { clearTimeout(t); ws.removeEventListener('message', h); if (m.error) reject(new Error(method + ':' + JSON.stringify(m.error))); else resolve(m.result); } };
    ws.addEventListener('message', h);
  });
}
cdp.id = 0;
function connect(u) { return new Promise((res, rej) => { const ws = new WebSocket(u); ws.addEventListener('open', () => res(ws)); ws.addEventListener('error', () => rej(new Error('ws'))); }); }

const NOISE = new RegExp([
  '^飞书云文档$', '^互联网公开$', '^目\\s*录.*$', '^目录（暂无内容）$', '^与我分享$', '^小龙人团队$',
  '^登录/注册$', '^评论（\\d+）$', '^评论(\\(\\d+\\))?$', '^帮助中心$', '^快捷键$', '^显示设置$', '^上传$', '^新建$',
  '^名\\s*称$', '^所有者$', '^修改时间$', '^列\\s*表$', '^A$', '^首页$', '^讲义$', '^作业$', '^接口文档$', '^技术分享题目$',
  '^最新修改时间为.*$', '^栾森$', '^day\\d\\d.*$', '^AI应用全栈开发基础.*$', '^\\s*$'
].join('|'));

const url = process.argv[2];
const out = process.argv[3];

const ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
const bws = await connect(ver.webSocketDebuggerUrl);
const { targetId } = await cdp(bws, 'Target.createTarget', { url: 'about:blank' });
await sleep(400);
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const t = list.find(x => x.id === targetId);
const ws = await connect(t.webSocketDebuggerUrl);
await cdp(ws, 'Page.enable'); await cdp(ws, 'Runtime.enable');
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url });
await sleep(9000);

const fs1 = await cdp(ws, 'Runtime.evaluate', {
  expression: `(() => {
  const cands = Array.from(document.querySelectorAll('div')).filter(el => {
    const s = getComputedStyle(el);
    return (s.overflowY === 'auto' || s.overflowY === 'scroll') && el.scrollHeight > el.clientHeight + 200 && el.clientHeight > 400;
  }).map(el => ({el, h: el.scrollHeight}));
  cands.sort((a,b) => b.h - a.h);
  window.__sc = cands.length ? cands[0].el : document.scrollingElement;
  return cands.length ? cands[0].el.className.toString().slice(0,50) : 'body';
})()`, returnByValue: true });
console.log('scroller:', fs1.result.value);

const getText = async () => (await cdp(ws, 'Runtime.evaluate', {
  expression: `document.body.innerText || ''`, returnByValue: true
})).result.value || '';

const clean = (txt) => txt.split('\n')
  .map(s => s.replace(/\u200b/g, '').trimEnd())
  .filter(s => !NOISE.test(s.trim()));

let lines = [];
const push = (txt) => {
  const ls = clean(txt);
  if (!ls.length) return;
  if (!lines.length) { lines = ls.slice(); return; }
  if (lines.join('\n') === ls.join('\n')) return;
  let best = 0;
  const kmax = Math.min(lines.length, ls.length);
  for (let k = kmax; k > 2; k--) {
    if (lines.slice(lines.length - k).join('\n') === ls.slice(0, k).join('\n')) { best = k; break; }
  }
  lines = lines.concat(ls.slice(best));
};

await cdp(ws, 'Runtime.evaluate', { expression: `window.__sc.scrollTop = 0;` });
await sleep(1500);
push(await getText());

let stagnant = 0;
for (let i = 0; i < 500; i++) {
  const st = await cdp(ws, 'Runtime.evaluate', {
    expression: `(() => { const sc = window.__sc; const step = Math.max(250, Math.floor(sc.clientHeight*0.6)); sc.scrollTop += step; return {top: sc.scrollTop, sh: sc.scrollHeight, ch: sc.clientHeight}; })()`,
    returnByValue: true
  });
  await sleep(350);
  push(await getText());
  const v = st.result.value;
  if (v.top + v.ch >= v.sh - 10) {
    await sleep(1800);
    const st2 = await cdp(ws, 'Runtime.evaluate', { expression: `({sh: window.__sc.scrollHeight})`, returnByValue: true });
    if (st2.result.value.sh <= v.sh) { if (++stagnant > 2) break; } else stagnant = 0;
  }
}

const title = (await cdp(ws, 'Runtime.evaluate', { expression: 'document.title', returnByValue: true })).result.value;
const href = (await cdp(ws, 'Runtime.evaluate', { expression: 'location.href', returnByValue: true })).result.value;
fs.writeFileSync(out, `URL: ${href}\nTITLE: ${title}\n\n${lines.join('\n')}`, 'utf8');
console.log('OK', title, 'lines=', lines.length, 'bytes=', fs.statSync(out).size);
await cdp(bws, 'Target.closeTarget', { targetId });
process.exit(0);
