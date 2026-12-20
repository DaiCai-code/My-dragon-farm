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
const errors = [];
await cdp(ws, 'Runtime.enable'); await cdp(ws, 'Page.enable'); await cdp(ws, 'Log.enable');
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.method === 'Runtime.exceptionThrown') errors.push('EXC: ' + JSON.stringify(m.params.exceptionDetails.text) + ' ' + (m.params.exceptionDetails.exception?.description||'').slice(0,200));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push('LOG: ' + m.params.entry.text.slice(0,200));
});
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url: process.argv[2] });
await sleep(2500);
const shot = await cdp(ws, 'Page.captureScreenshot', { format: 'png' });
fs.writeFileSync(process.argv[3], Buffer.from(shot.data, 'base64'));
const info = await cdp(ws, 'Runtime.evaluate', { expression: `JSON.stringify({h1: document.querySelector('h1')?.textContent, navs: document.querySelectorAll('.navitem').length, tables: document.querySelectorAll('table').length, codes: document.querySelectorAll('pre').length, docH: document.getElementById('doc').scrollHeight})`, returnByValue: true });
console.log('info:', info.result.value);
console.log('errors:', errors.length ? errors.join('\n') : 'none');
process.exit(0);
