'use strict';
// doc 194: the sold line: money after charges, contract, reason, minutes, how it was priced, at most 12 words. The book's name
// stands on its own line under it (complete name: owner, 25 Dec).
//   node tests/sold_receipt_25dec.cjs [--app OTHER/app.js]
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const root=path.join(__dirname,'..'),i=process.argv.indexOf('--app');
const app=i>0?path.resolve(process.argv[i+1]):path.join(root,'apex/static/app.js');
// reuse the page harness of tests/ideas184_accounts.cjs
const js=fs.readFileSync(path.join(root,'tests/ideas184_accounts.cjs'),'utf8');
const head=js.slice(0,js.indexOf('// the test\'s own money formatter'));
process.argv=['node','x','--app',app];
const {page}=new Function('require','__dirname','process',head+';return {page}')(require,path.join(root,'tests'),process);
const csv=f=>{const L=fs.readFileSync(f,'utf8').trim().split(/\r?\n/),split=l=>[...l.matchAll(/("([^"]*)"|[^,]*)(,|$)/g)].map(m=>m[2]??m[1]);const h=split(L[0]);
  return L.slice(1).map(l=>{const v=split(l),o={};h.forEach((k,n)=>{const x=v[n];o[k]=x===''||x===undefined?null:/^-?[\d.]+$/.test(x)?+x:x==='True'?true:x==='False'?false:x});o.true_fill=true;return o})};
const src={'09:24:01':'noise_brk','09:33:48':'apex_edge','10:22:22':'spot_orb45','14:16:55':'spot_orb45','09:28:57':'apex_edge','10:00:13':'spot_orb45','11:06:54':'apex_edge','11:45:59':'apex_edge'};
let bad=0,n=0;
function show(t){const ui=page(),s={pos:null,trades:[t],book:{name:'conductor',trades:1,wins:1,losses:0,capital:100000,acct:{day_rs:t.net_rs,wins:1,losses:0,legs:{}}},lot_size:65,conductor:{}};
  ui.lot(65);ui.set(s);ui.prev(true);ui.renderPos(s,0);
  const first=ui.el('pos').innerHTML.split('<details')[0].replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
  const line=ui.el('pos').innerHTML.split('<div class="sold-book">')[0].replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim();
  return {first,words:line.split(' ').filter(w=>/[\p{L}\p{N}]/u.test(w)).length}}
function check(name,t,...must){n++;const o=show(t);console.log(String(o.words).padStart(3),o.first);
  try{assert(o.words<=12,'words '+o.words);for(const m of must)assert(o.first.includes(m),'missing '+m)}catch(e){bad++;console.log('   FAIL',name,e.message.split('\n')[0])}}
const NAME={noise_brk:'Breakout',apex_edge:'Pullback',spot_orb45:'Opening range'};
for(const d of ['23','24'])for(const t of csv(path.join(root,`data/paper/trades_2026-12-${d}.csv`))){t.src=src[t.time_in];
  check(t.time_in,t,NAME[t.src],t.rr==='PE'?'PUT':'CALL',t.fill_in==='sweep'&&t.fill_out==='sweep'?'full-size prices':'best-price estimate')}
const t=csv(path.join(root,'data/paper/trades_2026-12-24.csv'))[0];
check('unpriced leg',{...t,src:'apex_edge',fill_out:'ltp'},'unpriced');
check('unknown result',{...t,src:'apex_edge',net_rs:null},'—');
check('unknown basis',{...t,src:'apex_edge',fill_out:null},'basis unknown');
check('unknown book and reason',{...t,src:'zz',reason:'ODD THING'},'zz','exit rule');
console.log(bad?`${bad} of ${n} FAIL`:`${n} pass`);process.exit(bad?1:0);
