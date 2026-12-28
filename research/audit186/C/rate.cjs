'use strict';
// SYNTHETIC: two calculators fed the same publications (2 a second). The factor adapters keep their OWN rolling history
// (stocks: 60 s mean, queue: 10 s mean, started from a running sum so that two instances started at different times carry
// different floating-point accumulation). Measures how often the 185 chooser replaces the tab's detailed non-ATM reading
// with the observer's compact one, against the 184 chooser. Not market data; the rates depend on this construction.
const {read,ROOT,SCR}=require('./lib.cjs');
const src=read('./chooser.cjs'); const fakeDOM=new Function(src.slice(src.indexOf('function fakeDOM'),src.indexOf('const assert'))+';return fakeDOM;')();
const W0='2026-12-24';
let seed=12345; const rnd=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296;};
const pub=(t,u,v)=>({now:'2026-12-23 10:03:22',mode:'live',champion:'conductor',published_s:t,w0:W0,pos:null,atm:25000,health:{lag_s:.2},feed:'LIVE',
  blackout:{on:false,gaps_today:0},reconnects:0,conductor:{policy:'summit',features:['entry','plan','pressure']},trades:[],book:{capital:100000},lot_size:65,u,v,
  heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map(strike=>({rr,strike,ask:100,depth:1000})))});
function model(isObserver){
  const w={evidenceObserver:isObserver},factor={quality:1,value:60,detail:'known input',pending:false},facts={badges:[],tables:[],record:{n:1}};
  const roll=(span,key)=>{const q=[];let sum=0,last=-1;return s=>{ if(s.published_s!==last){last=s.published_s;q.push([s.published_s,s[key]]);sum+=s[key];
      while(q.length&&q[0][0]<=s.published_s-span){sum-=q.shift()[1];}}
    const full=q.length&&s.published_s-q[0][0]>=span-1; return {quality:full?1:Math.min(1,(s.published_s-q[0][0])/span)||0.01,value:Math.max(-100,Math.min(100,sum/q.length)),detail:'rolling',pending:false,facts};};};
  const st=roll(60,'u'), fl=roll(10,'v');
  w.ApexStocks=s=>st(s);
  w.ApexLevels=(_s,rr)=>({structure:{...factor,facts},anchor:{...factor,facts,forStrike:(k,display)=>({...factor,facts,matrix:display?{selected:k+' '+rr,rows:[],swings:{}}:undefined})}});
  let cache=null,cacheT=-1;
  w.ApexFlows=(s,rr,{strike,qty})=>{ if(cacheT!==s.published_s){cache=fl(s);cacheT=s.published_s;} return {position:{...factor,facts},sellers:{...factor,facts},flow:{...cache,ready:true,bidQty:1000,essential:1000>=qty,strike}};};
  new Function('window',read(ROOT+'insight-model.js'))(w);return w;
}
function panel(w,file){
  const js=read(file).replace('window.SessionPanel={','window.inject=p=>{saved=p;};window.tx=identity;window.SessionPanel={');
  new Function('window','document',js)(w,fakeDOM().document);return w.SessionPanel;
}
const packet=(w,m,s,f)=>JSON.parse(JSON.stringify({day:s.now.slice(0,10),version:1,at:s.published_s,tx:w.tx(s),journal:m.journal(),
  analysis:{counts:{}},candidates:f.candidates?[...f.candidates]:[],held:null,build:'171.1'}));
function run(name,{tabStart=0,dropTab=0,dropObs=0,T=600}){
  seed=777;
  const ow=model(true),obs=ow.ApexEvidence.create();
  const tN=model(false),uN=panel(tN,ROOT+'session-panel.js'),cN=tN.ApexEvidence.create();
  const tO=model(false),uO=panel(tO,SCR+'sp_new.js'),cO=tO.ApexEvidence.create();
  let u=40,v=40,n=0,keptN=0,keptO=0,maxd=0;
  for(let i=0;i<T*2;i++){
    const t=1798000000+i*.5; u+= (rnd()-.5)*8; v+=(rnd()-.5)*30; u=Math.max(-90,Math.min(90,u)); v=Math.max(-90,Math.min(90,v));
    const s=pub(t,u,v); const dT=rnd()<dropTab, dO=rnd()<dropObs;
    let g=null; if(!dO) g=obs.next(s,'CE',null);
    if(i*.5<tabStart||dT)continue;
    const fN=cN.next(s,'CE',25050), fO=cO.next(s,'CE',25050);
    if(!g||i%2)continue;                         // the observer writes the first publication of each second
    const p=packet(tN,obs,s,g); tN.inject(p); tO.inject(JSON.parse(JSON.stringify(p)));
    const a=uN.choose(s,fN,cN), b=uO.choose(s,fO,cO); n++;
    if(a.current===fN.current)keptN++; if(b.current===fO.current)keptO++;
    const x=g.candidates.get('NIFTY|OPT|'+W0+'|25050|CE'); if(x)maxd=Math.max(maxd,...x.rows.map((r,j)=>Math.abs((r.value??0)-(fN.current.rows[j].value??0))));
  }
  console.log(name.padEnd(62),'compared',String(n).padStart(4),'| tab detail kept: 185',(100*keptN/n).toFixed(1).padStart(5)+'%','| 184',(100*keptO/n).toFixed(1).padStart(5)+'%','| largest row-value gap',maxd.toExponential(2));
}
run('same stream from the same instant',{});
run('tab opened 30 s after the observer (10 min)',{tabStart:30});
run('tab opened 30 s after the observer (first 2 min only)',{tabStart:30,T:120});
run('tab misses 1% of publications (hidden/throttled tab)',{dropTab:.01});
run('observer misses 1% of publications',{dropObs:.01});
run('tab misses 0.1% of publications',{dropTab:.001});
