(()=>{
// Made-up examples in the shapes of view_example.json and BUILD.md, for pictures and tests. Shares: agent 05's callShares.
(function(root){
 const ID=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'],NM=['Market evidence','Option forecast','Market push','Day direction','Other books','Option chart','Option holding up','Past patterns','Next 2 minutes'],HELD=['conditions','books','desks'];
 const T0=1766554614.2;
 function view(x,o={}){const held=o.held!==false,on=x.map((v,i)=>[v,i]).filter(e=>e[0]!=null&&!(o.gone||[]).includes(e[1])),raw=on.reduce((s,e)=>s+e[0],0)*100/on.length,T=Math.round(raw)+0;
  const p=on.map(([v,i])=>{const e=100*v/on.length,f=Math.floor(e+1e-9);return {i,f,r:e-f};});let k=T-p.reduce((s,q)=>s+q.f,0);for(const q of [...p].sort((a,b)=>b.r-a.r))if(k>0){q.f++;k--;}
  const pts={};for(const q of p)pts[q.i]=q.f+0;const few=on.length<3,thin=on.filter(e=>Math.abs(e[0])>.05).length<=3,tone=few?'none':raw>=20?'for':raw<=-20?'against':'split';
  const rows=ID.map((id,i)=>({id,name:NM[i],points:pts[i]??((o.gone||[]).includes(i)?Math.round(100*x[i]/9):null),value:x[i],state:!held&&HELD.includes(id)?'none':(o.gone||[]).includes(i)?'old':x[i]==null?'waiting':'live',ageMs:(o.gone||[]).includes(i)?42000:420,counted:pts[i]!=null,say:''}));
  return {key:'k'+(held?'h':'f'),held,fill:held?T0:null,strike:o.strike??25500,side:o.side??'PE',expiry:'2026-12-29',at:o.at??T0+600,ageMs:o.ageMs??420,state:o.state??'live',total:raw,shown:(T>0?'+':T<0?'−':'')+Math.abs(T),word:o.word??(few?'TOO FEW ANSWERS':held?{for:'HOLD',split:'SPLIT',against:'AGAINST'}[tone]:{for:'TAKE',split:'NO CLEAR LEAD',against:'STAY AWAY'}[tone]),tone:o.tone??tone,
   answered:on.length,possible:held?9:6,thin,note:o.note??'',rows,sale:held?{net:o.net??2359,units:715,of:715,ageMs:900}:null,cost:held?{rs:612.6,points:.86}:null,avwap:[],stocks:{line:'Many stocks help · 95% of Nifty seen'},queue:{line:'Buyers lifting the ask'},levels:{price:25410,above:{at:25450,away:39.8},below:{at:25400,away:10.2},ageMs:420,line:'Room up 40'},other:held?null:{strike:o.strike??25500,side:(o.side??'PE')==='PE'?'CE':'PE',shown:'−31',word:'STAY AWAY',tone:'against'}};}
 const FOR=[.35,.62,.6,.75,.5,1,0,.33,-.5],SPLIT=[.07,-.24,.2,.75,-.33,0,0,.33,-.5],AGN=[-.32,-.6,-.6,-.75,.33,-1,-.5,0,.5];
 const waits=[{src:'apex_edge',side:'PE',points:25,text:'waits for a fall of 25 points',used:null},{src:'spot_orb45',side:'CE',points:165,text:'...',used:'PE'}],skipped=[{at:'11:01',src:'spot_orb45',side:'CE',strike:25450,why:'Price moved before the order'},{at:'10:41',src:'apex_edge',side:'PE',strike:25400,why:'Already in a trade'}];
 const trade=(o={})=>({status:'held',src:'apex_edge',strike:25500,side:'PE',expiry:'2026-12-29',lots:11,units:715,paid:136,now:140.1,netRs:2753,netPct:2.9,bestRs:10650,stop:122.4,stopKind:'option',stopEst:false,stopNifty:null,niftyToStop:null,targetNifty:null,niftyToTarget:null,best:151.2,target:163.2,floor:null,near:null,heldS:596,leavesInS:1204,fill:T0,ageMs:400,state:'live',waits,skipped,buysUntil:'14:45',receipt:null,today:{rs:1201,won:1,lost:1},...o});
 const receipt={text:'SOLD +₹20,810 · 25500 PUT · target · 17 min · best-price estimate',src:'apex_edge',strike:25500,side:'PE',rs:20810.4,at:'11:23:51',in:'11:06:54',detail:'bought 135.70, sold 165.25'};
 const flat=(o={})=>trade({status:'flat',src:null,strike:null,side:null,expiry:null,lots:null,units:null,paid:null,now:null,netRs:null,netPct:null,bestRs:null,stop:null,target:null,heldS:null,leavesInS:null,fill:null,...o});
 const fx=[.12,.3,null,.5,null,0,0,null,.5];
 root.STATES={
  start:[null,null],
  flat:[view(fx,{held:false}),flat()],
  signal:[view(fx.map((v,i)=>i==1?.9:v),{held:false}),trade({status:'pending',netRs:null,netPct:null,bestRs:null,fill:null,heldS:null,leavesInS:null,now:null,paid:null})],
  for:[view(FOR),trade({netRs:8260,netPct:8.4})],
  split:[view(SPLIT),trade()],
  against:[view(AGN),trade({netRs:-112432,netPct:-9.6,bestRs:240,now:124.2,near:'stop'})],
  target:[view(FOR),trade({now:161.5,netRs:17760,netPct:18.6,near:'target',floor:155.2})],
  index:[view(SPLIT),trade({src:'spot_orb45',stop:128.6,stopEst:true,stopNifty:25495.75,niftyToStop:32,target:null,targetNifty:25312.55,niftyToTarget:50.5,stopKind:'nifty',floor:null})],
  missing:[view(FOR,{gone:[1]}),trade()],
  eight:[view(FOR,{gone:[0],note:'−1: Market evidence left'}),trade({netRs:8260,netPct:8.4})],          // after a feed gap: the last answer stays, dated
  reload:[view(FOR.map((v,i)=>i?v:null)),trade({netRs:8260,netPct:8.4})],                              // page just opened: no answer from it yet
  five:[view([.35,-.4,null,null,0,1,null,0,null]),trade()],                                            // five answers, three take a side
  few:[view([.3,null,null,.5,null,null,null,null,null],{}),trade()],
  old8:[view(FOR,{ageMs:8000,tone:'none'}),trade({ageMs:8000})],
  lost:[view(FOR,{ageMs:92000,state:'old',word:'',tone:'none'}),trade({ageMs:92000,state:'old'})],
  paused:[view(FOR,{ageMs:14000,state:'paused',word:'HOLD',tone:'none'}),trade()],
  other:[view(FOR,{strike:25400}),trade()],
  sold:[view(fx,{held:false,strike:25450}),flat({status:'sold',src:'apex_edge',strike:25500,side:'PE',netRs:20810,receipt,today:{rs:18631,won:1,lost:0}})],
  last:[view(fx,{held:false,strike:25450}),flat({receipt,waits:waits.map(w=>({...w,points:8,text:'8 points away',used:false})),today:{rs:18631,won:2,lost:2}})],
  closed:[null,flat({status:'closed',receipt,today:{rs:18631,won:2,lost:2},buysUntil:null})],
  longname:[view(FOR.map(()=>1)),trade({src:'t28_ts',netRs:112432,bestRs:112432,netPct:112.5,lots:110,units:7150,near:'stop'})],
  shut:[null,flat({status:'closed',buysUntil:null,today:null,waits:[],skipped:[]})]};
 root.RIG={view,trade,flat,FOR,SPLIT,AGN,T0};
})(typeof window!=='undefined'?window:globalThis);
const real=window.ApexInsights,t0=performance.now(),cl=v=>Math.max(-1,Math.min(1,v));
window.ApexInsights={...real,view(){const r=real.view();if(!r||!r.held||!r.fill||r.state==='waiting')return r;const s=(performance.now()-t0)/1000,gone=s>9?[0]:[];
 const v=RIG.view(RIG.FOR.map((q,i)=>cl(q+.22*Math.sin(s/7+i)+.07*Math.sin(s/2+i))),{strike:r.strike,side:r.side,at:r.at,ageMs:r.ageMs,state:r.state,gone,note:gone.length&&s<19?'−1: Market evidence left':''});
 if(gone.length)v.rows[0]={...v.rows[0],ageMs:Math.round((s-9)*1000)};
 return {...v,key:r.key,fill:r.fill,expiry:r.expiry,sale:r.sale,cost:r.cost,stocks:r.stocks,queue:r.queue,levels:r.levels};}};
return 'nine made-up answers on the real page';})()
