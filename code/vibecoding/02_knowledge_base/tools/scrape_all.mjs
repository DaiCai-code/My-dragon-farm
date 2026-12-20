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

const ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
const bws = await connect(ver.webSocketDebuggerUrl);
const { targetId } = await cdp(bws, 'Target.createTarget', { url: 'about:blank' });
await sleep(400);
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const t = list.find(x => x.id === targetId);
const ws = await connect(t.webSocketDebuggerUrl);
await cdp(ws, 'Page.enable'); await cdp(ws, 'Runtime.enable');
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1600, height: 24000, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url: 'https://wcn4b8bw7lqr.feishu.cn/wiki/H5Yiw2O3aiENAAk3vcHcVSiEnZe' });
await sleep(9000);

const getText = async () => {
  const r = await cdp(ws, 'Runtime.evaluate', {
    expression: `(() => { const m = document.querySelector('.docx-content, .smd-doc, .page-block-container, #docx-content') || document.body; return m.innerText || ''; })()`,
    returnByValue: true
  });
  return r.result.value || '';
};
const getHref = async () => (await cdp(ws, 'Runtime.evaluate', { expression: 'location.href', returnByValue: true })).result.value;

async function extract() {
  let lines = [];
  const push = (txt) => {
    const ls = txt.split('\n').map(s => s.replace(/\u200b/g, '').trimEnd()).filter(s => s.trim() !== '');
    if (!lines.length) { lines = ls.slice(); return; }
    let best = 0;
    for (let k = Math.min(lines.length, ls.length, 300); k > 0; k--) {
      if (lines.slice(lines.length - k).join('\n') === ls.slice(0, k).join('\n')) { best = k; break; }
    }
    lines = lines.concat(ls.slice(best));
  };
  push(await getText());
  for (let i = 0; i < 300; i++) {
    const r = await cdp(ws, 'Runtime.evaluate', { expression: `(() => { const b = window.scrollY; window.scrollBy(0, 1000); return {b, a: window.scrollY}; })()`, returnByValue: true });
    await sleep(280);
    push(await getText());
    if (r.result.value.a === r.result.value.b) break;
  }
  return lines;
}

const days = ['day02','day03','day04','day05','day06','day07','day08','day09','day10','day11','day12','day13'];
const map = {};

for (const d of days) {
  const clickRes = await cdp(ws, 'Runtime.evaluate', {
    expression: `(() => {
      const key = ${JSON.stringify(d)};
      const nodes = Array.from(document.querySelectorAll('.workspace-tree-view-node-content'));
      const el = nodes.find(n => (n.innerText||'').trim().startsWith(key));
      if (!el) return 'notfound';
      el.scrollIntoView({block:'center'});
      el.click();
      return 'clicked';
    })()`, returnByValue: true
  });
  const st = clickRes.result.value;
  if (st !== 'clicked') { console.log(d, 'NOT FOUND'); continue; }
  await sleep(7000);
  const href = await getHref();
  // wait for doc body to load
  for (let i = 0; i < 20; i++) {
    const ok = await cdp(ws, 'Runtime.evaluate', { expression: `!!document.querySelector('.docx-content, .smd-doc, .page-block-container')`, returnByValue: true });
    if (ok.result.value) break;
    await sleep(1000);
  }
  await cdp(ws, 'Runtime.evaluate', { expression: 'window.scrollTo(0,0)' });
  await sleep(800);
  const lines = await extract();
  const title = (await cdp(ws, 'Runtime.evaluate', { expression: 'document.title', returnByValue: true })).result.value;
  fs.writeFileSync(`raw/${d}.txt`, `URL: ${href}\nTITLE: ${title}\n\n${lines.join('\n')}`, 'utf8');
  map[d] = { href, title, lines: lines.length };
  console.log(d, lines.length, href, title);
}
fs.writeFileSync('raw/_map.json', JSON.stringify(map, null, 2), 'utf8');
process.exit(0);
