// how often each header part comes or goes: node hdr.mjs NAME...
import fs from 'node:fs';
for (const n of process.argv.slice(2)) { const f = `logs/${n}.jsonl`; if (!fs.existsSync(f)) { console.log(n, 'none'); continue; }
  if (!fs.existsSync(`logs/${n}_end.json`)) { console.log(n, 'not finished'); continue; } const L = []; for (const l of fs.readFileSync(f, 'utf8').split('\n')) { if (!l.trim()) continue; let o; try { o = JSON.parse(l); } catch { continue; } for (const x of o.fr || []) if (x[1] === 'hdr') L.push([x[0], new Set(x[2].split(','))]); }
  const all = new Set(L.flatMap(([, s]) => [...s])), t0 = L[0]?.[0], end = JSON.parse(fs.readFileSync(`logs/${n}_end.json`, 'utf8')); const out = [];
  for (const p of all) { if (p.startsWith('NO ')) continue; let c = 0, on = 0, w = null, last = null; for (const [t, s] of L.slice(1)) { const h = s.has(p); if (last !== null && h !== last) c++; if (last) on += t - w; last = h; w = t; } if (last) on += end.end - w; out.push(`${p} ${c}x ${Math.round(100 * on / (end.end - L[1][0]))}%`); }
  console.log(n.padEnd(14), `${Math.round(end.end - t0)} s |`, out.join(' | ')); }
