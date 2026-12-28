// What the REAL observer recorded on 24 Dec for every held second: its six-row reading, and the nine-reading call where it kept one
// (only at the moments of a trade). Read line by line, a text test first, so the 70 MB file is never held whole.
//   node recorded.mjs   -> recorded_24dec.json
import fs from 'node:fs';import rl from 'node:readline';import path from 'node:path';import {fileURLToPath} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url)),SRC=path.resolve(HERE,'../../../../data/evidence/2026-12-24.jsonl');
let lines=0,held=0;const rows=[],marks=new Map();
for await(const l of rl.createInterface({input:fs.createReadStream(SRC,{highWaterMark:1<<20})})){
  lines++;const flat=l.includes('"trade":null');if(flat&&!l.includes('"stages":[['))continue;
  let r;try{r=JSON.parse(l);}catch{continue;}
  if(r.trade)held++;
  if(r.trade)rows.push([r.at,r.trade[0],r.trade[1],r.reading?.[0],r.reading?.[1],r.reading?.[2],!!r.halted]);
  for(const [id,st] of r.stages||[])for(const [k,v] of Object.entries(st))if(v?.call)marks.set(id+'/'+k,{id,stage:k,at:v.at,call:v.call});
}
fs.writeFileSync(path.join(HERE,'recorded_24dec.json'),JSON.stringify({from:'data/evidence/2026-12-24.jsonl',lines,held,rows,marks:[...marks.values()]}));
console.log({lines,held,marks:marks.size});
