// Break the installed lag fix: the real insight-model.js with stub factors, real today lag values shifted to a slower clock.
const fs=require('fs'),path=require('path'),R='D:/ApexOptions/';
const src=fs.readFileSync(R+'apex/static/insight-model.js','utf8');
function model(){let breaks=0;const w={},f={quality:1,value:85,detail:'x',pending:false};
  w.ApexStocks=()=>f;w.ApexStocks.interrupt=()=>{breaks++;};
  w.ApexLevels=()=>({structure:f,anchor:{...f,forStrike:()=>f}});
  w.ApexFlows=(s,rr,{strike,qty})=>({position:f,sellers:f,flow:{...f,ready:true,bidQty:1000,essential:true,strike}});
  new Function('window',src)(w);return {w,breaks:()=>breaks};}
const pub=(t,lag)=>({now:'2026-12-24 13:00:00',mode:'live',champion:'conductor',published_s:t,w0:'2026-12-29',pos:null,atm:25000,health:{lag_s:lag},feed:'LIVE',blackout:{on:false},
  conductor:{policy:'pair',features:[]},trades:[],book:{capital:100000},lot_size:65,heroes:['CE','PE'].flatMap(rr=>[24950,25000,25050].map(strike=>({rr,strike,ask:100,depth:1000})))});
const idx=JSON.parse(fs.readFileSync(R+'research/live24dec/agents/04_work/idx_p2.json'));
function run(shift,eng=.12){const m=model(),e=m.w.ApexEvidence.create();let i=0,hid=0,n=0,flips=0,prev=null;
  for(let s=1798097100;s<1798100700;s++){while(i+1<idx.length&&idx[i+1][0]<=s+eng+ (s%7)*.03)i++;
    const lag=Math.round((idx[i][1]-shift)*10)/10,r=e.next(pub(s+.4,lag),'CE').current.score===null;n++;hid+=r;if(prev!==null&&r!==prev)flips++;prev=r;}
  return `${n} s: hidden ${hid} (${Math.round(100*hid/n)}%), on/off flips ${flips}, history breaks ${m.breaks()}`;}
for(const x of [0,2,3.4,3.7,4,4.5])console.log('clock slow by',(1.96+x).toFixed(2),'s ->',run(x));
for(const x of [-5,-5.6,-6,-6.5])console.log('clock FAST by',(-x-1.96).toFixed(2),'s ->',run(x));
const m=model(),e=m.w.ApexEvidence.create(),b0=m.breaks();for(let i=0;i<100;i++)e.next(pub(1798097100+i,.5),'CE');const b1=m.breaks();e.next(pub(1798097200,null),'CE');console.log('ONE null lag reading: score hidden, history breaks',m.breaks()-b1);
