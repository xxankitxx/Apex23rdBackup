// loss5.jsonl ({t,s,f} a line) -> two lines a publication: {"t","held","f": changed side files} and the publication's own JSON.  node prep.mjs IN OUT
import fs from 'node:fs';import {lines} from './lines.mjs';const [a,b]=process.argv.slice(2),out=fs.openSync(b,'w'),last={};let n=0;
for(const l of lines(a)){
  const r=JSON.parse(l),f={};for(const k in r.f){const j=JSON.stringify(r.f[k]);if(last[k]!==j){last[k]=j;f[k]=j;}}
  fs.writeSync(out,JSON.stringify({t:r.s.published_s,now:r.s.now,held:!!r.s.pos,f})+'\n'+JSON.stringify(r.s)+'\n');n++;
}
console.log(n,'publications');
