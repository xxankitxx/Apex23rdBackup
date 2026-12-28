// K4: node analyse.mjs TAG [rows|issues|first]  -> compact print of a survey's measurements
import fs from 'node:fs';
const tag=process.argv[2],what=process.argv[3]||'issues';
const L=n=>{try{return JSON.parse(fs.readFileSync(`logs/${tag}_${n}.json`,'utf8'));}catch{return null;}};
const c=L('closed'),o1=L('open1'),oa=L('openall'),ob=L('openall2');
if(what==='first'){console.log(c.count,c.docH);console.log(c.firstText.join(' | '));console.log(JSON.stringify(c.regions,null,0));}
if(what==='issues')for(const [n,r] of [['closed',c],['open1',o1],['openall',oa]]){if(!r)continue;console.log(`== ${n} at ${r.at}: ${r.docW}x${r.docH} first ${r.count.first.w}w/${r.count.first.n}n page ${r.count.all.w}w/${r.count.all.n}n`);
  const show=(k,f)=>{const seen=new Set();for(const x of r[k]){const s=f(x);if(seen.has(s))continue;seen.add(s);if(seen.size>(process.argv[4]||25))break;console.log('  '+k+': '+s);}};
  show('small',x=>`${x.px}px "${x.text}" ${x.path} ${x.fold}`);show('lowc',x=>`${x.cr} ${x.px}px "${x.text}" ${x.path} ${x.fold}/${x.inner} ${x.color}${x.grad?' grad':''}`);
  show('cut',x=>`"${x.text}" <${x.cut}> ${x.path} ${x.fold}/${x.inner}`);show('off',x=>`"${x.text}" ${x.path}`);show('overlaps',x=>`"${x.a}" x "${x.b}" ${x.w}x${x.h} at ${x.left},${x.top} ${x.pa} | ${x.pb}`);
  if(n!=='openall')show('long',x=>`${x.worst}w/${x.all}w d${x.depth}${x.summary?' summary':''} [${x.fold||x.region}${x.inner?' > '+x.inner:''}] ${x.text.slice(0,150)}`);
  else for(const x of r.long.filter(x=>x.depth<=1).slice(0,40))console.log(`  long: ${x.worst}w/${x.all}w d${x.depth} [${x.fold||x.region}] ${x.text.slice(0,150)}`);}
if(what==='rows'){const from=+(process.argv[4]||1),to=+(process.argv[5]||250);for(const x of oa.rows){if(x.no<from||x.no>to)continue;const a=c.rows.find(z=>z.no===x.no),b=o1.rows.find(z=>z.no===x.no),y=ob&&ob.rows.find(z=>z.no===x.no);
  const st=a.shown?'OPEN PAGE':b.shown?'fold':x.shown?'inner fold':x.n?'in page, never shown':'NOT IN PAGE';
  const where=x.n?`${x.region}${x.details&&x.details.length?' > '+x.details.map(d=>d.replace(' (closed)','')).join(' > '):''}`:'';
  const moved=y&&x.shown&&y.shown?(x.vis!==y.vis?'moved':'same'):'';
  console.log(`#${x.no} ${st} | ${where} | y${a.rect?a.rect[1]:x.rect?x.rect[1]:''} ${x.rect?x.rect[2]+'x'+x.rect[3]:''} | px${x.minPx??''} cr${x.minCr??''}${x.minCr<4.5?' ('+x.minCrText+')':''} ${x.cut&&x.cut.length?'CUT '+x.cut.join(';'):''} ${x.grey||''} ${x.pstate?'['+x.pstate+']':''} ${moved} w${x.words??''} n${x.nums??''} t${x.titles??''}\n     ${(a.shown?a.vis:x.vis||('(hidden) '+(x.all||''))).slice(0,+(process.argv[6]||230))}`);}}
