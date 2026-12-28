// My own run of the page's real level file over every look of a recorded day. node d1_day.mjs <SP> <mirror> <23|24> <off|on> <old|new pause rule> [step seconds slower clock]
// Prints: restarts of the watch, share of looks with a tested level, points, how often the closed row (drawn by the page's own card loop) changes, and a hash of every
// word and number the row holds except the closed-row words, to compare two versions of the file.
import fs from 'node:fs';import zlib from 'node:zlib';import {createHash} from 'node:crypto';
const [,,SP,M,dd,sw,rule,slow]=process.argv, dir=`${SP}/m_${M}/apex/static/`, read=f=>fs.readFileSync(dir+f,'utf8').replace(/\r\n/g,'\n'), D=JSON.parse(zlib.gunzipSync(fs.readFileSync(`${SP}/looks_${dd}.json.gz`)));
const model=read('insight-model.js'), code=read('insight-levels.js'), page=read('insights.js'), skew=+(slow||0);
function world(){const w={niftyBreadth:[]};new Function('window',model)(w);w.ApexSwitches={...w.ApexSwitches,LEVEL_HISTORY_REPAIR:sw==='on'};new Function('window',code)(w);if(process.env.HEARD)w.ApexLevels.heard=x=>{const k=x.chart+' '+x.kind+' '+x.why;told[k]=(told[k]||0)+1;};return w;}
const told={}, a=page.indexOf('    cards.forEach((c,i)=>{'), b=page.indexOf('\n    });\n',a)+9, loop=new Function('cards','a','text','sig','tone','number','awaiting','figure','set','detail',page.slice(a,b));
const draw=(r,m)=>{const n={},el=k=>n[k]??={textContent:'',className:''};loop([{open:false,querySelector:q=>q==='.ins-fig'?null:el(q)}],{rows:[r]},(t,x)=>{t.textContent=x;},m.sig,v=>v>0?'plus':v<0?'minus':'quiet',x=>Number.isFinite(x)?Number(x.toFixed(1)):'—',()=>'waiting',()=>'',()=>{},()=>{});return n.b.textContent+' | '+n.small.textContent+' | '+n.b.className;};
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
let w=world(),worker=null,seen=0,key='',c={looks:0,price:0,tested:0,both:0,restart:0,long:0},prev=null,H=createHash('sha1'),row=null,rowAt=0,ch={all:0,held:0,pairs:0,heldPairs:0},pts=[],aged=0,old515=0,age15=0,T0=Date.now(),lastSec=0;
const part=process.env.PART, mid=D[Math.floor(D.length/2)][0], DD=!part?D:part==="am"?D.filter(x=>x[0]<mid):D.filter(x=>x[0]>=mid);
const from=+(process.env.FROM||0), to=+(process.env.TO||1e9), UU=DD.slice(from,to);
for(const [t0,rc,race,halted,guard,k0,ltt,px,hi,lo,pc,ttq,side0,sigma,wk] of UU){
  if(wk!==worker){if(worker!==null)w=world();worker=wk;seen=0;key='';prev=null;}
  if(guard||halted&&rule==='old'){if(seen)w.ApexLevels.interrupt('paused');seen=0;key='';continue;}
  const k=k0.join('/');if(seen&&t0-seen>4.5)w.ApexLevels.interrupt('gap');else if(key&&k!==key)w.ApexLevels.interrupt('stream');key=k;seen=t0;
  const t=t0-skew, ta=t-ltt, qa=t0-rc, open=Math.floor((t0+19800)/86400)*86400-19800+33300;
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:k0[0],blackout:{on:false,gaps_today:k0[1]},health:{lag_s:.2},eq:[],fo_close:'15:45',domino:{sigma15:sigma??undefined},atm:Math.round(px/50)*50,
    fut:px,fut_ltp:px,fut_hi:hi||undefined,fut_lo:lo||undefined,fut_prev:pc,fut_book:{ttq},fut_age:race?null:Math.max(0,qa),fut_trade_stamp_s:ltt,fut_trade_age_s:ta<0||ltt<open?null:+ta.toFixed(3)};
  const side=side0||'CE', x=w.ApexLevels(s,side,{}).structure, r=w.ApexEvidence.assess({structure:x},false,true).rows[4], v=x.facts?.record||{};
  const {face,...rest}=x; if(!process.env.NOHASH)H.update(JSON.stringify(rest).replace(/score weight/g,'strength').replace(/Score weight/g,'Strength')); c.looks++;
  if(Number.isFinite(v.watch_s)){c.price++;if(prev&&(v.gaps>prev[0]||v.watch_s<prev[1]-1))c.restart++;prev=[v.gaps,v.watch_s];c.long+=v.watch_s>=30;c.tested+=!!(v.sup_level||v.res_level);c.both+=!!(v.sup_level&&v.res_level);}
  if(face!==undefined&&ta>=5&&ta<15&&face&&!/old/.test(face))old515++; if(face&&/old/.test(face))age15++;
  pts.push(Math.abs(r.points||0));
  const sec=Math.floor(t0);if(sec!==lastSec){const txt=draw(r,w.ApexEvidence);if(row!==null&&sec-lastSec===1){ch.pairs++;ch.all+=txt!==row[0];if(side0&&row[1]===side0){ch.heldPairs++;ch.held+=txt!==row[0];}}row=[txt,side0];lastSec=sec;}
}
pts.sort((p,q)=>p-q);const pc=(n,d)=>(100*n/d).toFixed(1)+' %';
console.log(M,dd,part||"",sw,rule,slow||'','| looks',c.looks,'restarts',c.restart,'| of readings: tested',pc(c.tested,c.price),'both',pc(c.both,c.price),'watch 30 s+',pc(c.long,c.price),'| points middle, 95th, most',[.5,.95,1].map(q=>pts[Math.min(pts.length-1,Math.floor(q*pts.length))].toFixed(2)).join(' '),
 '| closed row changes an hour, all day',Math.round(3600*ch.all/ch.pairs),'held',Math.round(3600*ch.held/ch.heldPairs),'| map 5-15 s without a trade and no age',old515,'with age',age15,'| hash',H.digest('hex').slice(0,12),((Date.now()-T0)/1000).toFixed(0)+" s","processor "+(process.cpuUsage().user/1e6).toFixed(1)+" s",process.env.HEARD?JSON.stringify(told):'');
