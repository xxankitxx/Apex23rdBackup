// the page's own lines for the futures' high and low, fed with the recorded publications of a whole morning: opened before 09:00 and opened after
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { patch } from '../../rig/patch.mjs';
const run = (dirS, from, tapes, fix) => {
  let src = fs.readFileSync(dirS + '/app.js', 'utf8').replace(/\r\n/g, '\n'); const a = src.indexOf('let futHi = null, futLo = null;'), b = src.indexOf('let liveHoldBase = null;', a); let body = src.slice(a, b);
  if (fix) { body = body.replace('if (!nil(S.fut_hi)) futHi =', 'if (S.fut_hi > 0) futHi =').replace('if (!nil(S.fut_lo)) futLo =', 'if (S.fut_lo > 0) futLo ='); }
  const el = {}, $ = (i) => el[i] ||= { html: '', text: '' };
  const f = new Function('$', 'nil', 'fmt', 'put', 'setHTML', 'idOf', 'last', `let S=null;${body};return (s)=>{S=s;updateDayRange();};`)($, (x) => x === null || x === undefined, (x, n) => Number(x).toLocaleString('en-IN', { minimumFractionDigits: n, maximumFractionDigits: n }), (e, t) => { e.text = t; }, (e, t) => { e.html = t; }, () => -1, {});
  let was = ''; const out = [];
  for (const name of tapes) { const own = path.join('tape', name), dir = fs.existsSync(path.join(own, 'head.json')) ? own : path.join('../../rig/tape', name), h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null;
    for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m[1] + '.gz'))).toString('utf8').split('\n')) { if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); if (!s || s.now.slice(11, 19) < from) continue; f(s);
      const t = $('hdrange').html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(), k = /L 0\.00/.test(t) ? 'L 0.00' : t ? 'ok' : 'empty'; if (k !== was) { out.push(`${s.now.slice(11, 19)} "${t}" (engine: low ${s.fut_lo}, high ${s.fut_hi})`); was = k; } was = k; var lastT = `${s.now.slice(11, 19)} "${t}" (engine: low ${s.fut_lo}, high ${s.fut_hi})`; } }
  console.log(`opened ${from}${fix ? ', with the repair' : ''}:`); for (const x of out) console.log('   ', x); console.log('    at the end', lastT);
};
const S = 'D:/ApexOptions/apex/static', T = ['pre', 'apex', 'orb', 'loss', 'ce', 'close'];
run(S, '08:58:00', T); run(S, '09:00:05', T); run(S, '08:58:00', T, true);
