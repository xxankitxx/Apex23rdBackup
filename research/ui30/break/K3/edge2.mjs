// K3: made-up cases through the page's own socket, files and drawing. Each case is a new purchase, so nothing is carried over. node edge2.mjs [name part]
import fs from 'node:fs';import {row,openEdge,ist} from './edge.mjs';import {charge,rupees} from '../../check/oracle.mjs';
const r=row('orb','10:14:00'),only=process.argv[2]||'',D='2026-12-24',num=Number.isFinite;
const e=await openEdge({t:r.t,items:r.items,files:{...r.files,agree:null,trade_card:null}});
const cost=(q,px,buy)=>charge(q,q*px,buy);let n=0;const out=[];
const fee=(q,px)=>cost(q,px,true);
// a position with exact money: src, strike, side, units, entry (rule price), paid, last
async function held(name,o,opt={}){
  if(only&&!name.includes(only))return;n++;const at=await e.now(),b=r.s,q=o.qty??780,paid=o.paid??150,last=o.last,t_in=at-(o.held??600),k=o.strike??25450,side=o.side??'PE',exp=o.expiry??b.w0;
  const pos={...b.pos,src:o.src??'apex_edge',key:`NIFTY|OPT|${exp}|${k}|${side}`,strike:k,rr:side,expiry:exp,lots:q/65,qty:q,entry:o.entry??paid,fill_entry:paid,buy_fee:fee(q,paid),t_in,time_in:ist(t_in).slice(11),hold_s:Math.floor(at-t_in),last,best_prem:o.best??Math.max(last??0,o.entry??paid),peak_pts:0,true_fill:true,fill_in:o.fill_in??'sweep',mark_stale:false,
    ...(o.src==='spot_orb45'?{}:{on_spot:false,stop_spot:null,target_spot:null,premium_stop_pct:10,premium_target_pct:20,hard_stop_pct:null,lock_pct:0,max_hold_s:1800,time_exit:'15:00',lock_armed:false,lock_floor:null}),...(o.pos||{})};
  for(const z of ['net_rs','net_pct','live_rs'])delete pos[z];
  const s={...b,pos,...(o.w0?{w0:o.w0}:{}),heroes:(b.heroes||[]).map(h=>h.strike===k&&h.rr===side?{...h,bid:last!=null?+(last-.1).toFixed(2):null,ask:last!=null?+(last+.1).toFixed(2):null,...(o.hero||{})}:h),...(o.s||{})};
  if(o.fn)o.fn(s);
  if(opt.files)Object.assign(e.files,opt.files(s,at));
  for(let i=0;i<(opt.times??3);i++){await e.feed(s,{ticks:o.noTick||last==null?null:[[pos.id,last,last-.1,last+.1,65,65,1,null,90]]});await e.sleep(330);}
  const p=await e.print(),net=last==null?null:(last-paid)*q-fee(q,paid),must={rs:rupees(net),pct:net==null?null:(100*net/(paid*q)).toFixed(3)+' %'};
  out.push([name,p,must]);console.log(`\n--- ${name}`);console.log(` ${p.name} | ${p.own} | ${p.leg} | ${p.lots} | ${p.near} | ${p.time} | ${p.freshw}`);console.log(` money: ${p.rs} ${p.ma} | ${p.mb} | ${p.mc} | ${p.md}   MUST ${must.rs} ${must.pct}`);
  console.log(` bar: ${p.stop} | ${p.labels} | ${p.now} | ${p.target}`);console.log(` score: ${p.total} ${p.wtext||p.alt} | ${p.count} | ${p.note} | ${p.plus} ${p.minus} | ${p.since} | ${p.ends}`);console.log(` tiles: ${p.tiles}`);console.log(` head: ${p.head} || ${p.small[0]}`);
  if(opt.pic)await e.pic(opt.pic,opt.clip);return p;
}
const L=1e5;
await held('01 plus nothing: last gives a profit of 0.3 rupees',{qty:780,paid:150,last:150+(fee(780,150)+.3)/780});
await held('02 minus zero: a loss of 0.3 rupees',{qty:780,paid:150,last:150+(fee(780,150)-.3)/780});
await held('03 per cent just under zero (-0.04)',{qty:780,paid:150,last:149.95+(fee(780,150))/780});
await held('04 a loss larger than a lakh',{qty:7800,paid:150,last:134.2},{pic:'edge_lakh'});
await held('05 a loss larger than ten lakh',{qty:78000,paid:150,last:135.05});
await held('06 2,015 units (31 lots)',{qty:2015,paid:150,last:161.3});
await held('07 one lot',{qty:65,paid:150,last:151});
await held('08 option at 3 rupees',{qty:13000,paid:3.35,last:3.05},{pic:'edge_three'});
await held('09 option paid 3 rupees, now 0.50 (stop far above the price)',{qty:13000,paid:3.35,last:.5},{pic:'edge_half'});
await held('10 option at 1,250 rupees',{qty:65,paid:1250,last:1301.5,strike:24200});
await held('11 option at 2,050 rupees (written like a Nifty level?)',{qty:65,paid:2050,last:2101.5,strike:23400});
await held('12 missing price: no tick, no last',{qty:780,paid:150,last:null,noTick:true,pos:{last:null,mark_stale:true}});
await held('13 price stale (mark_stale) with a last',{qty:780,paid:150,last:156,noTick:true,pos:{mark_stale:true}});
await held('14 fill price unknown',{qty:780,paid:150,last:156,pos:{true_fill:false,fill_entry:null,buy_fee:null}});
await held('15 locked floor, price above it',{src:'spot_orb45',qty:780,paid:149.9,entry:150.55,last:172.4,best:186.4,pos:{lock_armed:true,lock_floor:167.76,best_prem:186.4}},{pic:'edge_lock'});
await held('16 locked floor, price a paisa above',{src:'spot_orb45',qty:780,paid:149.9,entry:150.55,last:167.8,best:186.4,pos:{lock_armed:true,lock_floor:167.76,best_prem:186.4}});
await held('17 locked floor, price below it (sale due)',{src:'spot_orb45',qty:780,paid:149.9,entry:150.55,last:166.2,best:186.4,pos:{lock_armed:true,lock_floor:167.76,best_prem:186.4}});
await held('18 locked floor below the price paid',{src:'spot_orb45',qty:780,paid:169.9,entry:150.55,last:171.4,best:186.4,pos:{lock_armed:true,lock_floor:167.76,best_prem:186.4}});
await held('19 held 0 seconds',{qty:780,paid:150,last:150,held:0});
await held('20 a minute from its 30 minutes',{qty:780,paid:150,last:150,held:1741});
await held('21 past its 30 minutes (sale waits for a price)',{qty:780,paid:150,last:150,held:1830,pos:{pending:true}});
await held('22 expiry day: the contract ends today',{qty:780,paid:150,last:156,expiry:D,w0:D,s:{w1:'2026-12-29'},held:60},{pic:'edge_expiry'});
await held('23 the engine did not give a quantity of whole lots',{qty:800,paid:150,last:156});
console.log('\nerrors',JSON.stringify([...new Set(e.errors)].slice(0,8)));fs.writeFileSync('run/edge2.json',JSON.stringify(out,null,1));await e.close();process.exit(0);
