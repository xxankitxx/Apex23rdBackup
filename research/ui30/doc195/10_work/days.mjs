// The real chart code over every recorded futures packet of 23 or 24 December, at the publication times that agent 09 rebuilt from the
// evidence (they reproduce the evidence's own watch on 14,219 of 14,220 rows). The chart code only, no engine, nothing written to the project.
// node days.mjs <23|24> <folder with insight-levels.js> <off|on|tidy> [clock seconds slower] [out.json]
//   tidy = the yardstick: the same code on a perfect feed (every trade in order, no pause, no restart; real silences stay silences)
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path';
import {HERE,ist,at} from './sim.mjs'; import {createHash} from 'node:crypto';
const sha=process.env.HASH?createHash('sha1'):null; let pts=0,ptsOn=0; const V=[], shelf={writes:0,longest:0};      // HASH=1: every word and number the row would show, hashed
const [,,dd,dir,mode,skewArg,out]=process.argv, skew=+(skewArg||0), day='2026-12-'+dd, open=at(day,'09:15:00'), tidy=mode==='tidy';
const gz=f=>zlib.gunzipSync(fs.readFileSync(path.join(HERE,'data',f))).toString('utf8');
const PUB=JSON.parse(gz(`pubs_${dd}.json.gz`)), PK=gz(`fut_${dd}.jsonl.gz`).split('\n').filter(Boolean).map(JSON.parse), EV=gz(`ev_${dd}.jsonl.gz`).split('\n').filter(Boolean).map(JSON.parse);
let code=fs.readFileSync(path.join(HERE,dir,'insight-levels.js'),'utf8');
const put=(a,b,must=true)=>{const n=code.split(a).length-1;if(n!==1&&(must||n))throw Error(n+' x '+a);code=code.replace(a,()=>b);};
put('levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks;');
put('z.reactions.push({t:now, side, travel',"levels.__e('held',id,z,side,now,z.touch); z.reactions.push({t:now, side, travel");
put('z.fails.push({t:now, side, kind, speed:z.speed});',"levels.__e(kind,id,z,side,now,z.touch); z.fails.push({t:now, side, kind, speed:z.speed});");
put("z.fails.push({t:now, side:was, kind:'gap', speed:null});","levels.__e('gap',id,z,was,now,z.touch); z.fails.push({t:now, side:was, kind:'gap', speed:null});");
put('z.unseen = [...(z.unseen || [])',"z.unseen = [...(levels.__e('unseen',id,z,was,now,z.touch), z.unseen || [])",false);
put('        z.touch = now;',"        z.touch = now; levels.__e('visit',id,z,z.arm,now,now);");
put('z.arm=0; z.touch=null; z.speed=null;',"if(z.touch!==null)levels.__e('undecided',id,z,z.arm,now,z.touch); z.arm=0; z.touch=null; z.speed=null;");
put('      d = {hard,soft,t:-1,','      if(d)levels.__w(id,d,now);\n      d = {hard,soft,t:-1,');
const E=[], W=[]; let when=0;
const load=()=>{const w={niftyBreadth:[],evidenceObserver:true,sessionStorage:{getItem:()=>null,setItem:(k,v)=>{shelf.writes++;shelf.longest=Math.max(shelf.longest,v.length);}},ApexSwitches:{LEVEL_HISTORY_REPAIR:mode!=='off'}};new Function('window',code)(w);
  w.ApexLevels.__e=(kind,id,z,side,t,from)=>E.push({kind,p:z.p,w:z.w,side,t,from,at:when});
  w.ApexLevels.__w=(id,d,now)=>W.push(lost(d,'trade earlier than the last one'));return w;};
const lost=(d,why)=>({at:when,why,tests:d.zones.reduce((n,z)=>n+z.reactions.length+z.fails.length,0),open:d.zones.filter(z=>z.touch!==null).length});
// the feed's own table of the future (feed_core.py px_ok), one entry for each packet
const st=[];{let ltt=null,px=null,hi=0,lo=0,prev=0,ttq=0;const D=x=>Math.floor((x+19800)/86400);for(const r of PK){const l=r[6];let ok=true;
  if(ltt!==null){if(D(l)<D(ltt))continue;ok=!(D(l)===D(ltt)&&l<ltt-2);}
  if(ok){if(r[2]>0)px=r[2];ltt=l;hi=r[3];lo=r[4];prev=r[7];}ttq=Math.max(D(l)===D(open)?ttq:0,r[5]);st.push([r[1],ltt,px,hi,lo,prev,ttq]);}}
