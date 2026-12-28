'use strict';
// Audit 213 (score): how long the new grade's strong words would have stood on the saved rows of 23 and 24 Dec
// (the first reading of each row = the option the six rows showed). Installed scorer, saved factor values.
const fs=require('node:fs'),readline=require('node:readline');
global.window={};require('D:/ApexOptions/apex/static/insight-model.js');const E=window.ApexEvidence;
const keys=['anchor','stocks','flow','position','structure','sellers'];
async function day(file){
  let prev=null,run=null;const runs=[];let rows=0,strong=0,changes=0;
  const rl=readline.createInterface({input:fs.createReadStream(file)});
  for await(const line of rl){
    if(!line)continue;
    const r=JSON.parse(line);if(!Array.isArray(r.detail)||!Array.isArray(r.reading))continue;
    rows++;
    const raw=Object.fromEntries(keys.map((k,i)=>[k,{value:r.detail[i][2],quality:r.detail[i][1]}]));
    const a=E.assess(raw,r.reading[4],r.reading[5]);
    const id=r.contract.slice(0,2).join(' '), g=a.grade, isStrong=g==='Well supported'||g==='Poorly supported';
    if(isStrong)strong++;
    const same=prev&&prev.id===id&&r.at-prev.at<=3;
    if(prev&&same&&prev.g!==g)changes++;
    if(run&&(!same||run.g!==g)){runs.push(run);run=null;}
    if(isStrong){ if(!run)run={g,from:r.at,to:r.at,n:0,id}; run.to=r.at; run.n++; }
    prev={id,g,at:r.at};
  }
  if(run)runs.push(run);
  const len=runs.map(x=>x.to-x.from), short=runs.filter(x=>x.to-x.from<3).length, one=runs.filter(x=>x.n===1).length;
  len.sort((a,b)=>a-b);
  console.log(file.slice(-16),'rows',rows,'· strong readings',strong,'· times a strong word came up',runs.length,
    '· stood under 3 s',short,'(a single reading: '+one+')','· median',len.length?len[Math.floor(len.length/2)].toFixed(1)+' s':'-',
    '· longest',len.length?len.at(-1).toFixed(0)+' s':'-','· grade word changes in all',changes);
}
(async()=>{for(const d of ['2026-12-23','2026-12-24'])await day('D:/ApexOptions/data/evidence/'+d+'.jsonl');})();
