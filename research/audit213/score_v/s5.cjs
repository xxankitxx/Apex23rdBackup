'use strict';
// Verifier's own projection for S5: the saved rows of a day, each made longer by what the installed observer adds
// (quoteClock, gradeVersion, proof, otherProof), against the 128 MiB limit of a day. Reads data/evidence read-only.
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path'),readline=require('node:readline');
const ROOT=path.resolve(__dirname,'..','..','..');
const w={};vm.runInContext(fs.readFileSync(path.join(ROOT,'apex','static','insight-model.js'),'utf8'),vm.createContext({window:w,console}));
const E=w.ApexEvidence,ids=['anchor','stocks','flow','position','structure','sellers'],LIMIT=128*1024*1024;
const pad=n=>{const o={v:1,state:'need_15',qualified:false,x:''};const k=n-Buffer.byteLength(JSON.stringify(o));o.x='x'.repeat(Math.max(0,k));return o;};
const STAND={v:1,state:'unavailable',qualified:false,why:'Waiting for fresh observer data on the selected pair and its lines.'.slice(0,100)};
const variants=[['stand-in '+Buffer.byteLength(JSON.stringify(STAND))+' B',STAND],['setup 351 B',pad(351)],['setup 385 B',pad(385)],['setup 430 B',pad(430)]];
// The same fields, in the same order, as apex/session_evidence.cjs 404-414.
const proof=(r,avwap)=>({v:1,gradeVersion:r.gradeVersion,strictGrade:r.strictGrade,support:r.support,range:[r.directionLo,r.directionHi],direction:r.direction,
  checks:E.gradeChecks(r),overlap:r.rows.map(v=>v.overlap),ratio:Math.max(r.p,r.n)-3*(Math.min(r.p,r.n)+100-r.coverage),
  confirmation:r.rows[0].confirmation??null,counter:r.counter,avwap,level:[r.rows[4].remainingFor??null,r.rows[4].remainingAgainst??null],
  gaps:{samples:0,since:null,cause:'start'},continuity:true,exit:r.exitVerdict??null});
const assess=(detail,reading)=>{const raw={};ids.forEach((id,i)=>{raw[id]={value:detail[i][2],quality:detail[i][1]};});return E.assess(raw,reading[4],reading[5]);};
async function day(file){
  const rl=readline.createInterface({input:fs.createReadStream(file),crlfDelay:Infinity});
  let rows=0,was=0,flat=0;const tot=variants.map(()=>0),cut=variants.map(()=>null);let addedSum=0;
  for await(const line of rl){
    if(!line)continue;let r;try{r=JSON.parse(line);}catch{continue;}
    rows++;const len=Buffer.byteLength(line)+1;was+=len;
    const a=assess(r.detail,r.reading),o=r.other?assess(r.other.detail.map(d=>[d[0],d[1],d[2]]),r.other.reading):null;if(o)flat++;
    const clock=',"quoteClock":'+JSON.stringify({lag:0.2134567,receivedAge:0.31,print:r.at-0.4,printAge:0.4123,guard:false,feed:'LIVE'})+',"gradeVersion":2';
    variants.forEach(([,av],i)=>{
      const add=Buffer.byteLength(clock)+Buffer.byteLength(',"proof":'+JSON.stringify(proof(a,av)))+(o?Buffer.byteLength(',"otherProof":'+JSON.stringify(proof(o,av))):0);
      if(i===0)addedSum+=add;
      if(cut[i]===null&&tot[i]+len+add>LIMIT)cut[i]={row:rows,at:new Date((r.at+19800)*1000).toISOString().slice(11,19)};
      tot[i]+=len+add;
    });
  }
  const mib=x=>(x/1048576).toFixed(1);
  console.log(path.basename(file),'rows',rows,'(',flat,'flat with a second option) | as saved',mib(was),'MiB,',Math.round(was/rows),'B a row,',(100*(1-was/LIMIT)).toFixed(0)+' % under the limit');
  variants.forEach(([name],i)=>console.log('   with',name.padEnd(16),mib(tot[i]),'MiB,',Math.round(tot[i]/rows),'B a row,',(100*(1-tot[i]/LIMIT)).toFixed(1)+' % under the limit',
    cut[i]?'| LIMIT REACHED at row '+cut[i].row+' of '+rows+', '+cut[i].at+' IST, '+(rows-cut[i].row+1)+' rows not written':'| limit not reached'));
}
(async()=>{for(const d of ['2026-12-23','2026-12-24'])await day(path.join(ROOT,'data','evidence',d+'.jsonl'));})();
