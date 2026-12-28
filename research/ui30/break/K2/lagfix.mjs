// the red clock line on the real delays of 24 December: today's rule (< -1) against the trial rule (on below -1, off from -0.5; fast: on above 5, off from 4.5)
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
for (const dir of ['tape/pre', 'tape/close', '../../rig/tape/apex', '../../rig/tape/orb', '../../rig/tape/loss', '../../rig/tape/ce']) {
  const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, a = null, b = false, na = 0, nb = 0, t0 = null, t1 = 0, hi = -9, lo = 9;
  for (const [, m] of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m + '.gz'))).toString('utf8').split('\n')) { const r = JSON.parse(l); if (r.s) s = patch(s, r.s); const x = s.health?.lag_s; if (!Number.isFinite(x)) continue; t0 ??= r.t; t1 = r.t; hi = Math.max(hi, x); lo = Math.min(lo, x); const y = x < -1, z = x < (b ? -.5 : -1); if (a !== null && y !== a) na++; if (z !== b) nb++; a = y; b = z; }
  console.log(dir, Math.round((t1 - t0) / 60) + ' min', 'delay', lo, 'to', hi, '| today changes', na, '| trial changes', nb);
}
