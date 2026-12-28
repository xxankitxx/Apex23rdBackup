// K3: one silence of seven seconds on an otherwise unchanged market: the total must come back as it was. STATIC=... node silence.mjs [label]
import {row,openEdge,ist} from './edge.mjs';const label=process.argv[2]||'as it is',r=row('orb','10:14:00'),b=r.s;let off=0,t0=0;const tabNow=()=>r.t+(Date.now()-t0)/1000;
const f=r.files,stamp=(x)=>()=>({...x,made:Math.floor(tabNow()),...(x.t&&typeof x.t==='string'&&x.t.length===5?{t:ist(tabNow()).slice(11,16)}:{})});
const e=await openEdge({t:r.t,items:r.items,files:{...f,agree:stamp(f.agree),trade_card:stamp(f.trade_card),side_watch:stamp({...f.side_watch,puts:'clear'}),premium_hold:()=>({...f.premium_hold,t:ist(tabNow()).slice(11,16)}),forecast_lab:null}});t0=Date.now()-1000*(await e.now()-r.t);
const s=structuredClone(b),seen=[];const one=async()=>{await e.feed(s,{ticks:[[28,156,155.9,156.1,65,65,1,null,90]]});await e.sleep(250);const p=await e.print();const x=[p.total,p.wtext||p.alt,p.count,p.note,p.ends].join(' | ');if(seen.at(-1)!==x){seen.push(x);console.log(ist(await e.now()).slice(11),x);}return p;};
console.log('=== '+label);for(let i=0;i<34;i++)await one();
for(let k=0;k<3;k++){console.log('--- silence '+(k+1));await e.sleep(7200);const p=await e.print();console.log('   in it: '+p.total+' '+(p.wtext||p.alt)+' | '+p.count+' | '+p.note);for(let i=0;i<14;i++)await one();}
const p=await e.print();console.log('at the end: '+p.since+' | '+p.ends+' | '+p.md+' | '+p.mc);await e.close();process.exit(0);
