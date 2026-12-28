// the page's own lines for the futures' high and low, fed as the LIVE engine feeds them: no high and low before 09:15 (engine_main.py 1435-1439), only the price ticks
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { patch } from '../../rig/patch.mjs';
const fixed = process.argv[2] === 'fix', two = process.argv[2] === 'fix2';
for (const from of ['08:58:00', '09:10:00', '09:16:00']) {
  let src = fs.readFileSync('D:/ApexOptions/apex/static/app.js', 'utf8').replace(/\r\n/g, '\n'); const a = src.indexOf('let futHi = null, futLo = null;'), b = src.indexOf('let liveHoldBase = null;', a); let body = src.slice(a, b);
  if (fixed) { const n = body.length; body = body.replace('if (!nil(S.fut_hi)) futHi = futHi === null ? S.fut_hi : Math.max(futHi, S.fut_hi);', 'if (!nil(S.fut_hi)) futHi = S.fut_hi;').replace('if (!nil(S.fut_lo)) futLo = futLo === null ? S.fut_lo : Math.min(futLo, S.fut_lo);', 'if (!nil(S.fut_lo)) futLo = S.fut_lo;'); if (body.length === n) throw Error('repair not applied'); }
  if (two) { const n = body; body = body.replace('futHi = futHi === null ? px : Math.max(futHi, px);', 'if (futHi !== null) futHi = Math.max(futHi, px);').replace('futLo = futLo === null ? px : Math.min(futLo, px);', 'if (futLo !== null) futLo = Math.min(futLo, px);'); if (body === n) throw Error('repair not applied'); }
  const el = {}, $ = (i) => el[i] ||= { html: '', text: '' }, last = {};
  const f = new Function('$', 'nil', 'fmt', 'put', 'setHTML', 'idOf', 'last', `let S=null;${body};return (s)=>{S=s;updateDayRange();};`)($, (x) => x === null || x === undefined, (x, n) => Number(x).toFixed(n), (e, t) => { e.text = t; }, (e, t) => { e.html = t; }, () => 1, last);
  const at = {};
  for (const name of ['pre', 'close']) { const dir = path.join('tape', name), h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null;
    for (const m of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m[1] + '.gz'))).toString('utf8').split('\n')) { if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); if (!s || s.now.slice(11, 19) < from) continue; const c = s.now.slice(11, 19);
      last[1] = s.fut_ltp > 0 ? s.fut_ltp : null; f(c < '09:15:00' ? { ...s, fut_hi: null, fut_lo: null } : s); for (const w of ['09:01:00', '09:14:59', '09:15:05', '09:20:30', '15:29:59']) if (c === w) at[w] = $('hdrange').html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim() + (c >= '09:15' ? ` (engine H ${s.fut_hi} L ${s.fut_lo})` : ''); } }
  console.log(`page opened ${from}${fixed || two ? ', repaired' : ''}`); for (const w in at) console.log('   ', w, at[w]);
  // 21 December: the first price at 09:00:00 was 28195 for one second, then 25802; the day's own high was 25793.2
  if (from === '08:58:00') { const e2 = {}, $2 = (i) => e2[i] ||= { html: '', text: '' }, l2 = {}, g = new Function('$', 'nil', 'fmt', 'put', 'setHTML', 'idOf', 'last', `let S=null;${body};return (s)=>{S=s;updateDayRange();};`)($2, (x) => x === null || x === undefined, (x, n) => Number(x).toFixed(n), (e, t) => { e.text = t; }, (e, t) => { e.html = t; }, () => 1, l2);
    const say = (w) => console.log('    21 Dec', w, $2('hdrange').html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim() || '(nothing)');
    l2[1] = null; g({ day: '2026-12-21', fut_hi: null, fut_lo: null }); l2[1] = 28195; g({ day: '2026-12-21', fut_hi: null, fut_lo: null }); l2[1] = 25802; g({ day: '2026-12-21', fut_hi: null, fut_lo: null }); say('09:00:02');
    l2[1] = 25792; g({ day: '2026-12-21', fut_hi: 25793.2, fut_lo: 25790.1 }); say('09:15:01'); l2[1] = 25600; g({ day: '2026-12-21', fut_hi: 25793.2, fut_lo: 25575.9 }); say('15:29:59'); }
}
