// how often the card says PAUSED or an age while nothing is wrong: node pauses.mjs NAME...
import fs from 'node:fs';
for (const n of process.argv.slice(2)) { const f = `logs/${n}.jsonl`; if (!fs.existsSync(f)) { console.log(n, 'none'); continue; } const e = fs.existsSync(`logs/${n}_end.json`) ? JSON.parse(fs.readFileSync(`logs/${n}_end.json`, 'utf8')) : { t0: 0 };
  const out = []; let legs = 0, leg = null, last = null, t1 = 0; for (const l of fs.readFileSync(f, 'utf8').split('\n')) { if (!l.trim()) continue; let o; try { o = JSON.parse(l); } catch { continue; } for (const [t, k, v] of o.fr || []) { if (k === 'leg' && v !== leg) { if (leg !== null) legs++; leg = v; } if (k === 'fresh') { if (last && last !== 'Live' && last !== 'Final' && v === 'Live') out.push(`${(t1 - e.t0).toFixed(0)}: ${last} ${(t - t1).toFixed(1)} s`); if (v !== last) { t1 = t; last = v; } } } }
  console.log(n.padEnd(16), 'option changes', legs, '| not Live:', out.join(', ') || 'never'); }
