// Two checks of the picture's numbers on recorded data. node measure.mjs
// A. "if sold at that wall": said rupees against the rupees the recorded bid really gave at the first second the future was there (24 Dec, the account's four trades).
// B. "reached? ten min": said against seen, for the walls the picture shows (mornings of 23 and 24 Dec, looks 60 s apart).
// Fixed before looking: looks every 15 s in A and 60 s in B; reached = the future traded at the wall's price or beyond within 600 s; no other choice was tried.
import fs from 'node:fs';import {createRequire} from 'node:module';
import {file,hms,sod,usual,walk,levelsAt,tradeOf} from './frames.mjs';import {second,ist} from './second.mjs';
const L=createRequire(import.meta.url)('./level-scene.js'),J=JSON.parse(fs.readFileSync('bids24.json','utf8'));
const fees=(n,value,buy,slice)=>1.18*(20*Math.ceil(n/slice)+value*.0003563)+value*(buy?.00003:.0015);
const q=(a,p)=>{const b=[...a].sort((x,y)=>x-y);return b.length?b[Math.min(b.length-1,Math.floor(p*b.length))]:NaN;};
const clock=T=>new Date(T*1000).toISOString().slice(11,19);
const o=file('on'),end=hms('12:45:00'),kept=[],px=new Array(86400).fill(null);
walk(o,end,(d,row,T,k)=>{kept[Math.floor(T)]=k;});
const tick=o.secs.map(r=>[sod(r[0]),r[1]]);
const first=(T,at,dir,span)=>{for(const [t,p] of tick){if(t<=T)continue;if(t>T+span)return null;if((p-at)*dir>=0)return t;}return null;};
const bid=(k,T)=>{for(let i=0;i<4;i++){const b=J.keys[k]?.[Math.floor(T)+i-32400-900];if(b)return b;}return null;};
// the per-second bids are the same series as the tape's quote
const rows=[];let same=0,seen=0;
for(const [tape,a,b] of [['apex','09:28:57','09:45:54'],['orb','10:00:13','10:26:48'],['loss','11:06:54','11:10:50'],['ce','11:45:59','12:15:59']]){
  for(let T=hms(a)+15;T<hms(b);T+=15){const x=second(tape,clock(T)),t=x&&x.s.pos?tradeOf(x):null;if(!t||t.net===null||t.delta===null)continue;
    const key=t.strike+'|'+t.side,rec=bid(key,T);if(rec){seen++;if(Math.abs(rec-t.bid)<=.35)same++;}
    let k=null;for(let i=T;i>T-30&&!k;i--)k=kept[i];if(!k)continue;const row=o.secs.findLast(r=>sod(r[0])<=T);
    const price=x.s.fut_ltp??row[1],r=L.prepare({price,age:0,now:T,usual,levels:levelsAt(o,row),trade:t},k,null).data;
    for(const side of ['below','above']){const w=r[side];if(!w||r.trade[side]===null||r.trade.sooner[side]||w.touch)continue;const dir=side==='above'?1:-1,pts=(w.at-price)*dir;if(pts<=0)continue;
      const hit=first(T,w.at,dir,600);if(hit===null){rows.push({tape,T,side,pts,said:r.trade[side],real:null});continue;}
      const B=bid(key,hit);if(!B)continue;const v=B*t.units,real=v-fees(t.units,v,false,x.s.slice_limit)-(t.paid*t.units+x.s.pos.buy_fee);
      rows.push({tape,T,side,pts,wait:hit-T,said:r.trade[side],real,now:t.net,good:(dir>0)===(t.side==='CE'),value:t.bid*t.units});}}}
