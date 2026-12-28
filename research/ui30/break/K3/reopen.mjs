// K3: the page is closed while a trade is held and opened again after its sale. node reopen.mjs
import fs from 'node:fs';import {row,openEdge,ist} from './edge.mjs';
const r=row('orb','10:14:00'),b=r.s,T=JSON.parse(fs.readFileSync('D:/ApexOptions/data/paper/2026-12-24.json','utf8')).conductor.trades;let t0=0;
const KEYS=['time_in','time_out','t_in','trigger_t','key','adjustment','rr','strike','lots','entry','exit','pnl_pts','pnl_rs','reason','capital_after','qty','hold_s','src','true_fill','fill_in','fill_out','fill_entry','fill_exit','buy_fee','fees_rs','net_rs','peak_pts'],pub=t=>Object.fromEntries(KEYS.filter(k=>t[k]!==undefined).map(k=>[k,t[k]]));
const e=await openEdge({t:r.t,items:r.items,files:r.files});for(let i=0;i<22;i++){await e.feed(b,{ticks:[[28,156,155.9,156.1,65,65,1,null,90]]});await e.sleep(300);}
const p=await e.print();console.log('before closing',ist(await e.now()).slice(11),p.total,p.wtext||p.alt,p.count,'|',p.rs,p.ma);
await e.js("window.dispatchEvent(new Event('pagehide'))");const store=await e.js('Object.fromEntries(Object.keys(localStorage).map(k=>[k,localStorage.getItem(k)]))');console.log('kept by the browser',Object.keys(store).map(k=>k+' '+store[k].length).join(', '));await e.close();
for(const [name,at] of [['opened 42 s after the sale','10:27:30'],['opened 50 minutes after the sale','11:17:00']]){
  const t=Date.parse('2026-12-24T'+at+'+05:30')/1000,e2=await openEdge({t,items:r.items,files:{...r.files,agree:null,trade_card:null},store}),s=structuredClone(b),two=[T[1],T[0]].map(pub),net=T[0].net_rs+T[1].net_rs;
  two[0].t_in=b.pos.t_in;s.pos=null;s.trades=two;s.conductor={...s.conductor,trades:two};s.book={...s.book,trades:2,wins:2,capital_exact:1e5+net,capital:Math.round(1e5+net),open:false,acct:{...s.book.acct,trades:2,wins:2,losses:0,net_rs:net,day_rs:net,close_rs:1e5+net}};
  for(let i=0;i<5;i++){await e2.feed(s);await e2.sleep(300);}const q=await e2.print();
  console.log('\n'+name,'\n ',q.name,'|',q.own,'|',q.leg,'|',q.lots,'|',q.time,'\n  total',q.total,q.wtext||q.alt,'|',q.count,'|',q.note,'|',q.since,'|',q.ends,'\n  axis',await e2.js("[...document.querySelectorAll('#liveCard .sct-x0,#liveCard .sct-x1')].map(e=>e.textContent).join(' to ')"),'\n  money',q.rs,q.ma,q.mb,'|',q.receipt);
  console.log("  debug",await e2.js("JSON.stringify([JSON.parse(localStorage.getItem(\"apex.liveCard.v1\")||\"null\")?.t,ApexTrade.view().receipt,ApexTrade.view().status])"));
  await e2.pic('reopen_'+at.replace(/:/g,''));await e2.close();}
process.exit(0);
