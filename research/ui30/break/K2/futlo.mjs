// fut_hi, fut_lo and vix_prev in the recorded publications of the morning of 24 December: when does the low stop being 0?
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { patch } from '../../rig/patch.mjs';
for (const name of process.argv.slice(2)) {
  const own = path.join('tape', name), dir = fs.existsSync(path.join(own, 'head.json')) ? own : path.join('../../rig/tape', name);
  const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, last = '', n = 0;
  for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m[1] + '.gz'))).toString('utf8').split('\n')) {
    if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); if (!s) continue;
    const k = `${s.fut_lo === 0 ? 'low 0' : s.fut_lo == null ? 'low none' : 'low ok'} ${s.fut_hi == null ? 'hi none' : s.fut_hi === 0 ? 'hi 0' : 'hi ok'}`; if (k !== last) { if (n++ < 12) console.log(name, s.now.slice(11), k, 'fut', s.fut, 'ltp', s.fut_ltp, 'lo', s.fut_lo, 'hi', s.fut_hi, 'vix', s.vix, 'vix_prev', s.vix_prev); last = k; }
  }
}
