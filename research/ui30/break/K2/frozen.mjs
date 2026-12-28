// how often the new red words of the header (app.js 22:17: frozen quotes, recorder stopped, feed slow mode, after 5 s) would have stood in the recorded publications
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import {patch} from '../../rig/patch.mjs';
const dirs = [...fs.readdirSync('../../rig/tape').map(x => '../../rig/tape/' + x), 'tape/pre', 'tape/close'].filter(d => fs.existsSync(path.join(d, 'head.json')));
for (const dir of dirs) {
  const h = JSON.parse(fs.readFileSync(path.join(dir, 'head.json'), 'utf8')); let s = null, since = 0, on = null, t0 = null, t1 = null; const spans = [], raw = {};
  for (const [, m] of h.minutes) for (const l of zlib.gunzipSync(fs.readFileSync(path.join(dir, m + '.gz'))).toString('utf8').split('\n')) { if (!l) continue; const r = JSON.parse(l); if (r.s) s = patch(s, r.s); t0 ??= r.t; t1 = r.t; const x = s?.health || {};
    const why = (x.frozen || []).length ? 'Frozen quotes' : x.rec_state === -1 ? 'Recorder stopped' : x.feed_sync === -1 ? 'Feed slow mode' : ''; if (why) raw[why] = (raw[why] || 0) + 1;
    if (!why) since = 0; else since ||= r.t; const w = why && r.t - since >= 5 ? why : ''; if (w !== (on?.w || '')) { if (on) { on.to = r.t; spans.push(on); on = null; } if (w) on = {w, from: r.t, what: (x.frozen || []).join(', ')}; } }
  if (on) { on.to = t1; spans.push(on); } const hm = t => new Date((t + 19800) * 1000).toISOString().slice(11, 19);
  console.log(dir, t0 && hm(t0), '-', t1 && hm(t1), 'raw', JSON.stringify(raw), 'red words', spans.length, spans.slice(0, 6).map(x => `${x.w} ${hm(x.from)}-${hm(x.to)} ${x.what}`).join(' | '));
}
