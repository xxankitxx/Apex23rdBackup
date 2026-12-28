'use strict';
// Auditor F (docs/186). CONSTRUCTED data only. Loads the four shipped page modules
// read-only into a private vm context (the way research/design157/live_scores.cjs does)
// and feeds them one publication per second. No engine, feed, replay, browser or file write.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const ROOT=path.resolve(__dirname,'../../..');
const SRC=path.join(ROOT,'apex/static');
function build(){
  const w={};
  for(const id of ['levels','stocks','flows','model']){
    const p=path.join(SRC,'insight-'+id+'.js');
    vm.runInNewContext(fs.readFileSync(p,'utf8'),{window:w},{filename:p});
  }
  return w;
}
const roster=fs.readFileSync(path.join(ROOT,'apex/rules/nifty50_20261125.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split(','));

// ---- Black-76 on the futures, no rates. IV in percentage points, vega in rupees per point. ----
const T=6/365;
const cdf=x=>{const t=1/(1+.2316419*Math.abs(x)),d=.3989422804014327*Math.exp(-x*x/2);
  const p=d*t*(.319381530+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));return x>0?1-p:p;};
const pdf=x=>.3989422804014327*Math.exp(-x*x/2);
function bs(F,K,ivPct,rr){
  const v=ivPct/100*Math.sqrt(T),d1=(Math.log(F/K)+v*v/2)/v,d2=d1-v;
  const call=F*cdf(d1)-K*cdf(d2);
  return {px:rr==='CE'?call:call-F+K,delta:rr==='CE'?cdf(d1):cdf(d1)-1,vega:F*pdf(d1)*Math.sqrt(T)/100};
}
function implied(px,F,K,rr){
  let lo=.5,hi=200;
  if(bs(F,K,lo,rr).px>=px)return lo;
  for(let i=0;i<60;i++){const m=(lo+hi)/2;if(bs(F,K,m,rr).px<px)lo=m;else hi=m;}
  return (lo+hi)/2;
}

const day='2026-12-23',expiry='2026-12-29',T0=Date.parse(day+'T10:00:00+05:30')/1000;
const SPOT0=25000,BASIS=10,F0=SPOT0+BASIS,AMP=3,SIGMA15=3;
const clock=i=>new Date((T0+i+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const hhmm=i=>clock(i).slice(11,16);
// Calm baseline: a 60-second triangular wobble of +/-3 points around a fixed level.
const tri=i=>{const p=((i%60)+60)%60/60;return AMP*(p<.25?4*p:p<.75?2-4*p:4*p-4);};
const ramp=(i,S,secs=3)=>Math.max(0,Math.min(1,(i-S)/secs));
const hash=n=>{let x=Math.imul(n+1,2654435761)>>>0;x^=x>>>15;x=Math.imul(x,2246822519)>>>0;x^=x>>>13;return x/4294967296;};

/* opts:
   S        second of the shock start (multiple of 60 keeps the wobble at mid-phase)
   X        signed points
   fut      futures and spot follow the shock            (default true)
   opt      option premiums follow the shock             (default true)
   stk      constituent stocks follow the shock          (default true)
   stkLag   seconds by which the stocks trail            (default 0)
   atm      ATM (hero band, marks) follows the spot      (default true)
   tilt     book imbalance leans with the shock for `tiltSecs` s. NOT part of the clean shock
   smile    'flat' | 'strike' (skewed, fixed on the strike) | 'money' (skewed, travels with the futures)
   lineD    distance of the futures AVWAP lines from the baseline level, points (default 12)
   optD     distance of the option session lines from the baseline premium, rupees (default 8)
   armed    a chart-confirmed call setup (15m/5m/1m) already standing before the shock
   against  every AVWAP line starts on the far side of price (row fully against a call before an up shock)
   noise    amplitude (percent) of each stock's own slow drift (default .03) */
function world(o={}){
  const c={S:1320,X:0,fut:true,opt:true,stk:true,stkLag:0,atm:true,tilt:0,tiltSecs:3,smile:'flat',
    lineD:12,optD:8,armed:false,noise:.03,ramp:3,...o};
  const g=i=>c.X*ramp(i,c.S,c.ramp);
  const Fpub=i=>F0+tri(i)+(c.fut?g(i):0);            // published futures
  const Fopt=i=>F0+tri(i)+(c.opt?g(i):0);            // the forward the premiums are priced on
  const spot=i=>Fpub(i)-BASIS;
  const atmOf=i=>Math.round((c.atm?spot(i):SPOT0+tri(i))/50)*50;
  const smileAt=(K,F)=>{const m=(K-F)/50;return 15-.25*m+.05*m*m;};
  const ivModel=(K,F)=>c.smile==='strike'?smileAt(K,F0):c.smile==='money'?smileAt(K,F):15;
  const quote=(K,rr,i)=>{
    const F=Fopt(i),q=bs(F,K,ivModel(K,F),rr);
    // The engine would back the IV out of the premium and the PUBLISHED futures.
    const iv=c.fut===c.opt?ivModel(K,F):implied(q.px,Fpub(i),K,rr);
    return {px:q.px,iv,vega:bs(Fpub(i),K,iv,rr).vega,delta:q.delta};
  };
  const base=(K,rr)=>bs(F0,K,ivModel(K,F0),rr).px;   // premium at the baseline level
  const tiltAt=i=>c.tilt&&i>c.S&&i<=c.S+c.tiltSecs?c.tilt*Math.sign(c.X||1):0;
  let hi=F0+AMP,lo=F0-AMP;
  const bandOf=atm=>['CE','PE'].flatMap(rr=>[0,1,2,-1].map(n=>[atm+(rr==='CE'?-50:50)*n,rr]));
  function state(i){
    const F=Fpub(i),atm=atmOf(i),t=T0+i;
    hi=Math.max(hi,F);lo=Math.min(lo,F);
    const lean=tiltAt(i);
    const heroes=bandOf(atm).map(([K,rr])=>{
      const q=quote(K,rr,i),d=rr==='CE'?lean:-lean;
      return {rr,strike:K,id:K*2+(rr==='PE'?1:0),key:`NIFTY|OPT|${expiry}|${K}|${rr}`,ttq:100000+i*65,
        bid:q.px-.05,ask:q.px+.05,depth_bid:q.px-.05,bqty:2000,aqty:2000,depth_bqty:2000,age_s:.2,depth_age_s:.1,
        sbo:8,sso:8,imb_q:d,imb_o:d,iv:q.iv,vega:q.vega,delta:q.delta};
    });
    return {now:clock(i),published_s:t,mode:'live',champion:'conductor',feed:'LIVE',health:{lag_s:.1},reconnects:0,
      blackout:{on:false,gaps_today:0},w0:expiry,conductor:{policy:'summit',features:[]},trades:[],lot_size:65,
      book:{capital:100000},atm,spot:spot(i),fut:F,fut_ltp:F,fut_bid:F-.25,fut_ask:F+.25,fut_age:.1,fut_trade_age_s:.1,
      greek_age_s:.2,fut_depth_age_s:.1,fut_hi:hi,fut_lo:lo,fut_prev:F0-140,domino:{sigma15:SIGMA15},
      fut_book:{ttq:500000+i*65,imb_o:lean,imb_q:lean,sbo:8,sso:8},
      chain_expiry:expiry,chain_stamp_s:t-i%90,pressure:{chain_age:i%90},
      chain:Array.from({length:41},(_,j)=>{const n=i>c.S?Math.floor((i-i%90-(c.S-c.S%90))/90):0;return [SPOT0-1000+j*50,Math.round(5000000*(1+(c.oiCE||0)*Math.max(0,n))),Math.round(5000000*(1+(c.oiPE||0)*Math.max(0,n)))];}),
      heroes,eq:[]};
  }
  const sigT=['09:25','09:28','09:40','09:43'];
  function packet(i){
    const made=T0+i-.3,through=hhmm(i),atm=atmOf(i);
    const marks={FUT:[Fpub(i),made-.2]},options={},rows={},days={};
    const end=3600*+through.slice(0,2)+60*+through.slice(3);
    const armedNow=c.armed&&through>='10:21';
    for(let K=SPOT0-400;K<=SPOT0+400;K+=50)for(const rr of ['CE','PE']){
      const k=K+'|'+rr,b=base(K,rr),call=rr==='CE';
      // Baseline: one session line below and one above each premium, mirrored for the put, so no leg leans.
      // Armed: the call has reclaimed yesterday's line and the put sits under its own, as the setup requires.
      const d=c.optD;
      options[k]=c.against?(call?[b+d,b+d+1,null]:[b-d,b-d-1,null]):c.armed?(call?[b+d,b-d,null]:[b-d,b+d,null]):(call?[b-d,b+d,null]:[b+d,b-d,null]);
      rows[k]={minutes:45,pivots:[]};
      const none={at:through,span:58,run:0,chart:false,bounce:false,c5:false};
      const stages=!armedNow?none:call?
        {at:through,span:58,run:0,chart:false,bounce:{t:'10:20',ref:'prior',follow:true,held:true,grid:true},
          c5:{t:'10:20',ref:'prior',follow:true,held:true,looks:300,one:60}}:
        {at:through,span:58,run:(end-(9*3600+55*60))/60,chart:true,since:'09:55',bounce:false,c5:false,c15:[['10:15',900,60]]};
      days[k]={bars:58,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig_at:through,stages,
        sig:[{kind:'high',t:sigT[0],known:sigT[1],line:b+(c.against&&!call?-d-5:d+3),src:'exchange',rank:6},
             {kind:'low',t:sigT[2],known:sigT[3],line:b+(c.against&&call?d+5:-d-3),src:'exchange',rank:5}]};
    }
    for(const [K,rr] of bandOf(atm))marks[K+'|'+rr]=[quote(K,rr,i).px,made-.2];
    const L=c.lineD;
    const future={expiry,today:c.against?F0+L+1:F0-L,previous:F0+L,second:null,
      pivots:[{kind:'high',start:'09:46',known:'09:49',line:F0+L+4,rank:7},{kind:'low',start:'09:52',known:'09:55',line:c.against?F0+L+6:F0-L-4,rank:6}]};
    const j=i-c.stkLag,idx=1+(tri(j)+(c.stk?g(j):0))/SPOT0;   // every stock moves in proportion to the index
    const stocks=roster.map(([sym,,wt,group],n)=>{
      const own=1+c.noise/100*Math.sin(2*Math.PI*(i/(420+60*(n%7))+hash(n)));
      return [sym,+wt,group,made-.4,(500+37*n)*idx*own];
    });
    return {made,day,asof:'2026-11-25',verified:'2026-12-22',resolved:50,status:'Streaming',stream:'only',stocks,
      anchors:{made,day,previous:'2026-12-22',second:'2026-12-21',expiry,generation:0,marks,options,
        swings:{through,rows,days},future}};
  }
  return {c,state,packet,Fpub,atmOf};
}

// One run: warm the calculators from second 0, apply the shock at S, read at the offsets.
const NAMES=['AVWAP','Stocks','Queue','OI','S/R','Sellers'];
function run(opts={},offsets=[-1,5,30,60,120],{selected=null,side='CE',trace=false}={}){
  const w=build(),m=w.ApexEvidence.create(),W=world(opts),S=W.c.S,out=new Map(),all=[];
  const last=S+Math.max(...offsets);
  for(let i=0;i<=last;i++){
    const s=W.state(i);
    w.niftyBreadth=[W.packet(i)];
    const r=m.next(s,side,selected);
    if(i>=S-1||trace){
      const a=r.current;
      const rec={i,off:i-S,fut:s.fut_ltp,atm:s.atm,strike:a.strike,points:a.rows.map(x=>x.points),value:a.rows.map(x=>x.value),
        quality:a.rows.map(x=>x.quality),overlap:a.rows.map(x=>x.overlap),why:a.rows.map(x=>x.quality?x.scope:x.reason),
        coverage:a.coverage,net:a.net,p:a.p,n:a.n,lo:a.lo,hi:a.hi,score:a.score,grade:a.grade,pending:a.pending,essential:a.essential,
        robust:a.robust,counter:a.counter,contested:a.contested,
        other:r.other?{strike:r.other.strike,points:r.other.rows.map(x=>x.points),net:r.other.net,score:r.other.score,grade:r.other.grade,coverage:r.other.coverage}:null,
        rows:trace?a.rows:undefined};
      all.push(rec);
      if(offsets.includes(i-S))out.set(i-S,rec);
    }
  }
  return {at:out,all,world:W,recovery:m.recovery?.()};
}
const f=(x,d=2)=>x==null||!Number.isFinite(x)?'  —  ':(x>=0?'+':'')+x.toFixed(d);
module.exports={build,world,run,NAMES,f,bs,implied,F0,SPOT0,T0,day,expiry,hhmm,clock};
