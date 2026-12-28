// K3: bids for part of the quantity, the leave time near 15:00, a price that comes back in a data pause, a target passed, a reopened page after the sale.
import fs from 'node:fs';import {row,openEdge,ist} from './edge.mjs';import {charge,rupees} from '../../check/oracle.mjs';
const r=row('orb','10:14:00'),part=process.argv[2]||'EFGH',T=x=>Date.parse('2026-12-24T'+x+'+05:30')/1000,b=r.s,fee=(q,px)=>charge(q,q*px,true);
const f={...r.files,agree:null,trade_card:null};
const say=(n,p)=>console.log(`\n--- ${n}\n ${p.own} | ${p.leg} ${p.lots} | ${p.near} | ${p.time} | ${p.freshw}\n total ${p.total} ${p.wtext||p.alt} | ${p.count} | ${p.note} | ${p.since} | ${p.ends}\n money ${p.mlabel} ${p.mtag} ${p.rs} ${p.ma} ${p.mb} | ${p.mc} | ${p.md} | ${p.now} | ${p.stop} | ${p.labels} | ${p.target}\n head ${p.head} | ${p.strip}\n small ${p.small.join(' /// ')}`);
const pos=(o)=>{const q=o.qty??780,paid=o.paid??150;return {...b.pos,src:o.src??'apex_edge',qty:q,lots:q/65,entry:paid,fill_entry:paid,buy_fee:fee(q,paid),fill_in:'sweep',true_fill:true,last:o.last??paid,best_prem:paid,peak_pts:0,mark_stale:false,on_spot:false,stop_spot:null,target_spot:null,premium_stop_pct:10,premium_target_pct:20,hard_stop_pct:null,lock_pct:0,max_hold_s:1800,time_exit:'15:00',lock_armed:false,lock_floor:null,...o};};
if(part.includes('E'))for(const [name,src,at0,buy,exp,te] of process.env.E4?[['e4 expiry day','apex_edge','14:46:00','14:44:00','2026-12-24','15:00']]:[['e1 bought 14:44 with a 30 minute limit, sale at 15:00','apex_edge','14:46:00','14:44:00','2026-12-29','15:00'],['e2 the same at 14:59:30','apex_edge','14:59:30','14:44:00','2026-12-29','15:00'],['e3 an Opening range trade at 14:59:30','spot_orb45','14:59:30','14:20:00','2026-12-29','15:00'],['e4 expiry day','apex_edge','14:46:00','14:44:00','2026-12-24','15:00']]){
  const e=await openEdge({t:T(at0),items:r.items,files:{...f}});const s={...b,w0:exp,pos:pos({src,t_in:T(buy),time_in:buy,hold_s:T(at0)-T(buy),expiry:exp,key:`NIFTY|OPT|${exp}|25450|PE`,time_exit:te,max_hold_s:src==='apex_edge'?1800:null,last:152})};
  for(let i=0;i<3;i++){await e.feed(s,{ticks:[[28,152,151.9,152.1,65,65,1,null,90]]});await e.sleep(300);}say(name,await e.print());await e.close();}
if(part.includes('F')){                         // the page freezes the price while the account's own rules use the new one
  const e=await openEdge({t:r.t,items:r.items,files:{...f}}),t_in=r.t-400;let s={...b,pos:pos({t_in,time_in:ist(t_in).slice(11),hold_s:400,last:155})};
  for(let i=0;i<3;i++){await e.feed(s,{ticks:[[28,155,154.9,155.1,65,65,1,null,90]]});await e.sleep(300);}say('f1 before',await e.print());
  const bo={...b.blackout,on:true,why:'feed silent: no quote on any instrument for 4 s',exits_ok:true,for_s:3,resume_in:18};
  for(let i=0;i<14;i++){const px=155+i*.8;s={...s,blackout:bo,pos:{...s.pos,last:+px.toFixed(2),mark_stale:process.env.FRESH!=='1'}};await e.feed(s,{ticks:[[28,+px.toFixed(2),px-.1,px+.1,65,65,1,null,90]]});await e.sleep(480);}
  say('f2 seven seconds of new prices, last one '+(155+13*.8).toFixed(2)+', right profit '+rupees((155+13*.8-150)*780-fee(780,150)),await e.print());await e.pic('pause_new_prices');await e.close();}
if(part.includes('G')){                         // Nifty beyond the target while the sale waits
  const e=await openEdge({t:r.t,items:r.items,files:{...f}}),t_in=r.t-400,s={...b,pos:{...b.pos,t_in,time_in:ist(t_in).slice(11),hold_s:400,target_spot:25370,pending:true,last:170}};
  for(let i=0;i<3;i++){await e.feed(s,{ticks:[[28,170,169.9,170.1,65,65,1,null,90]]});await e.sleep(300);}say('g1 Nifty 25,364.4, target 25,370, put',await e.print());await e.close();}
process.exit(0);
