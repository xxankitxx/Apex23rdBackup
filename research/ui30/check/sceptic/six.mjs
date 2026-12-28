// The untouched page's own score module over a stretch of a tape (every publication carries the histories; the numbers are taken once a second).
//   node six.mjs TAPE FROM TO MEASURE_FROM OUT [old|new]
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {createRequire} from 'node:module';import {feed,clock,hms,ROOT} from './feed.mjs';
if(!process.env.NORMAL)os.setPriority(os.constants.priority.PRIORITY_BELOW_NORMAL);process.on('exit',()=>console.log('processor',((process.cpuUsage().user+process.cpuUsage().system)/1e6).toFixed(1),'s'));
const [name,from,to,mfrom,out,page='old']=process.argv.slice(2),STATIC=page==='old'?path.join(ROOT,'research/ui30/build/static_before'):path.join(ROOT,'apex/static'),require=createRequire(import.meta.url);
global.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model','research'])require(path.join(STATIC,'insight-'+n+'.js'));
const E=window.ApexEvidence,calc=E.create();window.niftyBreadth=[];
const list=/,|^\d\d:\d\d:\d\d$/.test(mfrom)&&process.env.ONLY?new Set(mfrom.split(',').map(hms)):null,T=list?0:hms(mfrom),rows=[];let sec=0,n=0;const began=Date.now();
for(const {t,s,files} of feed(name,hms(from),hms(to))){
  if(process.env.HZ==='1'&&t%1&&!(list&&list.has(Math.floor(t))))continue;            // one publication a second is enough for the histories
  n++;const b=files.nifty_breadth;if(b&&window.niftyBreadth[0]?.made!==b.made)window.niftyBreadth=[b,...window.niftyBreadth.filter(x=>x.made!==b.made)].sort((x,y)=>y.made-x.made).slice(0,3);
  window.apexSideWatch=files.side_watch;
  const p=s.pos,mine=v=>p&&v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.001?v:null;
  const data={side:files.side_watch,hold:files.premium_hold,agree:mine(files.agree),card:mine(files.trade_card),lab:files.forecast_lab};window.apexPanelData=data;
  const q=Math.floor(t),full=q!==sec&&(list?list.has(q):t>=T-1);sec=q;
  const r=calc.next(s,'CE',null,undefined,undefined,!full);if(!full||t<T)continue;
  const pick=a=>a?{side:a.side,strike:a.strike,net:a.net,coverage:a.coverage,score:a.score,grade:a.grade,rows:a.rows?.map(x=>[x.points,x.quality])}:null;
  const call=a=>{const c=E.callTotal(s,a,data);return {total:c.total,n:c.n,of:c.of,bucket:c.bucket,x:Object.fromEntries(c.rows.map(z=>[z.id,z.x??null]))};};
  rows.push({t,held:p?p.key:null,six:[pick(r.current),pick(r.other)].filter(Boolean),call:[call(r.current),r.other&&call(r.other)].filter(Boolean)});
}
fs.writeFileSync(out,JSON.stringify(rows));console.log(name,page,'version',E.CALL.version,n,'publications',rows.length,'seconds kept',((Date.now()-began)/1000).toFixed(1),'s; recovery',JSON.stringify(calc.recovery()));
