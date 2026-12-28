// K5: reads K1's recordings of whole trades (every text change on the first screen) and tells what stood together, for how long.
import fs from 'node:fs'; import path from 'node:path'; const D = '../K1/logs', hm = t => new Date((t / 1000 + 19800) * 1000).toISOString().slice(11, 21);
const files = process.argv.slice(2); const tot = {}; const add = (k, ms) => { tot[k] = (tot[k] || 0) + ms; };
for (const f of files) { const st = {}; let last = null, out = []; const lines = fs.readFileSync(path.join(D, f + '.jsonl'), 'utf8').split('\n').filter(Boolean); let first = null;
  const ev = []; for (const l of lines) { const o = JSON.parse(l); for (const x of o.L.fr || []) ev.push(x); } let t0 = ev[0][1];
  const flush = t => { if (last == null) { last = t; return; } const ms = t - last; if (ms > 0) { const word = st.word || ('[' + (st.alt || '') + ']'), stt = /"status":"(\w+)"/.exec(st.data || '')?.[1], tot1 = parseInt((st.total || '').replace('−', '-')), pn = (st.rs || '')[0]; add(`${stt} | word ${word}`, ms); if (stt === 'held') { add(`held | ${word} | near:${st.near || '-'}`, ms); add(`held | ${word} | profit ${/−/.test(st.rs) ? 'behind' : 'ahead'}`, ms); add(`held | trail ${(st.since || '')[0] || ''} | back ${(st.back || '')[0] || ''}`, ms); } } last = t; };
  let i = 0; while (i < ev.length) { const t = ev[i][1]; flush(t); while (i < ev.length && ev[i][1] === t) { st[ev[i][2]] = ev[i][3]; i++; } }
  console.log(f, hm(t0), '->', hm(last), 'changes', ev.length); }
for (const [k, v] of Object.entries(tot).sort()) console.log((v / 1000).toFixed(1).padStart(8), 's', k);
