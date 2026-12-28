import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
const T = {pre: 'tape/pre', apex: '../../rig/tape/apex', orb: '../../rig/tape/orb', loss: '../../rig/tape/loss', ce: '../../rig/tape/ce'}; const ist = t => new Date((t + 19800) * 1000).toISOString().slice(11, 19);
const want = process.argv[2].split(','), every = +process.argv[3] || 60; let lastT = 0;
for (const [n, d] of Object.entries(T)) { if (process.argv[4] && !process.argv[4].split(',').includes(n)) continue; const h = JSON.parse(fs.readFileSync(path.join(d, 'head.json'), 'utf8')); let made = {s: null, f: {}}; console.log(n, ist(h.first), ist(h.last));
  for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(d, m[1] + '.gz'))).toString('utf8').split('\n').filter(Boolean)) { const r = JSON.parse(l); made = {t: r.t, s: r.s ? patch(made.s, r.s) : made.s, f: {}}; if (r.t < lastT + every) continue; lastT = r.t; const H = made.s.heroes || [];
    if (!globalThis.shown) { globalThis.shown = 1; console.log(JSON.stringify(H[0])); }
    console.log(ist(r.t), 'spot', made.s.spot ?? made.s.idx ?? '', want.map(w => { const [k, s] = w.split('|'); const q = H.find(x => String(x.k ?? x.strike) === k && (x.rr ?? x.side) === s); return w + ' ' + (q ? [q.ltp ?? q.last ?? q.px, q.bid, q.ask].join('/') : '-'); }).join('  ')); } }
