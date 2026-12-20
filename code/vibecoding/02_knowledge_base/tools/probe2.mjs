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
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1600, height: 1200, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url: process.argv[2] });
await sleep(9000);

const r = await cdp(ws, 'Runtime.evaluate', {
  expression: `(() => {
  const out = [];
  document.querySelectorAll('div, main, section').forEach(el => {
    const tx = el.innerText || '';
    if (tx.length > 5000 && tx.length < 600000) {
      const isDoc = tx.includes('字面量') || tx.includes('运算符');
      const hasSidebar = tx.includes('飞书云文档') || tx.includes('登录/注册');
      if (isDoc) out.push({cls: (el.className||'').toString().slice(0,70), id: el.id, len: tx.length, hasSidebar});
    }
  });
  out.sort((a,b)=>a.len-b.len);
  return JSON.stringify(out.slice(0,12), null, 1);
})()`, returnByValue: true });
console.log(r.result.value);
process.exit(0);
