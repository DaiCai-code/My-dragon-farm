import fs from 'fs';
const PORT = 9222;
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
async function cdp(ws, method, params = {}) {
  const id = ++cdp.id;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout ' + method)), 60000);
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
const ws = await connect(list.find(x => x.id === targetId).webSocketDebuggerUrl);
await cdp(ws, 'Page.enable'); await cdp(ws, 'Runtime.enable');
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url: process.argv[2] });
await sleep(9000);
const r = await cdp(ws, 'Runtime.evaluate', { expression: `(() => {
  const out = {};
  const attrs = new Set();
  document.querySelectorAll('*').forEach(el => { for (const a of el.attributes) if (/block|page|doc/i.test(a.name)) attrs.add(a.name + ' :: ' + (el.className||'').toString().slice(0,40)); });
  out.attrs = Array.from(attrs).slice(0,40);
  const b = document.querySelectorAll('[data-block-id]');
  out.blockCount = b.length;
  out.sample = Array.from(b).slice(0,5).map(e => ({id: e.getAttribute('data-block-id'), cls: (e.className||'').toString().slice(0,50), len:(e.innerText||'').length}));
  return JSON.stringify(out, null, 1);
})()`, returnByValue: true });
console.log(r.result.value);
process.exit(0);
