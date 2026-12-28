import fs from 'node:fs';import {expected} from '../../oracle.mjs';
const clock=(t,d)=>`${d} ${new Date((t+19800)*1000).toISOString().slice(11,19)}`;let n=0;const bad={},ex={};const miss=(k,...a)=>{bad[k]=(bad[k]||0)+1;if((ex[k]||=[]).length<4)ex[k].push(a.join(' '));};let nearN=0,calcNear=0;
for(const c of JSON.parse(fs.readFileSync('hold_cases.json','utf8'))){let mem=null;
  for(const x of c.steps){n++;const pos={...c.pos,last:x.px,g:c.delta==null?{}:{delta:c.delta},spot_now:x.spot,lock_armed:x.lock!=null,lock_floor:x.lock,time_exit:x.exits.find(q=>q.kind==='TIME')?.at};
    const s={mode:'paper',now:clock(x.t,c.day),published_s:x.t,phase:'CTS',feed:'LIVE',health:{lag_s:.2},w0:'2026-12-29',spot:x.spot,atm:25400,lot_size:65,flatten_at:'15:40',pos,trades:[],voice:{t:x.t},heroes:[]};
    const e=expected(s,{},null,mem);mem=e.memory;const f=e.fields,by=k=>x.exits.find(q=>q.kind===k),dl=c.delta==null?.5:Math.abs(c.delta);
    const stops=x.exits.filter(q=>['SL','LOCK','SPOT_STOP'].includes(q.kind)).map(q=>q.away_px??q.away_spot*dl),tg=x.exits.filter(q=>['TARGET','SPOT_TARGET'].includes(q.kind)).map(q=>q.away_px??q.away_spot*dl);
    if(stops.length&&Math.abs(Math.min(...stops)-f.stopAway.value)>.06)miss('stop distance',Math.min(...stops),f.stopAway.value,JSON.stringify(x.exits));
    if(tg.length?Math.abs(Math.min(...tg)-f.targetAway.value)>.06:f.targetAway.value!==null)miss('target distance',tg,f.targetAway.value);
    const want={SL:'option',LOCK:'floor',SPOT_STOP:'nifty'},least=x.exits.filter(q=>want[q.kind]).sort((a,b)=>(a.away_px??a.away_spot*dl)-(b.away_px??b.away_spot*dl));if(least.length&&want[least[0].kind]!==f.stopKind.value&&Math.abs((least[1]?.away_px??least[1]?.away_spot*dl)-(least[0].away_px??least[0].away_spot*dl))>.06)miss('stop kind',least[0].kind,f.stopKind.value);
    const time=[x.exits.find(q=>q.kind==='CLOCK')?.left_s,Date.parse(`${c.day}T${pos.time_exit}:00+05:30`)/1000-x.t].filter(q=>q!=null);if(Math.abs(Math.max(0,Math.min(...time))-f.leavesInS.value)>1.01)miss('time left',Math.min(...time),f.leavesInS.value);
    const gaps=[...stops,...tg],g=Math.min(...gaps),lim=.04*c.pos.entry,edge=Math.abs(g-lim)<.06;if(!edge&&(g<=lim)!==(f.near.value!==null))miss('near now',g,lim,f.near.value);
    const clockNear=(x.exits.find(q=>q.kind==='CLOCK')?.left_s??9e9)<300;if(x.level==='NEAR')nearN++;if(f.nearSteady.value)calcNear++;x.skip=clockNear;if(!clockNear&&(x.level==='NEAR')!==(f.nearSteady.value!==null))miss('near after 10 s',clock(x.t,''),x.level,f.nearSteady.value,'gap',g.toFixed(2),'limit',lim.toFixed(2));
  }}
console.log(n,'publications; engine says NEAR in',nearN,', calculator in',calcNear,'; differences',bad);for(const k in ex)console.log(' ',k,'\n     '+ex[k].join('\n     '));
