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

const url = process.argv[2];
const out = process.argv[3];

const ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
const bws = await connect(ver.webSocketDebuggerUrl);
const { targetId } = await cdp(bws, 'Target.createTarget', { url: 'about:blank' });
await sleep(400);
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const ws = await connect(list.find(x => x.id === targetId).webSocketDebuggerUrl);
await cdp(ws, 'Page.enable'); await cdp(ws, 'Runtime.enable');
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url });
await sleep(9000);

await cdp(ws, 'Runtime.evaluate', { expression: `(() => {
  const cands = Array.from(document.querySelectorAll('div')).filter(el => {
    const s = getComputedStyle(el);
    return (s.overflowY === 'auto' || s.overflowY === 'scroll') && el.scrollHeight > el.clientHeight + 200 && el.clientHeight > 400;
  }).map(el => ({el, h: el.scrollHeight}));
  cands.sort((a,b) => b.h - a.h);
  window.__sc = cands.length ? cands[0].el : document.scrollingElement;
})()` });

const collect = async () => {
  const r = await cdp(ws, 'Runtime.evaluate', {
    expression: `(() => {
      const res = [];
      document.querySelectorAll('[data-block-id]').forEach(el => {
        if (el.querySelector('[data-block-id]')) return; // leaf only
        const t = (el.innerText || '').replace(/\\u200b/g,'');
        res.push([el.getAttribute('data-block-id'), (el.getAttribute('data-block-type')||''), t]);
      });
      return JSON.stringify(res);
    })()`, returnByValue: true
  });
  return JSON.parse(r.result.value || '[]');
};

const store = new Map();
const save = (arr) => { for (const [id, type, txt] of arr) { if (!store.has(id) || (store.get(id)[1] || '').length < txt.length) store.set(id, [type, txt]); } };

await cdp(ws, 'Runtime.evaluate', { expression: `window.__sc.scrollTop = 0;` });
await sleep(1500);
save(await collect());

let stagnant = 0;
for (let i = 0; i < 600; i++) {
  const st = await cdp(ws, 'Runtime.evaluate', {
    expression: `(() => { const sc = window.__sc; const step = Math.max(200, Math.floor(sc.clientHeight*0.5)); sc.scrollTop += step; return {top: sc.scrollTop, sh: sc.scrollHeight, ch: sc.clientHeight}; })()`,
    returnByValue: true
  });
  await sleep(300);
  save(await collect());
  const v = st.result.value;
  if (v.top + v.ch >= v.sh - 10) {
    await sleep(1500);
    const st2 = await cdp(ws, 'Runtime.evaluate', { expression: `({sh: window.__sc.scrollHeight})`, returnByValue: true });
    if (st2.result.value.sh <= v.sh) { if (++stagnant > 2) break; } else stagnant = 0;
  }
}

const ids = Array.from(store.keys()).sort((a, b) => Number(a) - Number(b));
const skipLine = /^(代码块|Python|SQL|JavaScript|Bash|Shell|复制|暂无内容|LaTeX|文本)$/;
const parts = [];
for (const id of ids) {
  const [type, txt] = store.get(id);
  const t = txt.split('\n').map(s => s.trimEnd()).filter(s => s.trim() && !skipLine.test(s.trim())).join('\n');
  if (t) parts.push(t);
}
const title = (await cdp(ws, 'Runtime.evaluate', { expression: 'document.title', returnByValue: true })).result.value;
const href = (await cdp(ws, 'Runtime.evaluate', { expression: 'location.href', returnByValue: true })).result.value;
fs.writeFileSync(out, `URL: ${href}\nTITLE: ${title}\n\n${parts.join('\n')}`, 'utf8');
console.log('OK', title, 'blocks=', ids.length, 'bytes=', fs.statSync(out).size);
await cdp(bws, 'Target.closeTarget', { targetId });
process.exit(0);
