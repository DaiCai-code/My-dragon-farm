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
const t = list.find(x => x.id === targetId);
const ws = await connect(t.webSocketDebuggerUrl);
await cdp(ws, 'Page.enable'); await cdp(ws, 'Runtime.enable');
await cdp(ws, 'Page.navigate', { url: 'https://wcn4b8bw7lqr.feishu.cn/wiki/H5Yiw2O3aiENAAk3vcHcVSiEnZe' });
await sleep(9000);

const r = await cdp(ws, 'Runtime.evaluate', { expression: `(() => {
  const out = [];
  document.querySelectorAll('[data-testid], [class*="tree"], [class*="Tree"]').forEach(el => {
    const txt = (el.innerText||'').trim();
    if (/^day0?[0-9]/.test(txt) && txt.length < 60) {
      out.push({cls: el.className.toString().slice(0,60), dt: el.getAttribute('data-testid'), txt: txt.slice(0,40)});
    }
  });
  return JSON.stringify(out.slice(0,30), null, 1);
})()`, returnByValue: true });
console.log(r.result.value);
process.exit(0);
