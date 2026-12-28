// K3: node compare.mjs loss|apex|orb|ce  -> every printed text against the independent calculator (oracle.mjs), fed with the very inputs the page had
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';import {Minutes} from './rig2/minute.mjs';
import {expected,rupees,receipt,charge} from '../../check/oracle.mjs';
const OUT=process.env.K3OUT,name=process.argv[2],file=process.argv[3]||name,tapeName=process.argv[4]||name;
const ROOT='D:/ApexOptions',DAY='2026-12-24',dir=`${ROOT}/research/ui30/rig/tape/${tapeName}`,head=JSON.parse(fs.readFileSync(dir+'/head.json','utf8'));
const LATE=['indicators','premium_hold','side_watch','forecast_lab','money_map'],late=Object.fromEntries(LATE.map(n=>{try{return [n,JSON.parse(fs.readFileSync(path.join(ROOT,'apex/static/live',n+'.json'),'utf8'))];}catch{return [n,null];}}));
const M=new Minutes(ROOT,DAY,late),hh=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
const L=zlib.gunzipSync(fs.readFileSync(`${OUT}/${file}.jsonl.gz`)).toString().trim().split('\n').map(x=>JSON.parse(x));
const want=new Set(L.filter(r=>r[0]==='S').map(r=>r[2]));const states=new Map();
{let s=null;for(const [,m] of head.minutes)for(const l of zlib.gunzipSync(fs.readFileSync(path.join(dir,m+'.gz'))).toString('utf8').split('\n')){const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(want.has(s.published_s))states.set(s.published_s,M.publication(s,r.t));}}
const views=new Map();for(const r of L)if(r[0]==='V'&&r[2])views.set(r[2].at,r[2]);      // the page's view for that publication; only its six-row value is handed to the calculator
const files={};
let mem=null;const hist=[],P={},samples=[];let missing=0,line=null;
const span=s=>{s=Math.max(0,Math.floor(s));return s<60?s+'s':s<3600?Math.floor(s/60)+'m '+String(s%60).padStart(2,'0')+'s':Math.floor(s/3600)+'h '+String(Math.floor(s/60)%60).padStart(2,'0')+'m';};
const MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
for(const r of L){
  if(r[0]==='F'){let v=r[3];if(r[2]==='evidence'){files.observer=v&&{analysis:{queue:v.queue},at:v.at};continue;}
    if(r[2]==='nifty_breadth'&&v){const s=hist.at(-1)?.s;v={...v,anchors:{context:{depth:v.depth}}};}
    if(r[2]==='trade_card')files.trade_card=v;else files[r[2]]=v;continue;}
  if(r[0]==='S'){if(!r[3])continue;const s=states.get(r[2]);if(!s){missing++;continue;}
    const who=s.pos?{strike:s.pos.strike,side:s.pos.rr}:null,v=views.get(r[2]),ev=v?.rows.find(x=>x[0]==='evidence');
    const sel=v&&!v.held?{strike:v.strike,side:v.side}:null;
    files.selected=sel;files.six=v&&ev&&ev[4]&&ev[2]!=null?[{net:ev[2]*100,coverage:100,at:s.published_s,strike:v.strike,side:v.side}]:[];
    const e=expected(s,files,r[1],mem);mem=e.memory;
    if(s.pos){const id=s.pos.key+s.pos.t_in;if(line?.id!==id)line={id,open:null,first:null,hi:null,lo:null,r:[]};const raw=e.fields.total.value,n=e.fields.answered.value;
      if(raw!=null&&e.fields.total.state==='LIVE'&&n>=3){const d=[s.published_s,raw,n];line.open??=d[0];if(!line.first&&(['conditions','books','desks'].every(k=>e.rows.find(q=>q.id===k).points!=null)||d[0]-line.open>=20)){line.first=line.hi=line.lo=d;}
        if(line.first){if(raw>line.hi[1])line.hi=d;if(raw<line.lo[1])line.lo=d;}line.r.push(d);while(line.r[0][0]<d[0]-66)line.r.shift();
        const then=line.r.filter(q=>q[0]<=d[0]-60).at(-1);e.line={open:line.open-s.pos.t_in,first:line.first,hi:line.hi,lo:line.lo,now:d,then:then&&line.first&&then[0]>=line.first[0]?then:null};}
      else e.line={open:line.open==null?null:line.open-s.pos.t_in,first:line.first,hi:line.hi,lo:line.lo,now:line.r.at(-1)||null,then:null,stale:true};}
    hist.push({T:r[1],e,s,v});if(hist.length>40)hist.shift();continue;}
  if(r[0]==='P'){Object.assign(P,r[2]);samples.push({T:r[1],p:{...P},pub:r[3],x:r[4],near:hist.filter(h=>r[1]-h.T<=2600).concat(hist.slice(-1)).filter((h,i,a)=>a.indexOf(h)===i),first:hist[0]});}
}
export {samples,states,L,hh,span,files,DAY,MON,rupees,charge,receipt,head};
if(process.argv[5]==='raw')process.exit(0);
// ---- what each place must say, from the calculator's values (e), the publication (s) and the time (T)
const num=x=>typeof x==='number'&&Number.isFinite(x),F=(e,k)=>e.fields[k]?.value,sg=n=>n>0?'+'+n:n<0?'−'+-n:'0',f2=x=>x.toFixed(2),arrow=p=>p>0?'▲ +'+p:p<0?'▼ −'+-p:'● 0';
const ist=(s)=>{const m=/^(\d+)-(\d\d)-(\d\d)/.exec(s);return +m[3]+' '+MON[m[2]-1];};
const inr1=new Intl.NumberFormat('en-IN',{maximumFractionDigits:1}),px=v=>Math.abs(v)>=2000?inr1.format(v):v.toFixed(2);
const both=(x,d=2)=>{const a=x.toFixed(d),k=10**d,r=Math.round(x*k+1e-7)/k;return [...new Set([a,r.toFixed(d),(Math.floor(x*k+1e-7)/k).toFixed(d)])].slice(0,Math.abs(x*k-Math.round(x*k))>.49&&Math.abs(x*k-Math.round(x*k))<.51?3:1);};
const C={
  'c.name':(e)=>[F(e,'book')],
  'c.leg':(e)=>[`${F(e,'strike')} ${F(e,'side')}`],
  'c.lots':(e)=>[`${F(e,'lots')} lots · expires ${ist(F(e,'expiry'))}`],
  'c.own':(e)=>[{held:'● HOLDING',sold:'■ SOLD',pending:'◔ SIGNAL, NOT BOUGHT YET',flat:'○ NOT BOUGHT'}[e.status]],
  'c.total':(e)=>[sg(F(e,'printed')),...(e.unsettled.filter(u=>u.field==='printed').flatMap(u=>u.choices.map(c=>typeof c==='number'?sg(c):c)))],
  'c.count':(e)=>[`${F(e,'answered')} of ${F(e,'possible')} answered`],
  'c.wtext':(e)=>[F(e,'word')],
  'c.note':(e)=>[F(e,'note')??''],
  'c.plus':(e)=>['▲ FOR '+e.rows.reduce((n,r)=>n+Math.max(0,r.points??0),0)],
  'c.minus':(e)=>['▼ AGAINST '+-e.rows.reduce((n,r)=>n+Math.min(0,r.points??0),0)],
  'c.rs':(e)=>[rupees(F(e,'netRs'))],
  'c.ma':(e)=>[sg(+F(e,'netPct').toFixed(1))+' %'],
  'c.mb':(e)=>['best '+rupees(F(e,'bestRs'))],
  'c.mc':(e)=>[F(e,'saleNet')==null?'If sold now: waiting for bids':`If sold now, after charges ${F(e,'saleApprox')?'about ':''}${rupees(F(e,'saleNet'))}`],
  'c.md':(e)=>[F(e,'costRs')==null?'Cost in and out: not known yet':'Cost in and out ₹'+rupees(F(e,'costRs'),false).slice(1)],
  'c.now':(e)=>['NOW '+f2(F(e,'now'))],
  'c.stop':(e,s)=>{const st=e.stops.filter(x=>x.role==='stop').sort((a,b)=>a.rupees-b.rupees)[0];if(!st)return ['STOP not set yet'];return st.kind==='nifty'?both(st.price).map(x=>`STOP about ${x} · NIFTY ${px(st.level)}`):both(st.price).map(x=>'STOP '+x);},
  'c.target':(e)=>F(e,'targetLevel')!=null?[`TARGET NIFTY ${px(F(e,'targetLevel'))} · ${Math.round(e.stops.find(x=>x.role==='target').points)} points away`]:F(e,'target')!=null?both(F(e,'target')).map(x=>'TARGET '+x):['NO FIXED TARGET'],
  'c.labels':(e)=>{const a='PAID '+f2(F(e,'paid')),fl=F(e,'floor');return fl==null?[a+' | ',' | '+a]:both(fl).flatMap(x=>[a+' | FLOOR '+x,'FLOOR '+x+' | '+a,a+' | PROFIT LOCK '+x,'PROFIT LOCK '+x+' | '+a]);},
  't.since':(e)=>{const l=e.line;if(!l?.now)return null;if(!l.first)return ['Waiting for all the answers'];const R=x=>Math.round(x)+0,c=R(l.now[1])-R(l.first[1]);
    return [(c?(c>0?'▲ ':'▼ ')+Math.abs(c)+(c>0?' up':' down'):'● No change')+(l.open<=10?' since bought':' since '+hh(l.first[0]).slice(0,5))+' (was '+sg(R(l.first[1]))+(l.first[2]!==l.now[2]?' on '+l.first[2]+' answers':'')+')'];},
  't.back':(e,s)=>{const l=e.line;if(!l?.now)return null;const R=x=>Math.round(x)+0;if(!l.then)return [l.now[0]-s.pos.t_in<120?'Just bought':''];const d=R(l.now[1])-R(l.then[1]);return [Math.abs(d)<3?'● Steady for a minute':(d>0?'▲ ':'▼ ')+Math.abs(d)+' in the last minute'];},
  't.ends':(e)=>{const l=e.line;return !l?.now?null:l.first?[`high ${sg(Math.round(l.hi[1])+0)} · low ${sg(Math.round(l.lo[1])+0)}`]:[''];},
  'h.spot':(e,s)=>[s.spot.toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2})],
  'h.vix':(e,s)=>[f2(s.vix)],
  'h.cap':(e,s)=>[rupees((s.book.capital_exact??s.book.capital)+(F(e,'netRs')??0),false)],
  'h.daypnl':(e,s)=>[rupees((F(e,'todayRs')??0)+(F(e,'netRs')??0))+' with this trade'],
  'h.tstats':(e)=>{const w=F(e,'wonToday'),l=F(e,'lostToday');return w+l?[`${w+l} trade${w+l>1?'s':''} · ${w} won · ${l} lost · ${rupees(F(e,'todayRs'))} after charges`]:null;},
  's.0':(e)=>[`TODAY | ${rupees(F(e,'todayRs')??0)} | ${F(e,'wonToday')} won · ${F(e,'lostToday')} lost`],
};
for(let i=0;i<9;i++)C['n.'+i]=(e)=>{const r=e.rows[i];return [r.points==null?'(none)':arrow(r.points)];};
const pick={...Object.fromEntries([...Array(9).keys()].map(i=>['n.'+i,(t)=>{const [,b,sub,c]=t.split(' | ');return /k-wait/.test(c)||b==='–'?'(none)':b;}]))};
const loose={};
const T0=Number(process.env.FROM||0),held=samples.filter(q=>q.near.length&&q.near.every(h=>h.e.status==='held')&&q.x.t?.status==='held'&&q.T/1000>=T0);
const rnd=(()=>{let a=20261225+name.length*7919;return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};})();
const N=Number(process.env.N||0),chosen=N?(()=>{const a=held.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a.slice(0,N).sort((x,y)=>x.T-y.T);})():held;
const res={};
for(const q of chosen)for(const k in C){
  const r=res[k]??={n:0,ok:0,lag:0,bad:[]};let raw=q.p[k];if(raw==null){continue;}const got=pick[k]?pick[k](raw):raw;let hit=-1,exp=null;
  for(let i=q.near.length-1;i>=0;i--){const h=q.near[i];let w;try{w=C[k](h.e,h.s,q);}catch(err){w=['!'+err.message];}if(w==null){hit=-2;break;}if(i===q.near.length-1)exp=w;if(w.some(x=>loose[k]?loose[k](got,x):x===got)){hit=q.near.length-1-i;break;}}
  if(hit===-2)continue;r.n++;if(hit>=0){r.ok++;if(hit)r.lag++;}else r.bad.push([hh(q.T/1000),raw,exp]);
}
console.log(name,'held samples',held.length,'compared',chosen.length,'publications',want.size,'not found',missing,'checks',JSON.stringify([...new Set(hist.flatMap(h=>h.e.checks))]).slice(0,300));
for(const k in res){const r=res[k];console.log((r.ok===r.n?'  ok ':'  >> ')+k.padEnd(10),String(r.n).padStart(5),'compared',String(r.n-r.ok).padStart(5),'differ',String(r.lag).padStart(4),'from an earlier publication');if(r.bad.length)for(const b of r.bad.filter((_,i)=>i%Math.max(1,Math.ceil(r.bad.length/Number(process.env.SHOW||3)))===0))console.log('        ',b[0],'page:',JSON.stringify(b[1]),' must:',JSON.stringify(b[2]));}
