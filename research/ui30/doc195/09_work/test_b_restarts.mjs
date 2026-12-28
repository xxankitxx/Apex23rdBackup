// Patch B. On every publication of a whole day the patched module and the present one get the same input:
//  1. everything they return must be equal; 2. the module's own count of causes must equal the count made from outside.
// node test_b_restarts.mjs <23|24> <repair 0|1>
import fs from 'node:fs'; import zlib from 'node:zlib';
const [,,dd,rep]=process.argv, day='2026-12-'+dd, gz=f=>zlib.gunzipSync(fs.readFileSync(f)).toString('utf8');
const PUB=JSON.parse(gz(`pubs_${dd}.json.gz`)), PK=gz(`fut_${dd}.jsonl.gz`).split('\n').filter(Boolean).map(JSON.parse), EV=gz(`ev_${dd}.jsonl.gz`).split('\n').filter(Boolean).map(JSON.parse);
const open=Date.parse(day+'T09:15:00+05:30')/1000, ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const make=f=>{const w={niftyBreadth:[],evidenceObserver:true,ApexSwitches:{LEVEL_HISTORY_REPAIR:rep==='1'}};new Function('window',fs.readFileSync(f,'utf8').replace('levels.interrupt = pause;','levels.interrupt = pause; levels.__d=desks;'))(w);return w.ApexLevels;};
const st=[];{let ltt=null,px=null,hi=0,lo=0,prev=0,ttq=0;const D=x=>Math.floor((x+19800)/86400);for(const r of PK){const l=r[6];let ok=true;if(ltt!==null){if(D(l)<D(ltt))continue;ok=!(D(l)===D(ltt)&&l<ltt-2);}
  if(ok){if(r[2]>0)px=r[2];ltt=l;hi=r[3];lo=r[4];prev=r[7];}ttq=Math.max(D(l)===D(open)?ttq:0,r[5]);st.push([r[1],ltt,px,hi,lo,prev,ttq]);}}
const upto=t=>{let a=0,b=st.length;while(a<b){const m=(a+b)>>1;if(st[m][0]<=t)a=m+1;else b=m;}return a-1;};
const starts=[];{let p=null;for(const r of EV){if(p!==null&&r[4]!==p)starts.push(r[1]);p=r[4];}}
let A=make('before/insight-levels.js'),B=make('after/insight-levels.js'),last=0,stream='',old=null,oldG=null,why=null,equal=0,diff=0,lastStr=''; const mine={}, seen={}, lost=[]; let said=null;
const add=(o,k,n=1)=>o[k]=(o[k]||0)+n, take=()=>{for(const [k,n] of Object.entries(said||{}))if(k!=='last')add(seen,k,n);said=null;};
const cutBoth=y=>{A.interrupt();B.interrupt(y);why??=y;};
for(const [i,t,race,halted,guard,key] of PUB){
  if(starts.length&&t>=starts[0]-.001){take();starts.shift();A=make('before/insight-levels.js');B=make('after/insight-levels.js');last=0;stream='';old=null;oldG=null;why=null;}
  const k=key.join('/');
  if(halted&&(guard||rep==='0')){if(last!==0)cutBoth('paused');last=0;stream='';continue;}
  if(last&&t-last>4.5)cutBoth('gap');else if(stream&&k!==stream)cutBoth('stream');
  stream=k;last=t; const j=race??upto(t); if(j<0)continue;
  const [rc,ltt,px,hi,lo,prev,ttq]=st[j], qa=t-rc, mid=race!==null&&race!==undefined||qa<-1e-9, trade=ltt>t||ltt<open?null:+(t-ltt).toFixed(3);
  const s={mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:key[0],blackout:{on:false,gaps_today:key[1]},health:{lag_s:.2},fut_ltp:px,fut_hi:hi||undefined,fut_lo:lo||undefined,fut_prev:prev,fut:px,fut_age:mid?null:qa,fut_trade_stamp_s:ltt,fut_trade_age_s:trade,fut_book:{ttq},atm:Math.round(px/50)*50,eq:[],fo_close:'15:45'};
  if(mid)why??='quote';else if(rep==='0'&&trade===null)why??='ahead';else if(rep==='0'&&trade>5)why??='quiet';
  const a=A(s,'CE',{}).structure, b=B(s,'CE',{}).structure, r=b.facts?.record, d=A.__d.get('FUT')||null;
  said=B.restarts();if(said.last)lastStr=JSON.stringify(said.last);
  if(JSON.stringify(a)===JSON.stringify(b))equal++;else diff++;
  if(d&&d!==old){if(old)add(mine,'late');why=null;}else if(d&&d.gaps!==oldG){add(mine,why||'quiet');why=null;}
  else if(r&&Number.isFinite(r.watch_s))why=null;
  old=d;oldG=d?.gaps??null;
}
take(); const o=x=>JSON.stringify(Object.fromEntries(Object.entries(x).sort()));
console.log(day,'repair',rep,'| looks with an equal reading',equal,'different',diff,'| counted from outside',o(mine),'| counted by the module',o(seen),'|',o(mine)===o(seen)&&!diff?'PASS':'FAIL','| last written:',lastStr);
