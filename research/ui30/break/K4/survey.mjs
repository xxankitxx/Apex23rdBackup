// K4: one scenario at one window size. Folds closed; then every fold opened alone (as the owner does), with and without its inner folds; then all open for the measurements.
// node survey.mjs --scenario held_win --size 1366x768 --tag held1366 [--wait 12] [--extra "&at=10:20:00"] [--no-fold-pics] [--only closed|folds] [--folds fold-trade,fold-ind]
import fs from 'node:fs';import {open} from './cdp.mjs';import {ROWS} from './rows.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},has=k=>process.argv.includes('--'+k);
const [W,H]=arg('size','1366x768').split('x').map(Number),tag=arg('tag','run'),port=arg('port','8874');
const url=arg('url',`http://127.0.0.1:${port}/?scenario=${arg('scenario','held_win')}${arg('extra','')}`);
const p=await open([W,H]);const t0=Date.now(),el=()=>Math.round((Date.now()-t0)/1000)+'s';
await p.go(url,{keep:has('keep')});await p.sleep(Number(arg('wait','12'))*1000);
await p.js(fs.readFileSync('collect.js','utf8'));
const R=JSON.stringify(ROWS);
const collect=async name=>{const r=await p.js(`window.__k4.collect(${R})`);fs.writeFileSync(`logs/${tag}_${name}.json`,JSON.stringify(r));
  console.log(`[${el()}] ${tag} ${name} at ${r.at}: page ${r.docW}x${r.docH}, texts ${r.texts}, first screen ${r.count.first.w} words ${r.count.first.n} numbers, page ${r.count.all.w} words ${r.count.all.n} numbers; under 12 px ${r.small.length}, contrast under 4.5 ${r.lowc.length}, cut ${r.cut.length}, off screen ${r.off.length}, overlaps ${r.overlaps.length}, long ${r.long.length}; rows shown ${r.rows.filter(x=>x.shown).length}, in page ${r.rows.filter(x=>x.n).length}, not in page ${r.rows.filter(x=>!x.n).map(x=>x.no).join(',')}`);return r;};
const strip=async(name,top,h)=>{let i=0;for(let y=top;y<top+h;y+=950,i++)await p.pic(`pics/${tag}_${name}_${i}.png`,[0,y,W,Math.min(950,top+h-y)]);return i;};
const only=arg('only','');
await p.pic(`pics/${tag}_first.png`);
const c0=await collect('closed');await strip('closed',0,c0.docH);
if(only!=='closed'){
  const ids=arg('folds')?arg('folds').split(','):await p.js('window.__k4.folds()');const index=[];
  if(!has('no-fold-pics'))for(const id of ids){const k=id.replace('fold-','');
    const a=await p.js(`window.__k4.foldOpen(${JSON.stringify(id)},false)`);const na=await strip('f_'+k+'_a',a.top,a.h);
    const b=await p.js(`window.__k4.foldOpen(${JSON.stringify(id)},true)`);const nb=b.n?await strip('f_'+k+'_b',b.top,b.h):0;
    await p.js(`window.__k4.foldClose(${JSON.stringify(id)})`);index.push({id,title:a.title,h:a.h,pics_a:na,inner:b.n,h_inner:b.h,pics_b:nb});console.log(`[${el()}]   ${id}: ${a.h} px, ${na} pictures; ${b.n} inner folds, ${b.h} px, ${nb} pictures · ${a.title}`);}
  fs.writeFileSync(`logs/${tag}_folds.json`,JSON.stringify(index,null,1));
  if(only!=='folds'){
    console.log('  opened folds:',await p.js('window.__k4.openFolds(false)'));await p.sleep(1200);await p.js('window.__k4.sweep()');
    await collect('open1');
    console.log('  opened inner folds:',await p.js('window.__k4.openFolds(true)'));await p.sleep(1200);await p.js('window.__k4.sweep()');
    const a=await collect('openall');const ta=Date.now();
    await p.sleep(Math.max(0,ta+30000-Date.now()));const b=await collect('openall2');
    const same=[],closed=[];for(const x of a.rows){const y=b.rows.find(z=>z.no===x.no);if(x.shown&&y&&y.shown&&x.vis===y.vis&&/\d/.test(x.vis||''))same.push(x.no);}
    for(const d of a.details){const e=b.details.find(z=>z.id===d.id);if(d.open&&e&&!e.open)closed.push(d.id);}
    console.log('  rows with figures that did not change in 30 s:',same.join(','));console.log('  inner folds that closed by themselves in 30 s:',closed.join(',')||'none');
  }
}
if(p.errors.length)console.log('page errors:',[...new Set(p.errors)].slice(0,10));
console.log('took',el());p.close();process.exit(0);
