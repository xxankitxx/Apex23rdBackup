'use strict';
// Synthetic examples only. Exercise exactly the model embedded in the offline design.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const file = path.resolve(__dirname, '../../output/design/Apex_Seven_Ideas.html');
const html = fs.readFileSync(file, 'utf8');
const blocks = [...html.matchAll(/<script id="model">([\s\S]*?)<\/script>/g)];
assert.equal(blocks.length, 1, 'Expected one standalone model script');
const {assess, uniqueEvents} = vm.runInNewContext(
  blocks[0][1] + '\n;({assess, uniqueEvents})',
  Object.create(null), {timeout: 1000, filename: file}
);

const fixed = [15, 20, 30, 12, 15, 8];
const six = value => Array(6).fill(value);
const full = six(1);
const mixed = [80, 70, -80, 50, 60, 50];
const good = [80, 70, 70, 50, 60, 50];
const poor = [-60, -50, -70, -50, -60, -50];
let count = 0;
function check(result, fields) {
  for (const [key, expected] of Object.entries(fields)) {
    const actual = result[key];
    const msg = key + ' expected ' + expected + ', got ' + actual;
    if (typeof expected === 'number') {
      assert.ok(Number.isFinite(actual) && Math.abs(actual - expected) < 1e-8, msg);
    } else {
      assert.equal(actual, expected, msg);
    }
    count++;
  }
}

// Examples in the design, including separate measures of disagreement and inactivity.
check(assess(mixed), {p: 45, n: 24, score: 21, coverage: 100, conflict: 48/69,
  lo: 21, hi: 21, contested: true, grade: 'Mixed'});
check(assess(good), {score: 66, p: 66, n: 0, conflict: 0, grade: 'Well supported'});
check(assess(poor), {score: -59, p: 0, n: 59, conflict: 0, grade: 'Poorly supported'});
check(assess([100, 80, 80, 75, 80, 100]), {score: 84});
check(assess(six(0)), {score: 0, conflict: null, contested: false, grade: 'Mixed'});
check(assess([100, 0, 0, 0, -100, 0]), {score: 0, conflict: 1, contested: true, grade: 'Mixed'});
check(assess([90, 0, 0, 0, -90, 0]), {score: 0, conflict: 1, contested: false, grade: 'Mixed'});

// A repeated observation can appear in a second panel, but it cannot earn another vote.
const events = [
  {id: 'A|24900CE|10:00:00|42', owner: 'avwap'},
  {id: 'A|24900CE|10:00:00|42', owner: 'structure'},
  {id: 'A|24900CE|10:00:00|43', owner: 'flow'},
  {id: 'B|24900CE|10:00:00|42', owner: 'avwap'}
];
const once = [events[0], events[2], events[3]];
for (const input of [events, events.concat(events), once]) {
  assert.deepEqual(Array.from(uniqueEvents(input)), once);
  count++;
}

// No redistribution, even if the missing source had opposed the trade.
check(assess(mixed, [1,1,0,1,1,1]), {score: null, coverage: 70, lo: 15, hi: 75, grade: 'Insufficient evidence'});
check(assess(good, full, {essential: false}), {score: null, grade: 'Insufficient evidence'});
check(assess(good, full, {pending: true}), {score: 66, grade: 'Mixed'});
check(assess(six(100), [1,0,1,1,1,.375]), {score: 75, coverage: 75, lo: 50, hi: 100});
check(assess(six(100), [1,0,1,1,1,.37375]), {score: null, coverage: 74.99, grade: 'Insufficient evidence'});
check(assess(six(0), six(0)), {score: null, coverage: 0, grade: 'Insufficient evidence'});

for (const sign of [1, -1]) {
  const run = (v, q) => assess(v.map(x => x * sign), q);
  const grade = sign > 0 ? 'Well supported' : 'Poorly supported';
  check(run(six(100)), {score: 100 * sign, grade});
  for (let i = 0; i < fixed.length; i++) {
    const row = six(0);
    row[i] = 100;
    check(run(row), {score: fixed[i] * sign});
  }
  check(run([100,100,0,0,0,0]), {score: 35 * sign, grade});
  check(run([100,99.95,0,0,0,0]), {score: 34.99 * sign, grade: 'Mixed'});
  check(run([100,-100,100,0,100,0]), {score: 40 * sign, conflict: .5, contested: true, grade: 'Mixed'});
  check(run([100,100,10,0,0,0], [1,1,1,1,1,0]), {score: 38 * sign, grade: 'Mixed'});
  // Five unseen points could raise opposition to 20, crossing the 50% conflict threshold.
  check(run([100,100,70,-100,-20,0], [1,1,1,1,1,.375]),
    {score: 41 * sign, coverage: 95, contested: false, grade: 'Mixed'});
}

// Later results are never part of the entry decision. Repeat with opposite outcomes.
for (const entry of [good, poor, mixed]) {
  const before = assess(entry, full);
  for (const pnl of [15000, -15000, 0]) {
    const after = assess(entry, full, {pnl, outcome: pnl > 0 ? 'win' : pnl < 0 ? 'loss' : 'flat'});
    check(after, {score: before.score, grade: before.grade, conflict: before.conflict});
  }
}

// Deterministic stress grid of 729 complete observations. Compare with an independent dot product.
for (let i = 0; i < 3**6; i++) {
  const values = fixed.map((_, j) => 100 * (Math.floor(i / 3**j) % 3 - 1));
  const expected = fixed.reduce((sum, w, j) => sum + w * values[j] / 100, 0);
  const result = assess(values);
  check(result, {score: expected, coverage: 100, lo: expected, hi: expected});
  assert.ok(Math.abs(result.score) <= 100);
  assert.ok(result.conflict === null || (result.conflict >= 0 && result.conflict <= 1));
  count += 2;
}
console.log('PASS: ' + count + ' assertions, including all 729 complete -100/0/+100 combinations.');
