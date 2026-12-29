'use strict';
// Run with Node alone, optionally passing the original app.js for differential checks.
// Append --bench after the original file to time just the comparison book renderer.
// Extract only render helpers. No application startup, timers or network.
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const current = fs.readFileSync(path.join(__dirname, '../apex/static/app.js'), 'utf8');
const baseline = process.argv[2] && fs.readFileSync(process.argv[2], 'utf8');

function dashboard(source) {
  const section = (start, stop) => {
    const a = source.indexOf(start), b = source.indexOf(stop, a);
    assert(a >= 0 && b > a, start);
    return source.slice(a, b);
  };
  const log = [], writes = [], elements = {}, counts = {scheduled: 0, exp: 0, trig: 0, rows: 0};
  const g = new Proxy({}, {
    get(_, k) {
      return (...args) => {
        log.push([k, ...args]);
        if (k === 'measureText') return {width: args[0].length * 6};
        if (k.endsWith('Gradient')) {
          const id = log.length;
          return {id, addColorStop: (...a) => log.push(['stop', id, ...a])};
        }
      };
    },
    set(_, k, value) { log.push([k, value?.id ?? value]); return true; }
  });
  function get(id) {
    if (elements[id]) return elements[id];
    let width = 300, height = 150, cssHeight = '', text = '';
    return elements[id] = {
      clientWidth: 504, clientHeight: 290, isConnected: true,
      get width() { return width; }, set width(v) { writes.push([id, 'w', v]); width = v; },
      get height() { return height; }, set height(v) { writes.push([id, 'h', v]); height = v; },
      style: {get height() { return cssHeight; }, set height(v) { writes.push([id, 'css', v]); cssHeight = v; }},
      getContext: () => g, getAttribute: () => height,
      get textContent() { return text; }, set textContent(v) { writes.push([id, 'text']); text = v; },
      set hh(v) { if (id === 'books') counts.rows++; this.html = v; }
    };
  }
  const doc = {hidden: false, querySelector: () => null, getElementById: get,
    body: {classList: {contains: () => doc.stale}}};
  const win = {devicePixelRatio: 1};
  const math = Object.create(Math);
  for (const key of ['exp', 'cos', 'sin']) math[key] = x => {
    counts[key === 'exp' ? 'exp' : 'trig']++;
    return Math[key](x);
  };
  const code = [
    section('"use strict";', 'async function loadInstruments'),
    section('const idOf =', '// council books'),
    section('const ADV =', 'function renderVerdict'),
    section('const SH =', 'const pop ='),
    section('const hex6 =', 'function renderTrades'),
    section('function renderBook', 'function renderTape'),
    'return {frame, fit, anim, RM, away, renderHeavy, renderBooks, drawOI, drawTrace, drawStraddle,',
    'drawPosLine, pnlBuf, futBuf, E, set(s) { S = s; flashAt = 0; }};'
  ].join('\n');
  const api = new Function('document', 'window', 'Math', 'performance', 'requestAnimationFrame', 'getComputedStyle', code)(
    doc, win, math, {now: () => 0}, () => counts.scheduled++,
    () => ({getPropertyValue: k => '#' + (123456 + k.charCodeAt(2) * 157).toString(16).padStart(6, '0')}));
  api.E.posline = get('posline');
  return {...api, doc, win, get, log, writes, counts};
}

// Independent checks for backing-store resets, hidden charts and invalidation.
const ui = dashboard(current), cv = ui.get('tri');
ui.fit(cv); ui.writes.length = 0;
ui.fit(cv); cv.clientWidth++; ui.fit(cv); cv.clientHeight++; ui.fit(cv);
assert.deepEqual(ui.writes, [['tri', 'w', 505], ['tri', 'h', 291]]);
ui.win.devicePixelRatio = 1.25; ui.fit(cv);
assert.deepEqual(ui.writes.slice(2), [['tri', 'w', 631], ['tri', 'h', 364]]);
// Repeat zero-layout paints, including a DPI change while hidden, then reveal.
const pos = ui.get('posline');
ui.win.devicePixelRatio = 2;
pos.clientWidth = 360; pos.clientHeight = 72;
ui.fit(pos);
assert.deepEqual([pos.width, pos.height], [720, 144]);
pos.clientWidth = pos.clientHeight = 0;
for (const ratio of [2, 2, 2, 1.25, 2.625, .8, 1.5, 3]) {
  ui.win.devicePixelRatio = ratio;
  ui.fit(pos);
  assert.deepEqual([pos.width, pos.height], [0, 144]);
}
pos.clientWidth = 400; pos.clientHeight = 116;
ui.fit(pos);
assert.deepEqual([pos.width, pos.height], [1200, 348]);
ui.win.devicePixelRatio = 1.25;
ui.away.add('oi'); ui.writes.length = 0;
ui.drawOI({}); ui.drawOI({}); ui.drawOI({chain: Array(75)});
assert.deepEqual(ui.writes, [['oi', 'css', '220px'], ['oi', 'css', '1670px']]);

