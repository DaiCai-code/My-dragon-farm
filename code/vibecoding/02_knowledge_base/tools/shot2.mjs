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
await cdp(ws, 'Runtime.enable'); await cdp(ws, 'Page.enable');
ws.addEventListener('message', (ev) => {
  const m = JSON.parse(ev.data);
  if (m.method === 'Runtime.exceptionThrown') errors.push('EXC: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 300));
});
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1440, height: 950, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url: process.argv[2] });
await sleep(2000);
if (process.argv[4]) {
  const r = await cdp(ws, 'Runtime.evaluate', { expression: process.argv[4], returnByValue: true });
  console.log('eval:', JSON.stringify(r.result.value));
  await sleep(1200);
}
if (process.argv[5]) {
  await cdp(ws, 'Runtime.evaluate', { expression: `document.getElementById('main').scrollTop = ${process.argv[5]}` });
  await sleep(600);
}
const shot = await cdp(ws, 'Page.captureScreenshot', { format: 'png' });
fs.writeFileSync(process.argv[3], Buffer.from(shot.data, 'base64'));
const info = await cdp(ws, 'Runtime.evaluate', { expression: `JSON.stringify({h1:document.querySelector('h1')?.textContent, tables:document.querySelectorAll('table').length, codes:document.querySelectorAll('pre').length, cards:document.querySelectorAll('.rcard').length})`, returnByValue: true });
console.log('info:', info.result.value, 'errors:', errors.join('; ') || 'none');
process.exit(0);
