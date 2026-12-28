// The page's own level module on every publication of the day, as rebuilt by rebuild3.py (the times and packets that reproduce the
// evidence). Counts each restart of the futures watch and names its cause.
// node real.mjs <23|24> <levels.js> <repair 0|1> <pause rule: asrun|now> [skew seconds] [out.json]
import fs from 'node:fs'; import zlib from 'node:zlib';
const [,,dd,file,rep,rule,skewArg,out]=process.argv, skew=+(skewArg||0), day='2026-12-'+dd;
const gz=f=>zlib.gunzipSync(fs.readFileSync(f)).toString('utf8');
const PUB=JSON.parse(gz(`pubs_${dd}.json.gz`)), PK=gz(`fut_${dd}.jsonl.gz`).split('\n').filter(Boolean).map(JSON.parse);
const EV=gz(`ev_${dd}.jsonl.gz`).split('\n').filter(Boolean).map(JSON.parse);
const IDX=dd==='24'?JSON.parse(gz('idx_24.json.gz')):[];
const open=Date.parse(day+'T09:15:00+05:30')/1000;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '), hm=t=>ist(t).slice(11);
const code=fs.readFileSync(file,'utf8').replace('levels.interrupt = pause;','levels.interrupt = pause; levels.__d=desks;');
if(!code.includes('levels.__d=desks'))throw Error('probe not placed');
const fresh=()=>{const w={niftyBreadth:[],evidenceObserver:true,ApexSwitches:{LEVEL_HISTORY_REPAIR:rep==='1'}};new Function('window',code)(w);return w;};
// feed table of the future, by packet index, exactly feed_core.py's rule
const st=[];{let ltt=null,px=null,hi=0,lo=0,prev=0,ttq=0;for(const r of PK){const l=r[6];const D=x=>Math.floor((x+19800)/86400);let ok=true;if(ltt!==null){if(D(l)<D(ltt))continue;ok=!(D(l)===D(ltt)&&l<ltt-2);}
  if(ok){if(r[2]>0)px=r[2];ltt=l;hi=r[3];lo=r[4];prev=r[7];}ttq=Math.max(D(l)===D(open)?ttq:0,r[5]);st.push([r[1],ltt,px,hi,lo,prev,ttq]);}}
