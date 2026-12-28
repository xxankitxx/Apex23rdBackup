// node test_level_scene.cjs [all]        Tests of the level picture. No network, no page. `all`: 1,69,932 pictures instead of 10,950 (two minutes).
'use strict';
const assert = require('node:assert'), fs = require('node:fs'), path = require('node:path');
const L = require('./level-scene.js');
const text = html => html.replace(/<[^>]*>/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/\s+/g, ' ').replace(/ ,/g, ',').trim();
const words = t => t.split(' ').filter(w => /\p{L}/u.test(w)).length, numbers = t => (t.match(/\d[\d,.]*/g) || []).length;      // counted as agent 9 counted the page
let done = 0; const test = (name, f) => { f(); done++; console.log('ok  ' + name); };
const at = (html, cls) => [...html.matchAll(new RegExp(`class="${cls}[^"]*" style="left:calc\\(50% ([+-]) ([\\d.]+)%`, 'g'))].map(m => (m[1] === '-' ? -1 : 1) * +m[2]);

const all = process.argv[2] === 'all', stop = { kind: 'stop', points: 6 }, target = { kind: 'target', points: 90 };
const walls = [null, { tests: [] }, { tests: [1, 1, 0, 1, 1, 0] }, { tests: [], broken: true }, { tests: [1], touch: true }, ...(all ? [{ tests: [1, 0] }, { tests: [], touch: true }] : [])];
const endsB = all ? [null, stop, target] : [null, stop], endsA = all ? endsB : [null, target], money = [null, -23330.4, 126606.7, ...(all ? [0] : [])];
const prices = [[25399.5, 0], [25399.5, 12], [null, null], ...(all ? [[25399.5, 5400]] : [])], chances = [null, { below: 100, above: 57 }, ...(all ? [{ below: 3, above: null }] : [])];

