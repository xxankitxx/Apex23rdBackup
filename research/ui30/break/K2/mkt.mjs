// the third small card (MARKET) in every recorded text: its label, its words, and the age of the levels beside it
import fs from 'node:fs';
for (const n of process.argv.slice(2)) {
  const f = `logs/${n}.jsonl`; if (!fs.existsSync(f)) { console.log(n, 'no log'); continue; }
  for (const line of fs.readFileSync(f, 'utf8').split('\n')) {
    if (!line.includes('"text":') ) continue; let o; try { o = JSON.parse(line); } catch { continue; }
    if (!o.x) continue; const e = Object.entries(o.x), i = e.findIndex(([k, v]) => /^MARKET/.test(v)), l = e.findIndex(([k, v]) => /^FUTURES LEVELS/.test(v));
    const show = (a) => a < 0 ? '(none)' : e.slice(a, a + 3).map(([, v]) => v).join(' | ').slice(0, 130);
    const note = e.find(([, v]) => /paused ·|^OLD \d/.test(v));
    console.log(n, String(o.text).padStart(4), '|', show(i), '||', show(l), '||', note ? note[1] : '');
  }
}
