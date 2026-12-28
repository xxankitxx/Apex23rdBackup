// K1: at each new heading (signal, purchase) what printed words are older than the heading, i.e. left from the trade before. node left.mjs NAME
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), name = process.argv[2], R = fs.readFileSync(path.join(HERE, 'logs', name + '.jsonl'), 'utf8').trim().split('\n').map(x => { try { return JSON.parse(x); } catch { return null; } }).filter(Boolean).flatMap(x => x.L.fr), hm = t => new Date(t + 19800000).toISOString().slice(11, 22);
const cur = {}, when = {}, M = []; let lk = null;
const fr = []; for (const x of R) { const l = fr.at(-1); if (l && l.p === x[0]) l.x.push(x); else fr.push({p: x[0], w: x[1], x: [x]}); }
for (const f of fr) { for (const [p, w, k, v] of f.x) { cur[k] = v; when[k] = w; } const d = (() => { try { return JSON.parse(cur.data).status; } catch { return null; } })(), k = [cur.name, cur.leg, d].join('|'); if (k !== lk) { M.push({w: f.w, k, snap: {...cur}, when: {...when}}); lk = k; } }
for (const m of M.slice(1)) { console.log(hm(m.w), m.k); const old = Object.entries(m.snap).filter(([k, v]) => m.when[k] < m.w && v != null && v !== '' && !/^HIDDEN:/.test(v)).map(([k, v]) => `${k}=${String(v).slice(0, 70)} (${hm(m.when[k]).slice(0, 8)})`); console.log('    older than this heading:', old.join(' ; ')); }
