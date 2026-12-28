import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
const dir = process.argv[2], want = process.argv[3]; const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null;
out: for (const [, m] of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m + '.gz'))).toString('utf8').split('\n')) { const r = JSON.parse(l); if (r.s) s = patch(s, r.s); if (s.now.slice(11) >= want) break out; }
console.log(s.now, JSON.stringify(eval('(s=>' + process.argv[4] + ')')(s)));