const upto=t=>{let a=0,b=st.length;while(a<b){const m=(a+b)>>1;if(st[m][0]<=t)a=m+1;else b=m;}return a-1;};
const idxAt=t=>{let a=0,b=IDX.length;while(a<b){const m=(a+b)>>1;if(IDX[m][0]<=t)a=m+1;else b=m;}return a-1;};
// worker of each publication: from the evidence rows either side
let w=fresh(),L=w.ApexLevels,last=0,stream='',prevD=null,prevGaps=null,prevW=0,flags=new Set(),R=[],worker=null;
const starts=[];{let p=null;for(const r of EV){if(p!==null&&r[4]!==p)starts.push(r[1]);p=r[4];}}
let tested=0,usable=0,long=0,watch=[],used=0,both=0,b30=0,b5=0,n=0,lagSec=-1,lagVal=null; const t0=Date.now();
const lostTests=d=>{let k=0,z=0;for(const x of d?.zones||[]){const m=x.reactions.length+x.fails.length;if(m){z++;k+=m;}}return [z,k];};
for(const [i,t,race,halted,guard,key] of PUB){
  if(starts.length&&t>=starts[0]-.001){const g=lostTests(prevD);R.push([t,'observer started again',prevD?prevD.t-prevD.since:0,true,...g]);starts.shift();w=fresh();L=w.ApexLevels;last=0;stream='';prevD=null;prevGaps=null;flags.clear();}
  // the published feed delay, worked out once in each clock second
  let paused=halted;
  if(rule==='now'&&halted&&!guard)paused=false;               // the rule since 24 Dec 17:44: feed delay of -5 to +5 s
  if(skew&&!guard){paused=false;const sec=Math.floor(t);if(sec!==lagSec){lagSec=sec;const j=idxAt(t);lagVal=j<0?1:IDX[j][0]-IDX[j][1];}
    if(dd==='24'&&lagVal!==null&&lagVal-skew< -5)paused=true;}
  const now=t, k=key.join('/');
  if(paused){flags.add(guard?'data guard':'index stamp ahead');if(last!==0)L.interrupt();last=0;stream='';continue;}
  if(last&&now-last>4.5){flags.add('publications stopped');L.interrupt();}else if(stream&&k!==stream){flags.add('stream key');L.interrupt();}
  stream=k;last=now;n++;
  const j=race!==null&&race!==undefined?race:upto(t+(i%1===0?0:0));
  if(j<0)continue;
  const [rc,ltt,px,hi,lo,prev,ttq]=st[j], pub=t-skew, qa=t-rc, ta=pub-ltt;      // skew: the laptop's clock this many seconds slower
  const mid=race!==null&&race!==undefined||qa<-1e-9, age=mid?(process.env.FIXMID?0:null):qa;                                                   // both receipt and publication are on the laptop's clock
  const trade=ltt>pub||ltt<open?null:+ta.toFixed(3);
  if(age===null)flags.add('quote mid-step');else if(age>5)flags.add('quote over 5 s old');
  if(trade===null&&ltt>pub)flags.add('future stamp ahead');else if(trade!==null&&trade>5)flags.add('no trade over 5 s');
  const s={mode:'live',feed:'LIVE',now:ist(pub),published_s:pub,w0:'2026-12-29',reconnects:key[0],blackout:{on:false,gaps_today:key[1]},health:{lag_s:Math.max(-5,.2-skew)},
    fut_ltp:px,fut_hi:hi||undefined,fut_lo:lo||undefined,fut_prev:prev,fut:px,fut_age:age,fut_trade_stamp_s:ltt,fut_trade_age_s:trade,fut_book:{ttq},atm:Math.round(px/50)*50,eq:[],fo_close:'15:45'};
  const old=L.__d.get('FUT')||null, oldW=old?old.t-old.since:0, oldT=old?old.t:null, loss=lostTests(old);
  const x=L(s,'CE',{}).structure, rec=x.facts?.record, d=L.__d.get('FUT')||null;
  const has=rec&&Number.isFinite(rec.watch_s);
  if(has){used++;watch.push(rec.watch_s);if(rec.watch_s>=30)long++;if(rec.sup_level||rec.res_level)tested++;if(rec.sup_level&&rec.res_level)both++;if(rec.balance_30s!==null)b30++;if(rec.balance_5m!==null)b5++;}
  if(d&&d!==prevD){
    if(prevD){const back=((Math.floor(ltt)+19800)%86400)<oldT;R.push([t,back?'late print':'chart forgotten',oldW,true,...loss,[...flags]]);}else R.push([t,'first sample',0,true,0,0]);
    flags.clear();
  }else if(d&&d.gaps!==prevGaps){R.push([t,'gap',oldW,false,...loss,[...flags]]);flags.clear();}
  else if(has)flags.clear();
  prevD=d;prevGaps=d?.gaps??null;
}
const RANK=['data guard','stream key','publications stopped','index stamp ahead','quote over 5 s old','future stamp ahead',...(rep==='1'?['quote mid-step','no trade over 5 s']:['no trade over 5 s','quote mid-step'])];
const T={};for(const r of R){let c=r[1];if(c==='gap'){c=RANK.find(z=>r[6].includes(z))||'unknown';}const o=T[c]??={n:0,sec:0,longest:0,erased:0,tests:0,levels:0};o.n++;o.sec+=r[2];o.longest=Math.max(o.longest,r[2]);if(r[3]){o.erased++;o.levels+=r[4];o.tests+=r[5];}}
watch.sort((a,b)=>a-b);const q=p=>watch[Math.min(watch.length-1,Math.floor(p*watch.length))];
console.log(`${day} ${file}${process.env.FIXMID?' + mid-step fix':''} repair ${rep} pause rule ${rule} clock ${skew?skew+' s slower':'as it was'} | publications worked on ${n}, future usable ${(100*used/n).toFixed(1)}% | restarts ${R.filter(r=>r[1]!=='first sample').length} | watch p50/90/max ${q(.5)}/${q(.9)}/${q(1)} s, 30 s or more ${(100*long/used).toFixed(1)}% | a tested level ${(100*tested/n).toFixed(1)}%, both sides ${(100*both/n).toFixed(1)}%, 30-s change ${(100*b30/n).toFixed(1)}%, 5-min change ${(100*b5/n).toFixed(1)}% | ${((Date.now()-t0)/1000).toFixed(0)} s`);
for(const k of Object.keys(T).sort((a,b)=>T[b].n-T[a].n))console.log('   ',k.padEnd(28),JSON.stringify(T[k]));
if(out)fs.writeFileSync(out,JSON.stringify(R));
