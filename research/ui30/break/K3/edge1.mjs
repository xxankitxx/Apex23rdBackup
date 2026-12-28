import {row,openEdge} from './edge.mjs';
const r=row('orb','10:14:00'),e=await openEdge({t:r.t,items:r.items,files:r.files});
for(let i=0;i<8;i++){await e.feed(r.s,{ticks:[[r.s.pos.id,r.s.pos.last,153.4,153.5,65,65,1,null,90]]});await e.sleep(400);}
console.log(JSON.stringify(await e.print(),null,1));console.log(e.errors.slice(0,6));await e.pic('edge_first');await e.close();process.exit(0);
