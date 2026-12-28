import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
const dir = process.argv[2]; const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, last = null, n = 0;
for (const [, m] of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m + '.gz'))).toString('utf8').split('\n')) { if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); n++;
  const k = [s.spot, s.phase, s.atm].join('|'), big = last == null || Math.abs(s.spot - last.spot) > 15 || s.phase !== last.phase || s.atm !== last.atm; if (big) { console.log(s.now.slice(11), 'spot', s.spot, 'fut', s.fut_ltp, 'phase', s.phase, 'atm', s.atm, 'feed', s.feed, 'lag', s.health?.lag_s, 'blackout', s.blackout?.on); } last = {spot: s.spot, phase: s.phase, atm: s.atm}; }
console.log(n);