console.log('A. bids equal the tape quote within 0.35 on',same,'of',seen);
fs.writeFileSync('measure_a.json',JSON.stringify(rows));
const R=rows.filter(r=>r.real!==null);console.log('looks',rows.length,'reached in ten minutes',R.length,'separate walls',new Set(R.map(r=>r.tape+r.side+Math.round(r.said/500))).size);
const line=(n,s)=>{const e=s.map(r=>r.real-r.said);console.log(n.padEnd(26),'n',String(s.length).padStart(4),'| real minus said: middle',Math.round(q(e,.5)),'from',Math.round(q(e,.1)),'to',Math.round(q(e,.9)),'| size, middle',Math.round(q(e.map(Math.abs),.5)),'nine in ten under',Math.round(q(e.map(Math.abs),.9)),'| share of the move the picture gets right',s.length?(1-q(e.map((x,i)=>Math.abs(x)/Math.max(500,Math.abs(s[i].real-s[i].now))),.5)).toFixed(2):'');};
line('all',R);for(const t of ['apex','orb','loss','ce'])line(t,R.filter(r=>r.tape===t));line('0 to 10 points',R.filter(r=>r.pts<10));line('10 to 20',R.filter(r=>r.pts>=10&&r.pts<20));line('20 to 40',R.filter(r=>r.pts>=20&&r.pts<=40));line('over 40',R.filter(r=>r.pts>40));
line('within two minutes',R.filter(r=>r.wait<=120));line('two to ten minutes',R.filter(r=>r.wait>120));line('the good way',R.filter(r=>r.good));line('the bad way',R.filter(r=>!r.good));
const wrong=R.filter(r=>Math.sign(r.real)!==Math.sign(r.said));console.log('wrong sign (profit against loss)',wrong.length,'of',R.length,'| of those said within Rs 2,000 of zero',wrong.filter(r=>Math.abs(r.said)<2000).length);

const m=R.filter(r=>Math.abs(r.said-r.now)>500),k=m.reduce((x,r)=>x+(r.real-r.now)*(r.said-r.now),0)/m.reduce((x,r)=>x+(r.said-r.now)**2,0);console.log('real move of the money for each rupee said:',k.toFixed(2),'| error as a share of the position, middle',(100*q(R.map(r=>Math.abs(r.real-r.said)/r.value),.5)).toFixed(1)+'%');
// B. the chance, on the future, for the walls shown
const C=createRequire(import.meta.url)('../17_work/chance_reached.js');
for(const d of ['24','23']){const M=JSON.parse(fs.readFileSync('minutes.json','utf8')).days['2026-12-'+d],o=d==='24'?file('on'):JSON.parse((await import('node:zlib')).gunzipSync(fs.readFileSync('lv23_on.json.gz')));
  const tk=o.secs.map(r=>[sod(r[0]),r[1]]),out=[];let kept=null,next=hms('09:20:00');
  for(const row of o.secs){const T=sod(row[0]),r=L.prepare({price:row[1],age:0,now:T,usual:M.usual20,levels:levelsAt(o,row),trade:null},kept,null);kept=r.kept;if(T<next||T>hms('12:35:00'))continue;next=T+60;
    const n=Math.floor((T-33300)/60),mm=C.averageMinuteMove(M.minute.slice(Math.max(0,n-31),n).filter(x=>x!==null));if(mm===null)continue;
    for(const side of ['below','above']){const w=r.data[side];if(!w||w.touch)continue;const dir=side==='above'?1:-1,pts=(w.at-row[1])*dir;if(pts<=0)continue;let hit=0;for(const [t,p] of tk){if(t<=T)continue;if(t>T+600)break;if((p-w.at)*dir>=0){hit=1;break;}}
      out.push({said:C.chanceReached(pts,mm,10,M.usual20),hit,pts,side,t:T});}}
  const mean=(a,f)=>a.reduce((x,r)=>x+f(r),0)/a.length,show=(n,a)=>a.length&&console.log(' ',n.padEnd(12),'n',String(a.length).padStart(3),'said',mean(a,r=>r.said).toFixed(0),'seen',mean(a,r=>100*r.hit).toFixed(0));
  console.log('B. 2026-12-'+d,'usual minute',M.usual20?.toFixed(2));show('all',out);show('below',out.filter(r=>r.side==='below'));show('above',out.filter(r=>r.side==='above'));for(const [a,b] of [[0,20],[20,40],[40,60],[60,80],[80,101]])show(a+' to '+b,out.filter(r=>r.said>=a&&r.said<b));
}
