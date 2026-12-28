// The trade of 24 Dec 09:28:57 (25500 put) with the REAL price of its call, which was never one of the eight: everything else identical, and what the card would have printed.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url'; import A from 'node:assert/strict';
import {Day} from '../11_work/day.mjs'; import {at,ist} from '../11_work/lib.mjs'; import {card} from './card_line.mjs';
const HERE=path.dirname(fileURLToPath(import.meta.url)),R=JSON.parse(fs.readFileSync(path.join(HERE,'opp_25500CE.json'),'utf8')),day='2026-12-24';
const load=f=>{const w={niftyBreadth:[],ApexSwitches:{}};new Function('window',fs.readFileSync(path.join(HERE,f),'utf8'))(w);return w;};
const lines=[];
const D=new Day('24'),old=load('orig/insight-levels.js'),now=load('after/apex/static/insight-levels.js'),t0=at(day,'09:03:57'),tin=at(day,'09:28:57'),t1=at(day,'09:45:54');let i=0,n=0,held=0,opp=0,both=0,tst=0,first=null,firstT=null,next=tin,len=0;
for(const [,t,race,halted,guard,key] of D.PUB){
  if(t<t0-1500||t>t1||guard)continue; const x=D.state(t,race,key); if(!x)continue; const m=x.pack[0]?.anchors?.marks; while(i+1<R.length&&R[i+1][0]<=t-.1)i++;
  if(m){for(const k of D.row.keys()){if(!/\|(CE|PE)$/.test(k)||m[k])continue;const q=D.price(k,t);if(q&&q[2]<=4&&q[1]>=D.open)m[k]=[q[0],Math.min(q[1],x.pack[0].made)];}
    const r=R[i];if(r&&r[0]<=t&&r[1]>0&&t-r[0]<=5&&t-Math.min(r[2],r[0])<=5)m['25500|CE']=[r[1],Math.min(r[2],r[0],x.pack[0].made)];}
  const s=x.s;if(t>=tin)s.pos={key:'k',strike:25500,rr:'PE',expiry:'2026-12-29',t_in:tin,qty:65};
  old.niftyBreadth=now.niftyBreadth=x.pack;const p=old.ApexLevels(s,'PE',{brief:true}).structure,q=now.ApexLevels(s,'PE',{brief:true}).structure;const {facts,...rest}=q,{pair,...f}=facts||{};A.deepEqual({...rest,...(facts?{facts:f}:{})},p,'at '+ist(t));n++;
  if(!s.pos)continue;held++;const o=pair.other;if(o.price)opp++;if(o.above&&o.below){both++;first??=t-tin;}if([o.above,o.below,o.heldAbove,o.heldBelow].some(v=>v?.tested)){tst++;firstT??=t-tin;}
  const line=card(pair);lines.push(line);len=Math.max(len,line.length);if(t>=next){console.log(ist(t).slice(11,19),line);next+=120;}
}
console.log('publications',n,'all identical but the pair · held',held,'· call price there',opp,'· levels on both sides',both,'from second',first&&Math.round(first),'· one that was tested',tst,'from second',firstT&&Math.round(firstT),'· longest line',len,'letters');
fs.writeFileSync(path.join(HERE,'lines_opp.txt'),lines.join('\n'));
