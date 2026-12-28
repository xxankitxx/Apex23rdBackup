// Which lines collect tests? Every settled test of the futures chart, by the names standing on the level at that second.
//   node who_tested.mjs <day> <file> <switches>
import {input,loadLean,play} from './lean.mjs';
const [,,dd,f,sw]=process.argv,I=input(dd),seen=new Set(),by=new Map(),fam=n=>/OI /.test(n)?'open-interest line':n.replace(/^AVWAP.*/,'AVWAP');
play(I,()=>loadLean(f,{sw:JSON.parse(sw)}),(r,p,t,w)=>{if(w||!r.d)return;for(const z of r.d.zones)for(const x of [...z.reactions,...z.fails]){if(seen.has(x))continue;seen.add(x);
  const k=[...new Set([...z.src.keys()].map(fam))].sort().join(' + ')||'no line left',v=by.get(k)||[0,0,0];v[x.kind==='timeout'?2:x.kind?1:0]++;by.set(k,v);}});
const all=[...by],only=all.filter(([k])=>k==='open-interest line'),withOI=all.filter(([k])=>/open-interest/.test(k)&&k!=='open-interest line'),sum=l=>l.reduce((a,[,v])=>a+v[0]+v[1]+v[2],0);
console.log(dd,f.split('/')[1]||f,sw,'settled tests',seen.size,'| on an open-interest line alone',sum(only),'(held/broke/no answer',(only[0]?.[1]||[0,0,0]).join('/')+')','| on one that shares its level',sum(withOI));
console.log('   ',all.sort((a,b)=>sum([b])-sum([a])).slice(0,9).map(([k,v])=>k+' '+v.join('/')).join(' · '));
