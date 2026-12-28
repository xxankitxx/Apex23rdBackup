// K3: the near-stop sign at 11:08:13 on the losing trade: the engine's own word on the tape, the page, the repaired copy
import {row,openEdge} from './edge.mjs';
for(const t of (process.argv[2]||'11:08:13,11:08:20,11:08:45,11:09:10').split(',')){const r=row('loss',t),v=r.s.voice||{},h=v.hold||{};console.log('\n'+t,'last',r.s.pos.last,'| engine: level',h.level,'near',JSON.stringify(h.near),'exits',JSON.stringify((h.exits||[]).map(x=>[x.kind,x.px??x.spot??x.at,x.away_px??x.away_spot])).slice(0,200),'line',JSON.stringify(h.line||h.text||'').slice(0,120));
  const e=await openEdge({t:r.t,items:r.items,files:{...r.files,agree:null,trade_card:null}});for(let i=0;i<4;i++){await e.feed(r.s,{ticks:[[r.s.pos.id,r.s.pos.last,r.s.pos.last-.1,r.s.pos.last+.1,65,65,1,null,90]]});await e.sleep(350);}
  const p=await e.print();console.log('  page:',p.own,p.leg,'near sign ['+p.near+'] |',p.now,'|',p.stop,'| voice pill',await e.js("[...document.querySelectorAll('.v-near,.v-hold')].map(x=>x.textContent.trim()+(x.getClientRects().length?' (seen)':' (hidden)')).join(' || ')"));await e.close();}
process.exit(0);