const makeState = () => ({
  tiles: Array.from({length: 50}, (_, i) => ({sym: 'SYM' + i, w: i % 8, m: i - 20, z: i / 10 - 3})),
  domino: {dir: 1, z: 2, S_up: .6, S_dn: .4}, episode: {dir: 1, first: 'SYM3', age: 4, fut0: 24400}, late: .1,
  variants: Array.from({length: 166}, (_, i) => ({name: 'book' + i, open: i % 7 === 1, pnl_rs: 100 * (i - 50)})),
  champion: 'book4', learning: {status: 'GO', scoreboard: {n: 100}}
});
const s = makeState();
ui.renderBooks(s); ui.writes.length = 0; ui.renderBooks(makeState());
assert.equal(ui.counts.rows, 1); assert.deepEqual(ui.writes, []);
s.learning.status = 'KILL'; s.learning.scoreboard.n++; ui.renderBooks(s);
assert.equal(ui.counts.rows, 1); assert.equal(ui.get('lstat').textContent, 'historical test limit reached');
assert.doesNotMatch(ui.get('sprt').textContent,/retired|proven/i);
assert.match(ui.get('sprt').textContent, /101 trades/);
for (const mutate of [
  () => s.variants[0].pnl_rs = 123456, () => s.variants[1].open = false, () => s.champion = 'book5',
  () => s.variants[8].name = 'RAW', () => s.variants.reverse(), () => s.variants.pop(),
  () => s.variants.splice(0)
]) {
  const before = ui.get('books').html;
  mutate(); ui.renderBooks(s);
  assert.notEqual(ui.get('books').html, before);
}
ui.set(s); ui.log.length = 0; ui.counts.exp = 0; ui.frame(36);
assert.equal(ui.counts.exp, 1); // only the motion interpolation
const line = ui.log.filter(x => ['moveTo', 'lineTo'].includes(x[0]));
const R = 291 * .21;
for (let j = 0; j < 355; j++) {
  const i = j % 71, a = ui.anim.rot + Math.floor(j / 71) * Math.PI * 2 / 5 + i * .085;
  const r = R * 2.3 * Math.exp(-i * .035);
  assert.deepEqual(line[j], [i ? 'lineTo' : 'moveTo', 505 / 2 + Math.cos(a) * r, 291 * .52 + Math.sin(a) * r]);
}
const names = () => ui.log.filter(x => x[0] === 'fillText' && /^SYM/.test(x[1])).map(x => x[1]);
assert.deepEqual(names().slice(0, 3), ['SYM7', 'SYM15', 'SYM23']);
s.tiles[0].w = 9; ui.log.length = 0; ui.frame(72); assert.equal(names()[0], 'SYM0');
s.tiles[0] = {...s.tiles[0], sym: 'SYMnew'}; ui.log.length = 0; ui.frame(108);
assert.equal(names()[0], 'SYMnew');
console.log('OK canvas sizing, geometry, stable ordering, tile and book changes');

