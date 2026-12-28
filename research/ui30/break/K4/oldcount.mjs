// K4: words and numbers on the OLD page (research/ui30/build/static_before), same counter as for the new page.
// node oldcount.mjs held_win|flat 1366x768 tag
import fs from 'node:fs';import {open} from './cdp.mjs';
const [sc,size,tag]=process.argv.slice(2);const [W,H]=size.split('x').map(Number);
const p=await open([W,H]);await p.go(`http://127.0.0.1:8874/?scenario=${sc}&warm=60`);await p.sleep(10000);
await p.js(fs.readFileSync('collect.js','utf8'));
const one=async name=>{const r=await p.js('window.__k4.collect([])');fs.writeFileSync(`logs/${tag}_${name}.json`,JSON.stringify(r));
  console.log(`${tag} ${name} at ${r.at}: page ${r.docW}x${r.docH} px · first screen ${r.count.first.w} words ${r.count.first.n} numbers · whole page ${r.count.all.w} words ${r.count.all.n} numbers · under 12 px ${r.small.length} · contrast under 4.5 ${r.lowc.length} · cut ${r.cut.length}`);return r;};
await p.pic(`pics/${tag}_first.png`);await one('asloaded');
const n=await p.js('window.__k4.openFolds(true)');await p.sleep(1200);await p.js('window.__k4.sweep()');console.log('opened',n,'folds of the old page');await one('allopen');
p.close();process.exit(0);
