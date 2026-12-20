// CDP-based page text extractor with incremental scroll accumulation
// usage: node scrape.mjs <url> <outfile> [waitMs]
import fs from 'fs';

const url = process.argv[2];
const out = process.argv[3];
const waitMs = parseInt(process.argv[4] || '9000', 10);
const PORT = 9222;
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function cdp(ws, method, params = {}) {
  const id = ++cdp.id;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout ' + method)), 60000);
    const h = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id === id) {
        clearTimeout(t);
        ws.removeEventListener('message', h);
        if (m.error) reject(new Error(method + ': ' + JSON.stringify(m.error)));
        else resolve(m.result);
      }
    };
    ws.addEventListener('message', h);
  });
}
cdp.id = 0;

function connect(wsUrl) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(wsUrl);
    ws.addEventListener('open', () => resolve(ws));
    ws.addEventListener('error', () => reject(new Error('ws error')));
  });
}

const ver = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
const bws = await connect(ver.webSocketDebuggerUrl);
const { targetId } = await cdp(bws, 'Target.createTarget', { url: 'about:blank' });
await sleep(500);
const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
const target = list.find(t => t.id === targetId);
const ws = await connect(target.webSocketDebuggerUrl);

await cdp(ws, 'Page.enable');
await cdp(ws, 'Runtime.enable');
await cdp(ws, 'Emulation.setDeviceMetricsOverride', { width: 1600, height: 24000, deviceScaleFactor: 1, mobile: false });
await cdp(ws, 'Page.navigate', { url });
await sleep(waitMs);

const getText = async () => {
  const expr = `(() => {
    const main = document.querySelector('.docx-content, .smd-doc, .page-block-container, #docx-content') || document.body;
    return main.innerText || '';
  })()`;
  const r = await cdp(ws, 'Runtime.evaluate', { expression: expr, returnByValue: true });
  return r.result.value || '';
};

let lines = [];
const push = (txt) => {
  const ls = txt.split('\n').map(s => s.replace(/\u200b/g, '').trimEnd()).filter(s => s.trim() !== '');
  if (!lines.length) { lines = ls.slice(); return; }
  // find overlap: last K lines of lines vs first M lines of ls
  let best = 0;
  for (let k = Math.min(lines.length, ls.length, 200); k > 0; k--) {
    const a = lines.slice(lines.length - k).join('\n');
    const b = ls.slice(0, k).join('\n');
    if (a === b) { best = k; break; }
  }
  lines = lines.concat(ls.slice(best));
};

push(await getText());
// incremental scroll down; accumulate
for (let i = 0; i < 200; i++) {
  const r = await cdp(ws, 'Runtime.evaluate', {
    expression: `(() => { const before = window.scrollY; window.scrollBy(0, 1200); return {before, after: window.scrollY, h: document.body.scrollHeight}; })()`,
    returnByValue: true
  });
  await sleep(320);
  push(await getText());
  if (r.result.value.after === r.result.value.before) break;
}

const linksExpr = `JSON.stringify(Array.from(document.querySelectorAll('a[href]')).map(a => ({t:(a.innerText||'').trim().replace(/\\s+/g,' '), h:a.getAttribute('href')})).filter(o => o.h && o.h.indexOf('/wiki/') > -1 || (o.h && o.h.indexOf('/docx/') > -1)))`;
const lr = await cdp(ws, 'Runtime.evaluate', { expression: linksExpr, returnByValue: true });
const links = JSON.parse(lr.result.value || '[]');
const title = (await cdp(ws, 'Runtime.evaluate', { expression: 'document.title', returnByValue: true })).result.value;

fs.writeFileSync(out, `TITLE: ${title}\n\n${lines.join('\n')}\n\n=== LINKS ===\n${links.map(o => `${o.t} || ${o.h}`).join('\n')}`, 'utf8');
console.log('OK', title, 'lines=', lines.length, 'links=', links.length);
await cdp(bws, 'Target.closeTarget', { targetId });
process.exit(0);