test('at most 12 words and 8 numbers, never empty, nothing broken in the text: every combination', () => {
  let n = 0, most = [0, 0, 0, 0];
  for (const [price, age] of prices) for (const b of walls) for (const a of walls) for (const side of [null, 'CE', 'PE']) for (const eb of side ? endsB : [null]) for (const ea of side ? endsA : [null])
    for (const rb of side ? money : [null]) for (const ra of side ? money : [null]) for (const chance of chances) {
      const w = (x, p) => x && { broken: false, touch: false, ...x, at: p };
      const d = { price, age, below: w(b, 25300), above: w(a, 25417), trade: side && { side, below: rb, above: ra, sooner: { below: eb, above: ea }, unsure: 1800 }, chance };
      const full = L.scene(d), small = L.scene(d, { small: true }), t = text(full), s = text(small), any = b || a;
      n++;
      for (const x of [full, small, L.say(d)]) assert(!/NaN|undefined|null|Infinity|\[object/.test(x), x);
      assert(words(t) <= 12 && numbers(t) <= 8, `${words(t)} words, ${numbers(t)} numbers: ${t}`);
      assert(words(s) <= (b && a && price !== null ? 6 : 10) && numbers(s) <= (age > 5 ? 6 : 5), `small: ${words(s)} words, ${numbers(s)} numbers: ${s}`);
      most = [Math.max(most[0], words(t)), Math.max(most[1], numbers(t)), Math.max(most[2], words(s)), Math.max(most[3], numbers(s))];
      for (const x of [full, small]) assert(x.includes('ls-road') && x.includes('ls-ball'), 'the road and the price are always there');
      assert.equal((full.match(/<svg/g) || []).length, price === null ? 0 : !!b + !!a);
      // what is missing is named in its place
      assert.equal(/no price yet/.test(t), price === null); assert.equal(/ (s|min) old/.test(t), price !== null && age > 5);
      assert.equal((t.match(/no level/g) || []).length, !b + !a); assert.equal((s.match(/no level/g) || []).length, !b + !a);
      const valued = side && (b && rb !== null || a && ra !== null);
      if (side && any && !valued) { assert(/value unknown/.test(t)); if (price !== null && age <= 5) assert(/value unknown/.test(s)); }
      // whether it holds: always the one word, never a figure
      assert.equal(/holds\? unknown/.test(t), !!any); assert(!/\d\s*%?\s*unknown|holds\?[^u]*\d/.test(t));
      // a chance only with a counted table and a fresh price
      if (!chance || price === null || age > 5) assert(!/%|✓|reached/.test(t + s));
    }
  console.log(`      ${n.toLocaleString('en-IN')} pictures; the fullest: ${most[0]} words and ${most[1]} numbers, small form ${most[2]} and ${most[3]}`);
});

test('no data at all still gives a picture that says so', () => {
  for (const d of [undefined, null, {}]) { const t = text(L.scene(d)); assert(/no price yet/.test(t) && /no level yet/.test(t), t); assert(/no price yet/.test(text(L.scene(d, { small: true })))); }
});

test('solid = tested, hollow = not tested, crossed = broken', () => {
  const d = w => L.scene({ price: 100, age: 0, below: null, above: { at: 110, tests: [], broken: false, ...w } });
  assert(/ls-wall ls-tested/.test(d({ tests: [1, 1, 0] }))); assert(/tested 3, held 2/.test(text(d({ tests: [1, 1, 0] })))); assert(/ls-wall ls-new/.test(d({})) && /untested/.test(text(d({}))));
  assert(/ls-wall ls-broken/.test(d({ broken: true, tests: [1, 1] })) && /broken/.test(text(d({ broken: true, tests: [1, 1] }))) && !/held/.test(text(d({ broken: true, tests: [1, 1] }))));
});

test('true distance, the same scale on both sides, a cut only beyond 40 points', () => {
  const p = (b, a) => { const h = L.scene({ price: 1000, age: 0, below: { at: 1000 - b, tests: [] }, above: { at: 1000 + a, tests: [] } }); return [at(h, 'ls-wall'), (h.match(/ls-cut/g) || []).length]; };
  for (const x of [1, 5, 10, 20, 39.9]) { const [[b, a], cut] = p(x, x); assert.equal(b, -a); assert(Math.abs(a - x * .9) < .006, x + ' -> ' + a); assert.equal(cut, 0); }
  const [[b, a], cut] = p(200, 10); assert.equal(b, -43); assert.equal(a, 9); assert.equal(cut, 1);
  assert.deepEqual(at(L.scene({ price: 1003, age: 0, below: null, above: { at: 1000, tests: [1], touch: true } }), 'ls-wall'), [0]);      // leaned on, not broken: touches the ball
});

test('the money is the page\'s own sum: option by delta and gamma, sold after charges', () => {
  global.window = {}; require('../../../../apex/static/insight-research.js'); const R = global.window.ApexResearch;
  const fees = (v, buy, n, slice) => R.fees(n, v, buy, slice);
  for (const [delta, gamma, last] of [[.52, .00127, 131.3], [-.58, .00127, 156.95], [.93, .0009, 300], [-.08, .0004, 6.2]]) for (const pts of [-60, -25, -8, 3, 17, 45]) {
    const units = 780, slice = 1800, debit = last * 1.02 * units, now = last * units - fees(last * units, false, units, slice) - debit, bid2 = Math.max(0, last + R.move({ rr: delta > 0 ? 'CE' : 'PE', delta, gamma, theta: 0, vega: 0 }, pts, 0, 0));
    const want = bid2 * units - fees(bid2 * units, false, units, slice) - debit, got = L.worth({ units, net: now, now: last, delta, gamma }, pts).rs;
    assert(Math.abs(want - got) < 1, `${delta} ${pts}: ${want} ${got}`);
  }
});

test('a stop or a target before the wall: that sale is shown, with its own distance', () => {
  const t = { side: 'CE', units: 800, net: -3000, now: 130, delta: .5, gamma: 0, stop: 124, target: 150 };
  const s = L.worth(t, -40); assert.equal(s.end.kind, 'stop'); assert(Math.abs(s.end.points - 12) < .01 && Math.abs(s.rs - (-3000 - 6 * 800 * (1 - 1.18 * .0003563 - .0015))) < .5);
  const g = L.worth(t, 60); assert.equal(g.end.kind, 'target'); assert(Math.abs(g.end.points - 40) < .01);
  assert.equal(L.worth(t, -10).end, null); assert.equal(L.worth(t, 30).end, null);
  const n = L.worth({ ...t, target: null, targetPoints: 25 }, 30); assert.equal(n.end.kind, 'target'); assert.equal(n.end.points, 25);
  const p = L.worth({ ...t, side: 'PE', delta: -.5 }, 40); assert.equal(p.end.kind, 'stop');
  assert.equal(L.worth({ ...t, delta: null }, 10).rs, null);
  const h = L.scene({ price: 1000, age: 0, below: { at: 960, tests: [] }, above: { at: 1010, tests: [1] }, trade: { side: 'CE', below: s.rs, above: 900, sooner: { below: s.end, above: null } } });
  assert(/stop ≈ −₹8,000/.test(text(h)), text(h)); assert.deepEqual(at(h, 'ls-end ls-is-stop'), [-10.8]);
});

test('too close to call has no colour', () => {
  const c = x => /ls-(plus|minus|even)/.exec(L.scene({ price: 1000, age: 0, below: null, above: { at: 1010, tests: [] }, trade: { side: 'CE', below: null, above: x, unsure: 1700 } }))[1];
  assert.deepEqual([-1700, -1600, 0, 1600, 1700].map(c), ['minus', 'even', 'even', 'even', 'plus']);
});

test('visits: tests less than five minutes apart are one, held only if nothing in it broke, other side and old ones left out', () => {
  const h = (t, k = 'held', s = 1) => [t, s, k];
  assert.deepEqual(L.visits([h(0), h(100), h(250)], 300, 1), [1]); assert.deepEqual(L.visits([h(0), h(299), h(598)], 700, 1), [1]); assert.deepEqual(L.visits([h(0), h(300)], 700, 1), [1, 1]);
  assert.deepEqual(L.visits([h(0), h(50, 'break'), h(90)], 700, 1), [0]); assert.deepEqual(L.visits([h(0, 'timeout')], 700, 1), [0]);
  assert.deepEqual(L.visits([h(0), h(10, 'held', -1)], 700, -1), [1]); assert.deepEqual(L.visits([h(0)], 2700, 1), []); assert.deepEqual(L.visits([h(900)], 800, 1), []); assert.deepEqual(L.visits([h(900), h(0)], 1000, 1), [1, 1]);
});

test('which walls: from one usual minute away, calm, crossed when broken, back when the price comes back', () => {
  const z = (id, p, w = 1.5) => ({ id, at: p, w, tests: [] }), far = z(1, 1020), near = z(2, 1008), low = z(3, 985);
  let k = L.choose(null, [far, low], 1000, 0, 6.5); assert.equal(k.above.id, 1); assert.equal(k.below.id, 3);
  k = L.choose(k, [far, low, near], 1000, 10, 6.5); assert.equal(k.above.id, 1, 'a nearer wall waits'); k = L.choose(k, [far, low, near], 1000, 69, 6.5); assert.equal(k.above.id, 1);
  k = L.choose(k, [far, low, near], 1000, 70, 6.5); assert.equal(k.above.id, 2, 'after a minute it is shown');
  k = L.choose(k, [far, low, near], 1007.5, 71, 6.5); assert.equal(k.above.id, 2, 'it stays while the price leans on it'); k = L.choose(k, [far, low, near], 1010.9, 72, 6.5); assert.equal(k.above.id, 2);
  const b = L.choose(k, [far, low, near], 1011, 73, 6.5); assert.equal(b.above.id, 1); assert.equal(b.broken.at, 1008);
  assert.equal(L.choose(b, [far, low, near], 1012, 132, 6.5).broken.at, 1008); assert.equal(L.choose(b, [far, low, near], 1012, 133, 6.5).broken, null); assert.equal(L.choose(b, [far, low, near], 1007.9, 80, 6.5).broken, null);
  assert.equal(L.choose(null, [z(9, 1005)], 1000, 0, 6.5).above, null, 'nearer than one usual minute says nothing');
  assert.equal(L.choose(L.choose(null, [far], 1000, 0, 6.5), [z(77, 1020.4)], 1000, 5, 6.5).above.id, 77, 'the same place after a fresh chart is the same wall');
  assert.equal(L.choose(L.choose(null, [far], 1000, 0, 6.5), [], 1000, 5, 6.5).above, null);
});

test('prepare: a broken wall is shown behind the price; a wall at the price is reached; the caller\'s memory is not touched', () => {
  const lv = [{ id: 1, at: 1010, w: 1.5, tests: [[5, -1, 'held']] }, { id: 2, at: 1030, w: 1.5, tests: [] }], reach = p => 50, base = { age: 0, usual: 6.5, levels: lv };
  const a = L.prepare({ ...base, price: 1000, now: 400 }, null, reach); assert.equal(a.data.above.at, 1010); assert.deepEqual(a.data.above.tests, [1]); assert.equal(a.data.below, null);
  const kept = JSON.stringify(a.kept), m = L.prepare({ ...base, price: 1009, now: 401 }, a.kept, reach); assert.equal(JSON.stringify(a.kept), kept);
  assert(m.data.above.touch); assert.equal(m.data.chance.above, 100); assert(/✓/.test(text(L.scene(m.data))) && !/100/.test(text(L.scene(m.data)).replace(/1,0\d\d/g, '')));
  const b = L.prepare({ ...base, price: 1013.5, now: 402 }, m.kept, reach); assert(b.data.below.broken); assert.equal(b.data.below.at, 1010); assert.equal(b.data.above.at, 1030); assert(/broken/.test(text(L.scene(b.data))));
  assert.equal(L.prepare({ ...base, price: 1000, now: 400, minutesLeft: 9 }, null, reach).data.chance, null); assert.equal(L.prepare({ ...base, price: 1000, now: 400 }, null, null).data.chance, null);
  const none = L.prepare({ price: null, levels: lv, now: 1, trade: { side: 'PE' } }, a.kept, reach); assert.equal(none.data.price, null); assert.equal(none.kept, a.kept); assert(/no price yet/.test(text(L.scene(none.data))));
});

test('the chance shown with a stop on the way is the chance of the stop', () => {
  const asked = [], reach = p => (asked.push(p), 40), lv = [{ id: 1, at: 960, w: 1.5, tests: [] }, { id: 2, at: 1010, w: 1.5, tests: [] }];
  L.prepare({ price: 1000, age: 0, now: 1, usual: 6.5, levels: lv, trade: { side: 'CE', units: 800, net: 0, now: 130, delta: .5, gamma: 0, stop: 124 } }, null, reach);
  assert(asked.some(p => Math.abs(p - 12) < .01) && asked.includes(10) && !asked.includes(-40), asked.join());
});

test('recorded seconds of 24 December: five different pictures, each within the limits', () => {
  const F = JSON.parse(fs.readFileSync(path.join(__dirname, 'frames_on.json'), 'utf8')), seen = new Set();
  for (const [k, f] of Object.entries(F)) { const t = text(L.scene(f.data)), s = text(L.scene(f.data, { small: true })); seen.add(t); console.log(`      ${k}: ${words(t)} words, ${numbers(t)} numbers | small ${words(s)}, ${numbers(s)} | ${t}`); assert(words(t) <= 12 && numbers(t) <= 8 && words(s) <= (k === 'no_levels' ? 7 : 6) && numbers(s) <= 5); }
  assert.equal(seen.size, 5);
});
test('no name of the page is overwritten (the first version of level-live.js took ApexLevels, the level engine of the score, and the score went dark)', () => {
  const dir = path.join(__dirname, '../../../../apex/static/'), page = [...fs.readdirSync(dir).filter(f => /\.(js|html)$/.test(f)).map(f => dir + f), path.join(dir, '../session_evidence.cjs')];
  const names = [...new Set(['level-scene.js', 'level-live.js', '../17_work/chance_reached.js'].flatMap(f => [...fs.readFileSync(path.join(__dirname, f), 'utf8').matchAll(/root\.([A-Z]\w+)\s*=[^=]/g)].map(m => m[1])))];
  assert.deepEqual(names.sort(), ['ApexChance', 'ApexLevelPicture', 'LevelScene']);
  for (const f of page) { if (/(level-scene|level-live|chance_reached)\.js$/.test(f)) continue; const t = fs.readFileSync(f, 'utf8'); for (const n of names) assert(!new RegExp(`(window|root|globalThis|win)\\.${n}\\s*=[^=]|(var|let|const|class|function)\\s+${n}\\b`).test(t), n + ' in ' + f); }
});

test('level-live.js: the page\'s own values go in, the picture comes out, the old picture stays with its age', () => {
  const vm = require('node:vm'); let clock = 0, view = null, trade = null; const on = {}, drawn = [];
  const engine = () => 'the level engine', root = { LevelScene: { ...L, paint: (box, d, o) => drawn.push([box, d, o]) }, ApexChance: require('../17_work/chance_reached.js'), ApexUsualMinute: 6.45, ApexLevels: engine, performance: { now: () => clock * 1000 }, setInterval: f => { on.second = f; },
    ApexInsights: { view: () => view }, ApexTrade: { view: () => trade }, document: { addEventListener: (n, f) => { on[n] = f; }, getElementById: () => null } };
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, 'level-live.js'), 'utf8'), { window: root, Map, Object, Number, Math });
  assert.equal(root.ApexLevels, engine); assert.equal(root.ApexLevelPicture.view().price, null);
  const near = [{ id: 1, at: 25380, w: 2, tests: [[36000, 1, 'held']] }, { id: 2, at: 25420, w: 2, tests: [] }];
  for (let i = 0; i < 700; i++) { clock = i; view = { levels: { price: 25400 + i % 60 / 20, now: 36300 + i, ageMs: 0, near } }; on['apex:view'](); }
  let d = root.ApexLevelPicture.view(); assert.equal(d.below.at, 25380); assert.deepEqual([...d.below.tests], [1]); assert.equal(d.above.at, 25420); assert.equal(d.trade, null); assert(d.chance.above > 1 && d.chance.above < 99);
  trade = { status: 'held', side: 'CE', units: 780, now: 150, netRs: 1000, delta: .5, gamma: .001, stop: 120, target: null, niftyToTarget: 400, leavesInS: 9000 }; view = { ...view, sale: { net: 800, ageMs: 400, units: 780 } }; on.second();
  d = root.ApexLevelPicture.view(); const want = L.worth({ net: 800, units: 780, now: 150, delta: .5, gamma: .001 }, 25420 - d.price).rs; assert(Math.abs(d.trade.above - want) < 1e-6);
  view.sale = null; on.second(); const fee = 1.18 * (20 + 780 * 150 * .0003563) + 780 * 150 * .0015; assert(Math.abs(root.ApexLevelPicture.view().trade.above - want - (200 - fee)) < 1e-6, 'without an exact sale: the profit shown less the sale charge');
  trade = { ...trade, leavesInS: 500 }; on.second(); assert.equal(root.ApexLevelPicture.view().chance, null, 'less than ten minutes left: no ten-minute chance');
  view = null; clock += 20; on.second(); d = root.ApexLevelPicture.view(); assert.equal(d.below.at, 25380); assert(Math.abs(d.age - 20) < 1.5, d.age); assert(/20 s old|21 s old/.test(text(L.scene(d))), text(L.scene(d)));
  const box = {}; root.ApexLevelPicture.small(box); assert.equal(drawn.at(-1)[0], box); assert.equal(drawn.at(-1)[2].small, true);
});
console.log(done + ' tests passed');
