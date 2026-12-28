// health.lag_s (receive time minus exchange time) in every recorded window
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { patch } from '../../rig/patch.mjs';
for (const name of ['pre', 'orb', 'apex', 'ce', 'loss', 'close']) {
  const own = path.join('tape', name), dir = fs.existsSync(path.join(own, 'head.json')) ? own : path.join('../../rig/tape', name);
  const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, from = '', to = ''; const L = [], F = [];
  for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m[1] + '.gz'))).toString('utf8').split('\n')) {
    if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); if (!s) continue; from ||= s.now.slice(11, 19); to = s.now.slice(11, 19);
    if (Number.isFinite(s.health?.lag_s)) L.push(s.health.lag_s); if (Number.isFinite(s.fut_trade_stamp_s) && Number.isFinite(s.published_s)) F.push(s.published_s - s.fut_trade_stamp_s);
  }
  const q = (a, p) => { const b = [...a].sort((x, y) => x - y); return b.length ? b[Math.min(b.length - 1, Math.floor(p * b.length))].toFixed(2) : '-'; };
  console.log(name.padEnd(6), from, to, 'lag_s n', L.length, 'p5', q(L, .05), 'median', q(L, .5), 'p95', q(L, .95), '| published minus last futures trade stamp: p5', q(F, .05), 'median', q(F, .5), 'p95', q(F, .95));
}
