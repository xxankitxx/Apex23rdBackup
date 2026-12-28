import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
const ist = t => new Date((t + 19800) * 1000).toISOString().slice(11, 21);
for (const n of ['loss', 'orb', 'apex', 'ce']) { const d = '../../rig/tape/' + n, h = JSON.parse(fs.readFileSync(path.join(d, 'head.json'), 'utf8')); let made = null, last = '', was = null, first = true; console.log('==', n, ist(h.first), ist(h.last), Object.keys(h).join(','));
  for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(d, m[1] + '.gz'))).toString('utf8').split('\n').filter(Boolean)) { const r = JSON.parse(l); made = r.s ? patch(made, r.s) : made; const e = made.events || []; const sig = JSON.stringify(e.slice(0, 3)); if (first) { console.log('first publication: events', e.length, sig.slice(0, 600)); first = false; last = sig; }
    const held = !!made.pos; if (was !== null && held !== was) console.log(ist(r.t), held ? 'POSITION OPENS' : 'POSITION GONE', 'now', made.now); was = held;
    if (sig !== last) { last = sig; console.log(ist(r.t), 'events', e.length, JSON.stringify(e[0]).slice(0, 260)); } } }
