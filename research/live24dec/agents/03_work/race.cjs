// Calculation, not a recording: how often panels.js matchesFill() refuses a NEW trade card only because the page's last state is older.
// Card stamped M every 5 s (engine_main TRADECARD_EVERY_S), polled 1 s after the previous answer, state published every 0.5 s,
// delivery delay = evidence received-at while a trade was held.
const fs=require('fs'),rl=require('readline').createInterface({input:fs.createReadStream('D:/ApexOptions/data/evidence/2026-12-24.jsonl')});
const lat=[];let held=new Set();
rl.on('line',l=>{let r;try{r=JSON.parse(l)}catch{return}if(r.trade){lat.push(Math.max(0,r.received-r.at));held.add(Math.floor(r.at))}});
rl.on('close',()=>{const R=Math.random,pick=()=>lat[Math.floor(R()*lat.length)];let blank=0,ev=0,T=200000,refused=false,t=R();
 const pub=[];for(let x=R()*.5;x<T;x+=.5)pub.push([x,x+pick()]);let i=0,seen=-1;const phase=R()*5;
 while(t<T-5){while(i<pub.length&&pub[i][1]<=t){seen=Math.max(seen,pub[i][0]);i++}
  const made=Math.floor((t-.05-phase)/5)*5+phase;const bad=made>seen;const dt=1+.02;if(bad){blank+=dt;if(!refused)ev++}refused=bad;t+=dt}
 console.log('held seconds',held.size,'blank share',(100*blank/T).toFixed(1)+'%','flashes per minute',(60*ev/T).toFixed(1),'=> seconds today',Math.round(held.size*blank/T))});
