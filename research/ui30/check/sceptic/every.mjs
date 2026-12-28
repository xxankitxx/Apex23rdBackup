// Every second of one tape: the calculator (with its memory) against the original score module and against my own plain version of the agreed rules.
//   node every.mjs TAPE [from] [to] [step in seconds, 1 to 4]
import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {createRequire} from 'node:module';import {feed,clock,hms,ROOT} from './feed.mjs';import {expected} from '../oracle.mjs';
const STEP=+process.argv[5]||1;
const TAPES={apex:['09:28:40','09:46:20'],orb:['09:59:50','10:27:30'],loss:['11:06:30','11:12:30'],ce:['11:52:00','12:16:50']},name=process.argv[2],[a,b]=[process.argv[3]||TAPES[name][0],process.argv[4]||TAPES[name][1]];
const require=createRequire(import.meta.url),STATIC=path.join(ROOT,'research/ui30/build/static_before');global.window={};for(const n of ['levels','stocks','flows','model','research'])require(path.join(STATIC,'insight-'+n+'.js'));const E=window.ApexEvidence;
const secs=new Map();for(const r of JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')).secs)secs.set(Math.floor(r[0])+'|'+r[1],r);
const LEAN={'no lean':0,'slight lean up':.2,'slight lean down':-.2,'clear lean up':.6,'clear lean down':-.6},bad={},ex={},miss=(k,...x)=>{bad[k]=(bad[k]||0)+1;if((ex[k]||=[]).length<4)ex[k].push(x.join(' '));};
let mem=null,n=0,held=0,noSix=0,w=null,trail=null,floorSeen=0,saleSeen=0,saleOld=0,unread=0,words={},changes=0,lastWord=null,labChanged=0;
for(const {t,s,files} of feed(name,hms(a),hms(b))){
  if(t%1||Math.floor(t)%STEP)continue;n++;const p=s.pos,o=p&&(secs.get(Math.floor(t)+'|'+p.key)||secs.get(Math.floor(t)-1+'|'+p.key));
  const lab=files.forecast_lab&&structuredClone(files.forecast_lab),way=lab?.plain?.rows?.[0]?.text,hit=Object.keys(LEAN).find(k=>way?.toLowerCase().includes(k));if(lab)lab.path=hit===undefined?[]:[{h:60,mu:9*-Math.sign(LEAN[hit]),sd:1},{h:120,mu:LEAN[hit]*3,sd:3}];
  if(p&&!o)noSix++;const net=o?.[4][0],coverage=o?.[4][1],six=o&&net!=null?{net,coverage,at:t,strike:p.strike,side:p.rr}:undefined;
  const e=expected(s,{...files,forecast_lab:lab,six},t*1000,mem),f=e.fields;mem=e.memory;
  if(!p){w=trail=null;continue;}held++;
  const mine=v=>v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.001?v:null,c=E.callTotal(s,{side:p.rr,strike:p.strike,net,coverage},{side:files.side_watch,hold:files.premium_hold,agree:mine(files.agree),card:mine(files.trade_card),lab:files.forecast_lab});
  // 1 readings and total
  for(const r of e.rows){const u=c.rows.find(z=>z.id===r.id).x??null;if((u===null)!==(r.value===null)||u!==null&&Math.abs(u-r.value)>1e-9)miss('reading '+r.id,clock(t),u,r.value,r.state,r.why);}
  if(Math.abs((c.total??0)-(f.total.value??0))>1e-6||c.n!==f.answered.value)miss('total',clock(t),c.total,f.total.value,c.n,f.answered.value);
  const T=c.total;if(T==null||c.n<3){continue;}
  // 2 printed whole number and the nine points
  let P=Math.round(T)+0;if(Math.abs(T)<20&&Math.abs(P)>=20)P=19*Math.sign(P);if(P!==f.printed.value&&Math.abs(Math.abs(T%1)-.5)>1e-9)miss('printed',clock(t),T,P,f.printed.value);
  const sum=e.rows.reduce((q,r)=>q+(r.points??0),0);if(sum!==f.printed.value)miss('points sum',clock(t),sum,f.printed.value);
  for(const r of e.rows)if(r.value!==null&&Math.abs(r.points-100*r.value/c.n)>1.000001)miss('one point share',clock(t),r.id,r.points,100*r.value/c.n);
  // 3 the steady word, my own way: list of moments since the total last left the shown word's band
  const raw=T>=20?'HOLD':T<=-20?'AGAINST':'SPLIT';
  if(!w||w.id!==p.t_in||t-w.at>5)w={id:p.t_in,show:raw,out:null,to:null};else if(raw===w.show){w.out=null;w.to=null;}else{if(w.to!==raw){w.to=raw;w.out=t;}const line=w.show==='HOLD'?20-T:w.show==='AGAINST'?T+20:raw==='HOLD'?T-20:-20-T;if(line>=5-1e-9||t-w.out>=10){w.show=raw;w.out=null;w.to=null;}}
  w.at=t;if(w.show!==f.word.value)miss('word',clock(t),T.toFixed(2),w.show,f.word.value);if(lastWord!==w.show){changes++;lastWord=w.show;}words[w.show]=(words[w.show]||0)+1;
  // 4 the line since the purchase
  if(!trail||trail.id!==p.t_in)trail={id:p.t_in,all:[]};trail.all.push([t,T]);const v=trail.all.map(q=>q[1]);if(Math.abs(v[0]-f.atPurchase.value)>1e-6||Math.abs(Math.min(...v)-f.lowest.value)>1e-6||Math.abs(Math.max(...v)-f.highest.value)>1e-6)miss('since purchase',clock(t),v[0],f.atPurchase.value,Math.min(...v),f.lowest.value,Math.max(...v),f.highest.value);
  const m=trail.all.filter(q=>q[0]<=t-60).at(-1),mv=m?T-m[1]:null;if((mv===null)!==(f.moveMinute.value===null)||mv!==null&&Math.abs(mv-f.moveMinute.value)>1e-6)miss('last minute',clock(t),mv,f.moveMinute.value);
  // 5 money, floor, time
  if(Math.abs((p.last-p.fill_entry)*p.qty-p.buy_fee-f.netRs.value)>.005)miss('net',clock(t),f.netRs.value);if(Math.abs(100*((p.last-p.fill_entry)*p.qty-p.buy_fee)/(p.fill_entry*p.qty)-f.netPct.value)>1e-6)miss('percent',clock(t));
  if(p.lock_armed){floorSeen++;const fl=Math.round(p.best_prem*90)/100;if(Math.abs(fl-f.floor.value)>.011||f.stopKind.value!=='floor')miss('floor',clock(t),p.best_prem,fl,f.floor.value,f.stopKind.value);}else if(f.floor.value!==null)miss('floor too early',clock(t));
  if(Math.abs(f.heldS.value-(t-p.t_in))>1e-6)miss('held',clock(t));const end=Math.min(p.max_hold_s?p.t_in+p.max_hold_s:9e12,Date.parse('2026-12-24T'+p.time_exit+':00+05:30')/1000);if(Math.abs(f.leavesInS.value-(end-t))>1e-6)miss('leaves',clock(t),f.leavesInS.value,end-t);
  if(f.saleNet.value!==null){saleSeen++;if(f.saleFresh.value===false)saleOld++;if(f.saleNet.value>f.netRs.value+3500)miss('sale far above net',clock(t),f.saleNet.value.toFixed(0),f.netRs.value.toFixed(0),f.saleNet.ageMs);}else unread++;
  for(const k of e.checks)miss('own check',clock(t),k);
}
console.log(name,a,b,'every',STEP,'s',{seconds:n,cpu_s:Math.round((process.cpuUsage().user+process.cpuUsage().system)/1e6),held,noSix,words,wordChanges:changes,floorSeconds:floorSeen,saleRead:saleSeen,saleOlderThan3s:saleOld,saleNotRead:unread},'differences',bad);for(const k in ex)console.log(' ',k,'\n     '+ex[k].join('\n     '));
