// the real delay of 24 December, no fault added: how often does "lag_s < -1" (the red line) change, how long does it stand
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
for (const dir of ['tape/pre', 'tape/close', '../../rig/tape/apex', '../../rig/tape/orb', '../../rig/tape/loss', '../../rig/tape/ce']) {
  const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, on = null, n = 0, tOn = 0, prev = null; const cnt = {}, first = [];
  for (const [, m] of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m + '.gz'))).toString('utf8').split('\n')) { const r = JSON.parse(l); if (r.s) s = patch(s, r.s); const x = s.health?.lag_s; cnt[x] = (cnt[x] || 0) + 1; const y = x < -1; if (on !== null && y !== on) { n++; if (first.length < 8) first.push(s.now + (y ? ' on' : ' off')); } if (on && prev) tOn += r.t - prev; on = y; prev = r.t; }
  console.log(dir, 'values', JSON.stringify(cnt), 'red line switches', n, 'on for', Math.round(tOn), 's', first.join(', '));
}
