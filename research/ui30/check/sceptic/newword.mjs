// What the owner reads: the new page's printed total, its nine whole points and its steadied word against the calculator, second by second.
//   node newword.mjs TAPE FROM TO [step]
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {feed,clock,hms,ROOT} from './feed.mjs';import {expected} from '../oracle.mjs';
const [name,a,b,step='1']=process.argv.slice(2),require=createRequire(import.meta.url);global.window=globalThis;for(const n of ['book-names','panel-state','insight-levels','insight-stocks','insight-flows','insight-model'])require(path.join(ROOT,'apex/static',n+'.js'));const E=window.ApexEvidence;
const secs=new Map();for(const r of JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')).secs)secs.set(Math.floor(r[0])+'|'+r[1],r);
const LEAN={'no lean':0,'slight lean up':.2,'slight lean down':-.2,'clear lean up':.6,'clear lean down':-.6},bad={},ex={},miss=(k,...x)=>{bad[k]=(bad[k]||0)+1;if((ex[k]||=[]).length<4)ex[k].push(x.join(' '));};
let mem=null,keep=null,n=0,paused=0,changes=0,last=null,cross=0;const words={};
for(const {t,s,files} of feed(name,hms(a),hms(b))){
  if(t%1||Math.floor(t)%+step)continue;const p=s.pos,o=p&&(secs.get(Math.floor(t)+'|'+p.key)||secs.get(Math.floor(t)-1+'|'+p.key)),lab=files.forecast_lab&&structuredClone(files.forecast_lab),way=lab?.plain?.rows?.[0]?.text,hit=Object.keys(LEAN).find(k=>way?.toLowerCase().includes(k));
  if(lab)lab.path=hit===undefined?[]:[{h:60,mu:9*-Math.sign(LEAN[hit]),sd:1},{h:120,mu:LEAN[hit]*3,sd:3}];const net=o?.[4][0],coverage=o?.[4][1],six=o&&net!=null?{net,coverage,at:t,strike:p.strike,side:p.rr}:undefined,e=expected(s,{...files,forecast_lab:lab,six},t*1000,mem),f=e.fields;mem=e.memory;
  if(!p){keep=null;continue;}if(f.total.state!=='LIVE'){paused++;continue;}n++;
  const mine=v=>v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.001?v:null,c=E.callTotal(s,{side:p.rr,strike:p.strike,net,coverage},{side:files.side_watch,hold:files.premium_hold,agree:mine(files.agree),card:mine(files.trade_card),lab});
  const sh=E.callShares(c),w=E.steadyWord(keep,p.key+p.t_in,t,c);keep=w.keep;
  if(Math.abs(c.total-f.total.value)>1e-6)miss('total',clock(t),c.total,f.total.value);if(sh.total!==f.printed.value)miss('printed',clock(t),c.total,sh.total,f.printed.value);
  for(const r of e.rows)if((sh.by[r.id]??null)!==(r.points??null))miss('points',clock(t),r.id,sh.by[r.id],r.points);
  if(w.call.badge!==f.word.value)miss('word',clock(t),c.total.toFixed(2),w.call.badge,f.word.value);const note=w.call.crossing==null?null:w.call.crossing>0?'+20':'20';if((note===null)!==(f.note.value===null)||note&&!f.note.value.includes(note))miss('at the line',clock(t),c.total.toFixed(2),w.call.crossing,f.note.value);if(note)cross++;
  words[w.call.badge]=(words[w.call.badge]||0)+1;if(last!==w.call.badge){changes++;last=w.call.badge;}
}
console.log(name,a,b,'held seconds',n,'paused',paused,'words',JSON.stringify(words),'changes',changes,'at a line',cross,'different',JSON.stringify(bad));for(const k in ex)console.log('  ',k,'\n     '+ex[k].join('\n     '));
