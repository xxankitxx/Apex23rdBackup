// Where my next level is not the recorded one: which source is it? First hour and a half only.
import {Day} from './day.mjs'; import {load,at} from './lib.mjs';
const dd=process.argv[2],from=process.argv[3]||'09:15:00',to=process.argv[4]||'09:45:00',D=new Day(dd); const c=new Map(); let same=0,diff=0; const ex=[]; const atm=[0,0,0];
D.play(()=>load('orig/insight-levels.js'),(r,s,page,t,ev)=>{
  if(!r)return;const v=ev?.[13];if(!v||ev[8])return; if(!ev[10]){atm[0]++;atm[1]+=ev[11][0]===Math.round(s.fut_ltp/50)*50;atm[2]+=ev[11][0]===s.atm;}
  const f=r.facts?.record||{};if(!Number.isFinite(f.watch_s)||!Number.isFinite(v.watch_s))return;
  if(f.room_level===v.room_level||Math.abs(f.room_level-v.room_level)<=.5){same++;return;}diff++;
  const d=page.desk('FUT'),z=d.zones.map(z=>z.p.toFixed(1)+' '+[...z.src.keys()].join('+')),mine=d.zones.find(z=>z.p===f.room_level);
  const k=[...(mine?.src.keys()||['?'])][0].replace(/\d+/,'');c.set(k,(c.get(k)||0)+1);
  if(ex.length<14&&diff%23===1)ex.push(s.now.slice(11)+' fut '+s.fut_ltp+' recorded next '+v.room_level+' ('+v.candidates+') mine '+f.room_level+' ('+f.candidates+') side '+ev[11][1]+' watch '+v.watch_s+'\n      '+z.join(' | '));
},{to:at(D.day,to)});
console.log(dd,'same',same,'other',diff,[...c]);console.log('atm: rows',atm[0],'= rounded future',atm[1],'= rounded Nifty',atm[2]);console.log(ex.join('\n'));
