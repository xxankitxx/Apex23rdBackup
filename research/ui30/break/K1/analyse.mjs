// K1: reads a log of multi.mjs and prints counts. node analyse.mjs NAME [--ev] [--all]
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), name = process.argv[2], has = k => process.argv.includes('--' + k);
const R = fs.readFileSync(path.join(HERE, 'logs', name + '.jsonl'), 'utf8').trim().split('\n').map(x => { try { return JSON.parse(x); } catch { return null; } }).filter(Boolean), hm = t => new Date(t + 19800000).toISOString().slice(11, 22);
const ev = R.flatMap(x => x.L.ev), fr = R.flatMap(x => x.L.fr), sm0 = R.flatMap(x => x.L.sm), cv = R.flatMap(x => x.L.cv), st = R.at(-1).st;
// whole samples again from the differences
let cur = {}; const sm = sm0.map(([p, w, d]) => { if (d) cur = {...cur, ...d}; return {p, w, ...cur}; });
const J = x => { try { return JSON.parse(x); } catch { return null; } };
const T0 = sm[0].w, T1 = sm.at(-1).w, mins = (T1 - T0) / 60000; console.log(`== ${name}: ${hm(T0)} to ${hm(T1)}, ${mins.toFixed(1)} min; looks ${st.samples}, longest gap ${st.gapMax} ms, samples ${sm.length}, frames ${st.frames}, views ${st.views}, trades ${st.trades}, watched ${st.watched}`);
// ---- the moments: signal, purchase, sale (from the publication itself)
const M = []; for (let i = 1; i < sm.length; i++) { const a = sm[i - 1], b = sm[i]; if (!a.s_pend && b.s_pend) M.push([b.w, 'signal']); if ((b.p_key || null) && (a.p_tin !== b.p_tin || a.p_key !== b.p_key)) M.push([b.w, 'purchase']); if (a.p_key && !b.p_key) M.push([b.w, 'sale']); } console.log('moments:', M.map(x => hm(x[0]) + ' ' + x[1]).join(', '));
const near = w => M.some(([m]) => w >= m - 1500 && w <= m + 2500);
// ---- panels: appeared, vanished, emptied, greyed, height
const PAN = [['liveCard', /^#liveCard\b/], ['liveTiles', /^#liveTiles\b/], ['liveSmall', /^#liveSmall\b/], ['sessionTrades', /^#(sessionTrades|tt|tstats|session)/], ['lights', /^#lights\b/], ['liveAccounts', /^#(liveAccounts|accounts|acc)/]]; const box = {}; const key = w => (PAN.find(p => p[1].test(w)) || ['elsewhere'])[0];
for (const [p, w, who, what, d] of ev) { const k = key(who); (box[k] ||= {near: {}, away: {}, list: []})[near(w) ? 'near' : 'away'][what] = (box[k][near(w) ? 'near' : 'away'][what] || 0) + 1; box[k].list.push([hm(w), who, what, d, near(w)]); }
for (const k of [...PAN.map(p => p[0]), 'elsewhere']) console.log(' ', k.padEnd(14), 'within 1.5 s before to 2.5 s after a signal, purchase or sale:', JSON.stringify(box[k]?.near || {}), ' at other times:', JSON.stringify(box[k]?.away || {}));
if (has('ev')) for (const k in box) for (const x of box[k].list) if (has('all') || !x[4]) console.log('   ', k, x.join(' '));
// ---- the numbers, five times a second
const bad = {}, hit = (k, s, d) => { (bad[k] ||= []).push([s.w, d]); }; const N = {};
const num = t => { if (t == null) return null; const m = /([+\-−]?)₹?([\d,]+(?:\.\d+)?)/.exec(t); return m ? (m[1] === '−' || m[1] === '-' ? -1 : 1) * +m[2].replace(/,/g, '') : null; };
const rupee = v => Math.round(v);
let lastWord = null, lastTot = null, flips = [], totMoves = [], wordless = 0, held = 0; const buckets = {};
for (const s of sm) {
  N.all = (N.all || 0) + 1; const tot = num(s.d_total), tiles = (J(s.d_tiles) || []).map(num), sub = J(s.d_tsub) || [], cls = J(s.d_tcls) || [];
  if (s.d_shows === 'now' && s.vtot != null) { N.now = (N.now || 0) + 1; if (tot !== s.vsh && tot !== num(String(s.vsh))) hit('printed total is not view().shown', s, `${s.d_total} / ${s.vsh}`); if (tot !== Math.round(s.vtot)) hit('printed total is not view().total', s, `${s.d_total} / ${s.vtot}`);
    if (s.d_word && s.d_word.toUpperCase() !== String(s.vw || '').toUpperCase()) hit('word is not view().word', s, `${s.d_word} / ${s.vw}`); }
  if (tot != null && s.d_shows !== 'none') { const inT = tiles.map((v, i) => v != null && !/k-wait|waiting/.test(cls[i] + ' ' + sub[i]) ? v : 0), sum = inT.reduce((a, b) => a + b, 0); N.sum = (N.sum || 0) + 1; if (sum !== tot) hit('tiles do not add up', s, `${sum} against ${tot}: ${s.d_tiles} ${s.d_tsub}`); const pl = num(s.d_plus), mi = num(s.d_minus); if (s.d_sumvis === 'visible' && (pl ?? 0) - (mi ?? 0) !== tot) hit('FOR minus AGAINST is not the total', s, `${s.d_plus} ${s.d_minus} ${tot}`); }
  if (s.p_key) { held++; const price = [s.p_tick, s.p_last].filter(x => typeof x === 'number'), want = price.map(x => rupee(x * s.p_qty - (s.p_fe * s.p_qty + s.p_fee))), got = num(s.d_rs); N.money = (N.money || 0) + 1; if (s.d_status === 'held' && !want.some(x => Math.abs(x - got) <= 1)) hit('profit is not the account\'s', s, `${got} against ${want}`); if (s.d_status !== 'held') hit('held in the publication, not on the card', s, s.d_status);
    if (s.d_word && tot != null) { const b = tot >= 20 ? 'HOLD' : tot <= -20 ? 'EXIT' : 'WAIT'; buckets[s.d_word + ' at ' + (tot >= 20 ? '>=20' : tot <= -20 ? '<=-20' : 'between')] = (buckets[s.d_word + ' at ' + (tot >= 20 ? '>=20' : tot <= -20 ? '<=-20' : 'between')] || 0) + 1; } }
  if (s.d_word !== lastWord) { flips.push([s.w, lastWord, s.d_word, s.d_total]); lastWord = s.d_word; } if (s.d_total !== lastTot) { totMoves.push(s.w); lastTot = s.d_total; }
}
console.log('samples: all', N.all, ', with a current total', N.now || 0, ', tile sums', N.sum || 0, ', money', N.money || 0); for (const k in bad) console.log('  WRONG', k, bad[k].length, 'samples, first', bad[k].slice(0, has('all') ? 40 : 6).map(x => hm(x[0]) + ' ' + x[1]).join(' ; ')); if (!Object.keys(bad).length) console.log('  nothing wrong');
// ---- alive
const per = {}; for (const w of totMoves) per[hm(w).slice(0, 5)] = (per[hm(w).slice(0, 5)] || 0) + 1; const v = Object.values(per); console.log('total moved', totMoves.length, 'times =', (totMoves.length / mins).toFixed(1), 'a minute; least', Math.min(...v), 'most', Math.max(...v), 'in one minute;', JSON.stringify(per));
let quiet = 0, qa = 0; for (let i = 1; i < totMoves.length; i++) if (totMoves[i] - totMoves[i - 1] > quiet) { quiet = totMoves[i] - totMoves[i - 1]; qa = totMoves[i - 1]; } console.log('longest time without a move', (quiet / 1000).toFixed(0), 's from', hm(qa)); console.log('words:', flips.map(x => hm(x[0]) + ' ' + (x[2] || '-') + ' at ' + x[3]).join(', ')); console.log('word against total:', JSON.stringify(buckets));
// ---- the line
const c2 = {}; for (const [p, w, h, r, W] of cv) c2[hm(w).slice(0, 5)] = [(c2[hm(w).slice(0, 5)]?.[0] || 0) + 1, r, W]; console.log('line redrawn (times, right end px of width) by minute:', Object.entries(c2).map(([k, x]) => k + ' ' + x[0] + 'x ' + x[1] + '/' + x[2]).join(', '));
// ---- the name
const nms = []; let ln = null; for (const s of sm) { const k = [s.d_status, s.d_name, s.d_leg, s.d_own].join(' | '); if (k !== ln) { nms.push(hm(s.w) + ' ' + k); ln = k; } } console.log('heading:'); for (const x of nms) console.log('   ', x);
