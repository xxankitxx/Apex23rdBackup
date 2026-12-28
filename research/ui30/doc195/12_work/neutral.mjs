// Is "show only" really show only? The whole level row on recorded seconds of 23/24 December with the trades really held, before and after the
// change: everything but the new pair must be identical. Also: what the pair showed, and the time one update costs.
//   node neutral.mjs 24 09:28:00 09:47:00 25500 PE [far]      far = hold a strike 3 away from the real one, so that it stands outside
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url'; import A from 'node:assert/strict';
import {Day} from '../11_work/day.mjs'; import {at,ist} from '../11_work/lib.mjs'; import {card} from './card_line.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)),[,,dd,from,to,K,rr,buy]=process.argv, day='2026-12-'+dd;
const load=f=>{const w={niftyBreadth:[],ApexSwitches:{}};new Function('window',fs.readFileSync(path.join(HERE,f),'utf8'))(w);return w;};
const D=new Day(dd),old=load('orig/insight-levels.js'),now=load('after/apex/static/insight-levels.js'),strike=+K,t0=at(day,from),t1=at(day,to),tin=at(day,buy||from);
const lines=[];let n=0,shown={own:0,ownTested:0,opp:0,oppTested:0,oppOut:0,ownOut:0,ownBoth:0,oppBoth:0},today=0,ta=0,tb=0,held=0,ex=null,maxAge=0;
// the packet carries every option that traded within 4 seconds, as the real one does
const extra=(x,t)=>{const m=x.pack[0]?.anchors?.marks;if(m)for(const k of D.row.keys()){if(!/\|(CE|PE)$/.test(k)||m[k])continue;const q=D.price(k,t);if(q&&q[2]<=4&&q[1]>=D.open)m[k]=[q[0],Math.min(q[1],x.pack[0].made)];}};
for(const [i,t,race,halted,guard,key] of D.PUB){
  if(t<t0-1500||t>t1||guard)continue; const x=D.state(t,race,key); if(!x)continue; extra(x,t); const s=x.s; if(t>=tin)s.pos={key:'k',strike,rr,expiry:'2026-12-29',t_in:tin,qty:65};
  old.niftyBreadth=now.niftyBreadth=x.pack; const a=performance.now(),p=old.ApexLevels(s,rr,{brief:true}).structure,b=performance.now(),q=now.ApexLevels(s,rr,{brief:true}).structure,c=performance.now(); ta+=b-a;tb+=c-b;
  const {facts,...rest}=q,{pair,...f}=facts||{}; A.deepEqual({...rest,...(facts?{facts:f}:{})},p,'at '+ist(t)); n++;
  if(!s.pos)continue; held++; if(pair)lines.push(card(pair)); if(!pair)throw Error('no pair at '+ist(t)); const g=q=>q.above&&q.below, tst=q=>[q.above,q.below,q.heldAbove,q.heldBelow].some(v=>v?.tested);
  if(g(pair.own))shown.ownBoth++;if(g(pair.other))shown.oppBoth++;if(tst(pair.own))shown.ownTested++;if(tst(pair.other))shown.oppTested++;if(pair.own.price)shown.own++;if(pair.other.price)shown.opp++;maxAge=Math.max(maxAge,pair.own.age??0,pair.other.age??0);
  if(p.facts?.tables?.some(x=>x.rows.some(y=>/unscored/.test(y[0]))))shown.ownOut++;if(!p.reactions?.[strike+'|'+(rr==='CE'?'PE':'CE')])shown.oppOut++;if(held===Math.min(300,held)&&held%150===0)ex=[ist(t),pair];
}
console.log(dd,from,to,K,rr,'publications compared',n,'all identical but the pair · held',held,JSON.stringify(shown),'oldest price',maxAge,'s · time of the whole call: before',(ta/n).toFixed(2),'ms, after',(tb/n).toFixed(2),'ms');console.log(JSON.stringify(ex));

fs.writeFileSync(path.join(HERE,`lines_${dd}_${from.replaceAll(':','')}_${K}${rr}.txt`),lines.join('\n'));
