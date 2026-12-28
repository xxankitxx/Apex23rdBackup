// Five real publications. Every field of the publication, the position, the last trade and the side files is removed, emptied or spoiled in turn. The calculator must not stop, print NaN, or change its money.
import fs from 'node:fs';import {feed,hms,clock} from './feed.mjs';import {expected} from '../oracle.mjs';
const secs=new Map();for(const r of JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')).secs)secs.set(Math.floor(r[0])+'|'+r[1],r);
const cases=[['held put, floor locked','orb','10:24:30'],['held call','ce','12:05:30'],['sold','orb','10:26:49'],['flat','apex','09:28:01'],['just bought','loss','11:06:55']];
const ugly=(v,p,out)=>{if(typeof v==='number'&&!Number.isFinite(v))out.push(p+'='+v);else if(typeof v==='string'&&/\bNaN\b|undefined|\[object|\bnull\b|Infinity/.test(v))out.push(p+'='+v.slice(0,70));else if(v&&typeof v==='object')for(const k in v)ugly(v[k],p+'.'+k,out);};
const SPOIL=[['gone',undefined],['null',null],['text','x'],['NaN',NaN],['zero',0],['minus',-7]];let runs=0;
for(const [label,tape,at] of cases){
  let r=null;for(const y of feed(tape,hms(at),hms(at)+.01))r=y;const {t,s,files}=r,p=s.pos,o=p&&secs.get(Math.floor(t)+'|'+p.key),F={...files,selected:p?undefined:{strike:s.atm,side:'CE'},six:p&&o?{net:o[4][0],coverage:o[4][1],at:t,strike:p.strike,side:p.rr}:[{net:13,coverage:71,at:t,strike:s.atm,side:'CE'}]};
  const base=expected(s,F,t*1000,null),stop={},bad={},moved={};let o0=[];ugly(base,'',o0);console.log(label,tape,at,base.status,'net',base.fields.netRs.value,'total',base.fields.total.value,'ugly in the plain run:',o0.length,o0.slice(0,4));
  const run=(name,S,Fx)=>{runs++;let e;try{e=expected(S,Fx,t*1000,null);}catch(x){(stop[name.replace(/ .*/,'')]||=[]).push(name.split(' ')[1]+': '+x.message.slice(0,90));return;}
    const u=[];ugly({fields:Object.fromEntries(Object.entries(e.fields).map(([k,v])=>[k,v.value])),rows:e.rows.map(z=>[z.value,z.points]),trade:e.trade,insights:e.insights},'',u);if(u.length)(bad[name.replace(/ .*/,'')]||=[]).push(name.split(' ')[1]+': '+u.slice(0,2).join(', '));
    if(base.status==='held'&&e.status==='held'&&base.fields.netRs.value!==e.fields.netRs.value&&e.fields.netRs.value!==null)(moved[name.replace(/ .*/,'')]||=[]).push(name.split(' ')[1]+' '+Math.round(e.fields.netRs.value));};
  const each=(prefix,obj,put)=>{for(const k of Object.keys(obj||{}))for(const [w,v] of SPOIL){const c={...obj};if(v===undefined)delete c[k];else c[k]=v;const [S,Fx]=put(c);run(`${prefix}.${k} ${w}`,S,Fx);}};
  each('s',s,c=>[c,F]);if(p)each('pos',p,c=>[{...s,pos:c},F]);if(s.trades?.[0])each('trade',s.trades[0],c=>[{...s,trades:[c,...s.trades.slice(1)]},F]);
  each('files',F,c=>[s,c]);for(const n of ['agree','trade_card','side_watch','premium_hold','forecast_lab'])if(F[n])each(n,F[n],c=>[s,{...F,[n]:c}]);
  if(s.voice)each('voice',s.voice,c=>[{...s,voice:c},F]);if(s.forecast)each('forecast',s.forecast,c=>[{...s,forecast:c},F]);if(s.book)each('book',s.book,c=>[{...s,book:c},F]);
  const h=s.heroes?.findIndex(z=>p&&z.strike===p.strike&&z.rr===p.rr);if(h>=0)each('hero',s.heroes[h],c=>[{...s,heroes:s.heroes.map((z,i)=>i===h?c:z)},F]);
  for(const [n,x] of [['STOPS',stop],['UGLY',bad],['MONEY MOVED',moved]]){const k=Object.keys(x);console.log('  ',n,k.length,k.slice(0,40).map(z=>z+' ('+[...new Set(x[z])].slice(0,2).join(' | ')+')').join('\n        '));}
}
console.log(runs,'spoiled publications');
