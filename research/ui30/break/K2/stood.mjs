// voice.mode, headline and the two book rows of the recorded publications: node stood.mjs TAPE
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { patch } from '../../rig/patch.mjs';
const name = process.argv[2], own = path.join('tape', name), dir = fs.existsSync(path.join(own, 'head.json')) ? own : path.join('../../rig/tape', name);
const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, last = '', n = 0;
for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m[1] + '.gz'))).toString('utf8').split('\n')) {
  if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); if (!s?.voice) continue; n++;
  const v = s.voice, row = `${v.mode} | ${s.phase} | pos ${s.pos ? 'yes' : 'no'} | ${v.headline} | ` + (v.books || []).map((b) => `${b.book}: ${b.state}: ${b.text}`).join(' ; ') + ` | waits ${(v.waits || []).length} | until ${v.buys_until}`;
  const k = row.replace(/\d[\d.,]*/g, '#'); if (k !== last) { console.log(String(s.now).slice(11, 19), row.slice(0, 380)); last = k; }
}
console.log(name, 'publications', n);