const last=(a,x,k=0)=>{let i=0,j=a.length;while(i<j){const m=(i+j)>>1;if(a[m][k]<=x)i=m+1;else j=m;}return i-1;};
const SIG=EV.filter(r=>r[13]?.sigma15).map(r=>[r[1],r[13].sigma15]), sigma=t=>{const i=last(SIG,t);return i<0?undefined:SIG[i][1];};
const R=[]; let w=load(),L=w.ApexLevels,gaps=0,n=0,on=0,one=0,both=0,b30=0,b5=0,quiet=0,blankQuiet=0,off0=0,flips=0,had=null,sum=0,lateMax=0,watch=[],prevT=null,secs={all:0,one:0,both:0,on:0};
function look(s,t){
  when=t; const r=L(s,'CE',{}).structure, rec=r?.facts?.record, has=!!rec&&Number.isFinite(rec.watch_s), d=L.__desks.get('FUT');
  if(d&&d.gaps!==gaps){if(d.gaps>gaps)R.push(t);gaps=d.gaps;}
  const step=prevT===null?0:Math.min(1.5,t-prevT);prevT=t;secs.all+=step;
  n++; if(has){on++;secs.on+=step;watch.push(rec.watch_s);const a=!!rec.sup_level,b=!!rec.res_level;if(a||b){one++;secs.one+=step;}if(a&&b){both++;secs.both+=step;}if(rec.balance_30s!==null)b30++;if(rec.balance_5m!==null)b5++;}
  if(s.fut_age!==null&&s.fut_age<=5&&s.fut_trade_age_s>5){quiet++;if(!has)blankQuiet++;}
  if(had!==null&&had!==has)flips++; had=has; sum+=15*(r?.quality||0); const v=Math.abs(r?.value||0)/100*15*(r?.quality||0); pts+=v; V.push(v); if(v>=.5)ptsOn++;
  if(sha)sha.update(JSON.stringify([r?.value,r?.quality,r?.scope,r?.detail,r?.reason,r?.items,r?.facts,r?.reactions]));
  return r;
}
const base=(t,key)=>({mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:key[0],blackout:{on:false,gaps_today:key[1]},health:{lag_s:.2-skew},eq:[],fo_close:'15:45',domino:{sigma15:sigma(t)}});
const t0=Date.now();
if(tidy){
  // every trade the feed ever delivered, in the order of its own second; the last word of each second
  const S=new Map(),Q=new Map();let hi=0,lo=1e9,prev=0,vol=0;for(const r of PK)if(r[6]>=open&&r[1]<at(day,'15:30:00')&&r[2]>0){const x=Math.floor(r[6]);S.set(x,r[2]);prev=r[7];vol=Math.max(vol,r[5]);Q.set(x,vol);}vol=null;
  const RX=PK.map(r=>[r[1]]);let px=null,stamp=null;
  for(let x=open;x<at(day,'15:30:00');x++){
    if(S.has(x)){px=S.get(x);stamp=x;vol=Math.max(vol||0,Q.get(x));hi=Math.max(hi,px);lo=Math.min(lo,px);}
    if(px===null)continue;
    const j=last(RX,x+1.9), silent=x+1.9-RX[j][0];                       // packets reach the laptop up to 1.9 s late on these days
    look({...base(x+.5,[0,0]),fut_ltp:px,fut:px,fut_hi:hi,fut_lo:lo,fut_prev:prev,fut_age:silent>5?silent:.1,fut_trade_stamp_s:stamp,fut_trade_age_s:x+.5-stamp,fut_book:{ttq:vol},atm:Math.round(px/50)*50},x+.5);
  }
}else{
  const starts=[];{let p=null;for(const r of EV){if(p!==null&&r[4]!==p)starts.push(r[1]);p=r[4];}}
  let seen=0,stream='';
  for(const [i,t,race,halted,guard,key] of PUB){
    if(starts.length&&t>=starts[0]-.001){const d=L.__desks.get('FUT');when=t;if(d)W.push(lost(d,'the observer started again'));starts.shift();w=load();L=w.ApexLevels;seen=0;stream='';gaps=0;}
    const k=key.join('/');
    if(guard){if(seen)L.interrupt();seen=0;stream='';off0++;prevT=t;had=null;continue;}      // today's rule: only the data guard pauses the page here
    if(seen&&t-seen>4.5)L.interrupt();else if(stream&&k!==stream)L.interrupt();
    stream=k;seen=t;
    const mid=race!==null&&race!==undefined, j=mid?race:last(st,t); if(j<0)continue;
    const [rc,ltt,px,hi,lo,prev,ttq]=st[j], pub=t-skew, qa=t-rc, ta=pub-ltt;
    const d=L.__desks.get('FUT'), sod=Math.floor((ltt+19800)%86400); if(d&&sod<d.t&&d.px)lateMax=Math.max(lateMax,Math.abs(px-d.px));
    look({...base(pub,key),fut_ltp:px,fut:px,fut_hi:hi||undefined,fut_lo:lo||undefined,fut_prev:prev,fut_age:mid||qa<-1e-9?null:qa,fut_trade_stamp_s:ltt,
      fut_trade_age_s:ltt>pub||ltt<open?null:+ta.toFixed(3),fut_book:{ttq},atm:Math.round(px/50)*50},t);
  }
}
// was a level called held although a trade the feed had received in that visit was two zone widths through it?
const byS=new Map();for(const r of PK){const s=Math.floor((r[6]+19800)%86400);if(r[2]>0&&r[6]>=open){const a=byS.get(s);if(a)a.push(r[2]);else byS.set(s,[r[2]]);}}
let wrong=0,depth=[];for(const e of E)if(e.kind==='held'){let far=0;for(let s=e.from;s<=e.t;s++)for(const px of byS.get(s)||[])far=Math.max(far,(e.p-px)*e.side);if(far>=2*e.w){wrong++;depth.push([ist(e.at).slice(11),e.p,+far.toFixed(1),e.t-e.from]);}}
const c=k=>E.filter(e=>e.kind===k).length, res={day,dir,mode,skew,seconds:Math.round((Date.now()-t0)/1000),publications:n,guardPaused:off0,
  tested:+(100*secs.one/secs.all).toFixed(1),bothSides:+(100*secs.both/secs.all).toFixed(1),futureOnScreen:+(100*secs.on/secs.all).toFixed(1),change30s:+(100*b30/n).toFixed(1),change5m:+(100*b5/n).toFixed(1),
  held:c('held'),broken:c('break'),brokenUnseen:c('gap'),crossedUnseen:c('unseen'),stalled:c('timeout'),visits:c('visit'),undecidedByGap:c('undecided'),
  undecidedByWipe:W.reduce((a,x)=>a+x.open,0),gaps:R.length,wipes:W.filter(x=>x.why!=='the observer started again').length,observer:W.filter(x=>x.why==='the observer started again').length,testsErased:W.reduce((a,x)=>a+x.tests,0),
  quietPublications:quiet,blankInQuiet:blankQuiet,readingFlips:flips,coveredPoints:+(sum/n).toFixed(2),averagePoints:+(pts/n).toFixed(2),halfAPointOrMore:+(100*ptsOn/n).toFixed(1),points95:+(V.sort((a,b)=>a-b)[Math.floor(.95*V.length)]).toFixed(2),pointsMost:+V.at(-1).toFixed(2),shelf,hash:sha?.digest('hex').slice(0,16),heldThoughThrough:wrong,through:depth.slice(0,12),largestLatePrice:+lateMax.toFixed(1),watchMedian:watch.sort((a,b)=>a-b)[watch.length>>1]};
console.log(JSON.stringify(res));
if(out)fs.writeFileSync(path.join(HERE,out),JSON.stringify({res,E,W,R}));
