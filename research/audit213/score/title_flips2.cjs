'use strict';
// Audit 213 (score): how often the WORD in the title line of the six rows would have changed on the saved rows of 23 and 24 Dec,
// with the scorer of 26 Dec 00:34 and with the installed one. Saved factor values, one row a second, same option, rows at most 3 s apart.
const fs=require('node:fs'),readline=require('node:readline'),path=require('node:path');
function load(file){ global.window={}; delete require.cache[require.resolve(file)]; require(file); return global.window.ApexEvidence; }
const OLD=load(path.join(__dirname,'base','insight-model.js')), NEW=load('D:/ApexOptions/apex/static/insight-model.js');
const keys=['anchor','stocks','flow','position','structure','sellers'];
const none=a=>a.coverage>=25?'no score yet':a.coverage>0?'Too little evidence':'Awaiting inputs';
const wordOld=a=>a.score!=null?OLD.gradeWord(a.grade):none(a);
const wordNew=a=>a.score!=null?(a.grade==='Mixed'?NEW.directionWord(a):NEW.gradeWord(a.grade)):none(a);   // insights.js 150
async function day(file){
  let prev=null,rows=0,o=0,n=0,o2=0,n2=0,pairs=0;const seen={};
  for await(const line of readline.createInterface({input:fs.createReadStream(file)})){
    if(!line)continue;
    const r=JSON.parse(line);if(!Array.isArray(r.detail)||!Array.isArray(r.reading))continue;
    rows++;
    const raw=Object.fromEntries(keys.map((k,i)=>[k,{value:r.detail[i][2],quality:r.detail[i][1]}]));
    const A=OLD.assess(raw,r.reading[4],r.reading[5]),B=NEW.assess(raw,r.reading[4],r.reading[5]),a=wordOld(A),b=wordNew(B),sc=B.score!=null;
    seen[b]=(seen[b]||0)+1;
    const id=r.contract.slice(0,2).join(' ');
    if(prev&&prev.id===id&&r.at-prev.at<=3){ if(prev.a!==a)o++; if(prev.b!==b)n++; if(prev.sc&&sc){pairs++; if(prev.a!==a)o2++; if(prev.b!==b)n2++;} }
    prev={id,a,b,sc,at:r.at};
  }
  console.log(file.slice(-16),'rows',rows,'· title word changed: 26 Dec scorer',o,'times, installed',n,'times ·',JSON.stringify(seen),'· between two readings that both had a score ('+pairs+' pairs): 26 Dec scorer',o2,'changes, installed',n2);
}
(async()=>{for(const d of ['2026-12-23','2026-12-24'])await day('D:/ApexOptions/data/evidence/'+d+'.jsonl');})();
