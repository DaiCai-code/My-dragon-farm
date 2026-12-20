import fs from 'fs';
import path from 'path';

const KB = 'KB';
const files = fs.readdirSync(KB).filter(f => f.endsWith('.md')).sort();
const docs = files.map(f => {
  const md = fs.readFileSync(path.join(KB, f), 'utf8').replace(/\r\n/g, '\n');
  const id = f.replace(/\.md$/, '');
  let nav = id;
  const m = md.match(/^#\s+(.*)$/m);
  if (m) {
    let t = m[1].trim();
    if (/^day\d\d/i.test(t)) {
      const n = t.match(/^day(\d\d)/i)[1];
      nav = 'day' + n + ' · ' + t.replace(/^day\d\d\.?\s*[-\s]*/i, '').trim();
    } else {
      nav = t;
    }
  }
  return { id, file: f, nav, md };
});

const tpl = fs.readFileSync('tools/viewer_template.html', 'utf8');
const json = JSON.stringify(docs).replace(/</g, '\\u003c');
const out = tpl.replace('__DATA__', () => json);
fs.writeFileSync('index.html', out, 'utf8');
console.log('docs:', docs.length, 'bytes:', fs.statSync('index.html').size);
docs.forEach(d => console.log(' -', d.id, '|', d.nav, '|', d.md.length));
