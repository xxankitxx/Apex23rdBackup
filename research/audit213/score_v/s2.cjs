'use strict';
// Verifier's own check of S1 (saved rows) and S2 (how long a word stands). Reads data/evidence read-only.
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),readline=require('node:readline');
const ROOT=path.resolve(__dirname,'..','..','..');
function load(file){
  const w={};const ctx=vm.createContext({window:w,console});
  vm.runInContext(fs.readFileSync(file,'utf8'),ctx,{filename:file});
  return w.ApexEvidence;
}
const OLD=load(path.join(__dirname,'base','insight-model.js'));
const NEW=load(path.join(ROOT,'apex','static','insight-model.js'));
const ids=['anchor','stocks','flow','position','structure','sellers'];
const rawOf=detail=>{const raw={};ids.forEach((id,i)=>{const d=detail[i];raw[id]={value:d[2],quality:d[1]};});return raw;};
const titleOld=a=>a.score!=null?OLD.gradeWord(a.grade):a.coverage>=25?'no score yet':a.coverage>0?'Too little evidence':'Awaiting inputs';
const titleNew=a=>a.score!=null?(a.grade==='Mixed'?NEW.directionWord(a):NEW.gradeWord(a.grade)):a.coverage>=25?'no score yet':a.coverage>0?'Too little evidence':'Awaiting inputs';
async function day(file,want){
  const rl=readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity});
  let n=0,rows=0,mismatch=0,strong=0,oldStrong=0;
  const seq=[];            // {at,key,gOld,gNew,tOld,tNew,scored}
  for await(const line of rl){
    n++; if(!line)continue;
    let r;try{r=JSON.parse(line);}catch{continue;}
    if(!Array.isArray(r.reading)||!Array.isArray(r.detail)||r.detail.length!==6)continue;
    rows++;
    const raw=rawOf(r.detail),ess=r.reading[4],pend=r.reading[5];
    const o=OLD.assess(raw,ess,pend),a=NEW.assess(raw,ess,pend);
    // The rebuilt reading must be the saved one, or the comparison means nothing.
    if(Math.abs(o.net-r.reading[0])>1e-6||Math.abs(o.coverage-r.reading[1])>1e-6||o.grade!==r.reading[3])mismatch++;
    if(a.grade==='Well supported'||a.grade==='Poorly supported')strong++;
    if(o.grade==='Well supported'||o.grade==='Poorly supported')oldStrong++;
    seq.push({at:r.at,key:JSON.stringify(r.contract),gOld:o.grade,gNew:a.grade,tOld:titleOld(o),tNew:titleNew(a),scored:a.score!=null});
    if(want.includes(n))console.log('  row',n,new Date((r.at+19800)*1000).toISOString().slice(11,19),'IST',JSON.stringify(r.contract),'held',!!r.trade,
      '| saved',r.reading[0].toFixed(2),'on',r.reading[1].toFixed(2),r.reading[3],'pending',r.reading[5],
      '| 26 Dec scorer:',o.grade,'| installed:',a.grade,'strict',a.strictGrade,'without',a.support.without.toFixed(2),'adverse',a.support.adverse.toFixed(2),
      '| title 26 Dec:',titleOld(o),'| title now:',titleNew(a));
  }
  // Runs of a strong word on the same contract, in file order.
  let runs=0,under3=0,single=0,longest=0,i=0;
  while(i<seq.length){
    const s=seq[i];
    if(s.gNew!=='Well supported'&&s.gNew!=='Poorly supported'){i++;continue;}
    let j=i;while(j+1<seq.length&&seq[j+1].gNew===s.gNew&&seq[j+1].key===s.key)j++;
    const end=j+1<seq.length?seq[j+1].at:seq[j].at, stood=end-s.at;
    runs++;if(stood<3)under3++;if(j===i)single++;if(stood>longest)longest=stood;
    i=j+1;
  }
  // The title's word between two neighbouring readings that both carry a score, same contract, at most 1.5 s apart.
  let pairs=0,chOld=0,chNew=0;
  for(let k=1;k<seq.length;k++){
    const p=seq[k-1],q=seq[k];
    if(!p.scored||!q.scored||p.key!==q.key||q.at-p.at>1.5)continue;
    pairs++;if(p.tOld!==q.tOld)chOld++;if(p.tNew!==q.tNew)chNew++;
  }
  console.log(path.basename(file),'lines',n,'rows with a reading',rows,'| rebuilt differs from saved',mismatch,
    '| strong readings: 26 Dec scorer',oldStrong,'installed',strong,
    '| a strong word came up',runs,'times, stood under 3 s',under3,', a single reading',single,', longest',longest.toFixed(1),'s',
    '| title pairs',pairs,'changes 26 Dec',chOld,'installed',chNew);
}
(async()=>{
  await day(path.join(ROOT,'data','evidence','2026-12-23.jsonl'),[1202,1718]);
  await day(path.join(ROOT,'data','evidence','2026-12-24.jsonl'),[]);
})();