if (baseline) {
  const a = dashboard(baseline), b = dashboard(current);
  const state = makeState();
  let commands = 0;
  for (const view of [a, b]) {
    view.set(state); view.counts.exp = view.counts.trig = 0;
    for (let i = 0; i < 200; i++) {
      view.futBuf.push([i, 24400 + Math.sin(i)]); view.pnlBuf.push([i, Math.cos(i)]);
    }
  }
  for (let i = 0; i < 120; i++) {
    if (i % 9 === 0) state.tiles.reverse();
    if (i % 11 === 0) state.variants[0].pnl_rs -= 50;
    if (i % 17 === 0) state.variants.reverse();
    if (i % 13 === 0) state.tiles[2] = {...state.tiles[2], w: i % 8};
    state.tiles[4].z = i / 10 - 4;
    state.episode.dir = i % 3 ? -1 : 1;
    state.pos = i % 6 ? null : {fut_in: 24401, entry: 100, lock_armed: true, lock_floor: 101};
    state.params = i % 4 ? undefined : {spot_dc: 720};
    state.spot_range = {lo: 24390, hi: 24405, age: i % 10}; state.spot = 24385 + i % 30;
    for (const v of [a, b]) {
      v.doc.hidden = i % 19 === 0; v.doc.stale = i % 5 === 0; v.RM.matches = i % 7 === 0;
      if (i % 23 === 0) v.away.add('tri'); else v.away.delete('tri');
      v.win.devicePixelRatio = [1, 1.25, 1.5, 2][i % 4];
      v.get('tri').clientWidth = 300 + i; v.get('tri').clientHeight = 360 - i;
      // Since Doc 188 the loop requests its successor only while in view.
      // The six offscreen inputs (0, 23, 46, 69, 92, 115) request none.
      const before = v.counts.scheduled;
      v.frame(i * 16);
      assert.equal(v.counts.scheduled - before, i % 23 === 0 ? 0 : 1, 'triangle scheduling at frame ' + i);
      v.renderBooks(state); v.renderHeavy(state);
      if (i % 10 === 0) {
        v.drawTrace(state); v.drawPosLine(state.pos);
        v.drawOI({...state, chain: Array.from({length: 75}, (_, j) => [22500 + j * 50, j, 100 - j, j - 10, j - 30])});
        v.drawStraddle({series: [[1, 20], [100, 22], [200, 21]]}, 200);
      }
    }
    assert.deepEqual(b.log, a.log); commands += a.log.length;
    assert.deepEqual(b.anim, a.anim);
    for (const id of ['books', 'hw', 'hw2', 'lstat', 'sprt', 'tracehint', 'hwhint', 'pcr', 'force', 'gex']) {
      assert.equal(b.get(id).html, a.get(id).html); assert.equal(b.get(id).textContent, a.get(id).textContent);
    }
    b.log.length = a.log.length = 0;
  }
  assert.equal(b.counts.scheduled, 114); assert.equal(a.counts.scheduled, 114);
  console.log('OK differential canvas operations', commands, 'baseline', a.counts, 'current', b.counts);
}

if (baseline && process.argv.includes('--bench')) {
  const a = dashboard(baseline), b = dashboard(current);
  function measure(view, state) {
    const start = performance.now();
    view.renderBooks(state);
    return performance.now() - start;
  }
  function summary(values) {
    values.sort((x, y) => x - y);
    const at = p => +values[Math.ceil(p * values.length) - 1].toFixed(4);
    return {p50: at(.5), p95: at(.95), max: at(1)};
  }
  for (const interval of [0, 15, 1]) {
    const state = makeState(), before = [], after = [];
    for (let i = -60; i < 300; i++) {
      if (interval && i % interval === 0) state.variants[1].pnl_rs--;
      const fresh = JSON.parse(JSON.stringify(state));
      const first = measure(i % 2 ? b : a, fresh), second = measure(i % 2 ? a : b, fresh);
      assert.equal(b.get('books').html, a.get('books').html);
      if (i >= 0) {
        before.push(i % 2 ? second : first);
        after.push(i % 2 ? first : second);
      }
    }
    console.log('renderBooks ms', {interval, samples: before.length, baseline: summary(before), current: summary(after)});
  }
}

/* A new champion, a moved scale and reordered rows must re-render every affected
 * price and label. Compare a persistent host to a fresh render on the same frame. */
const cachedUI = dashboard(current);
const changing = makeState();
for (let i = 0; i < 95; ++i) {
  const variants = changing.variants;
  variants[(i * 11) % variants.length].pnl_rs += i % 3 ? 9 : -11;
  if (i % 5 === 0) variants[3].open = !variants[3].open;
  if (i % 7 === 0) variants[1].pnl_rs = 15000 - i * 3;
  if (i % 11 === 0) changing.champion = variants[i].name;
  if (i % 13 === 0) variants.reverse();
  if (i % 17 === 0) variants[2].pnl_rs = i % 2 ? 0 : -0;
  if (i === 18) variants[4].pnl_rs = NaN;
  if (i === 19) variants[4].pnl_rs = -900;
  if (i % 19 === 0) variants[5].name = i % 2 ? "conductor" : "RAW";
  const freshUI = dashboard(current);
  freshUI.renderBooks(changing);
  cachedUI.renderBooks(changing);
  assert.equal(cachedUI.get('books').html, freshUI.get('books').html);
}
console.log('OK 95 changing book frames match fresh output');
