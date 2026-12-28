import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';
import {patch} from '../../rig/patch.mjs';
const T='D:/ApexOptions/research/ui30/rig/tape/',ist=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
for(const name of ['apex','ce','loss','orb']){
  const h=JSON.parse(fs.readFileSync(path.join(T,name,'head.json'),'utf8'));
  console.log(name,h.day,ist(h.start),ist(h.end),'hz',h.hz,'minutes',h.minutes[0][1],h.minutes.at(-1)[1]);
  for(const t of h.trades)console.log('   ',t.src,t.strike,t.rr,'qty',t.qty,'in',ist(t.t_in),'at',t.entry,'out',ist(t.t_out),'at',t.exit,'|',(t.reason||'').slice(0,80));
}
