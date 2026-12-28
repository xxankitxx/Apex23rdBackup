// how the recorded delay (health.lag_s) of 24 December moves from second to second, and what the note would do for a clock that is k seconds slow
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
for (const [n, dir] of [['apex', '../../rig/tape/apex'], ['orb', '../../rig/tape/orb'], ['loss', '../../rig/tape/loss'], ['ce', '../../rig/tape/ce']]) {
  const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null; const L = [];
  for (const [, m] of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m + '.gz'))).toString('utf8').split('\n')) { const r = JSON.parse(l); if (r.s) s = patch(s, r.s); L.push([r.t, s.health?.lag_s]); }
  const v = L.map(x => x[1]).filter(Number.isFinite).sort((a, b) => a - b), q = p => v[Math.floor(p * (v.length - 1))]; const out = {};
  for (const k of [1, 1.5, 2, 2.5, 3, 4, 6]) { let on = null, n = 0; for (const [, x] of L) { const y = x - k < -.5; if (on !== null && y !== on) n++; on = y; } out[k] = (60 * n / (L.at(-1)[0] - L[0][0])).toFixed(1); }
  console.log(n, 'lag_s min', v[0], 'p5', q(.05), 'median', q(.5), 'p95', q(.95), 'max', v.at(-1), '| changes a minute of (lag < -0.5) if the clock is k s slow:', JSON.stringify(out));
}
