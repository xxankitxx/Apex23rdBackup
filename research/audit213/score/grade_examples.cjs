'use strict';
// Audit 213 (score): the same six rows through the scorer of 26 Dec 00:34 (base/) and the installed one.
const path=require('node:path'),fs=require('node:fs');
function load(file){ global.window={}; delete require.cache[require.resolve(file)]; require(file); return global.window.ApexEvidence; }
const OLD=load(path.join(__dirname,'base','insight-model.js')), NEW=load('D:/ApexOptions/apex/static/insight-model.js');
const keys=['anchor','stocks','flow','position','structure','sellers'];
const raw=detail=>Object.fromEntries(keys.map((k,i)=>[k,{value:detail[i][2],quality:detail[i][1]}]));
const show=(name,detail,essential,pending)=>{
  const o=OLD.assess(raw(detail),essential,pending), n=NEW.assess(raw(detail),essential,pending);
  console.log(name);
  console.log('  26 Dec 00:34 : net',o.net.toFixed(2),'covered',o.coverage.toFixed(2),'score',o.score==null?null:o.score.toFixed(2),'grade',o.grade,'| limits lo',o.lo.toFixed(2),'hi',o.hi.toFixed(2));
  console.log('  installed    : net',n.net.toFixed(2),'covered',n.coverage.toFixed(2),'score',n.score==null?null:n.score.toFixed(2),'grade',n.grade,'| strictGrade',n.strictGrade,'| without',n.support.without.toFixed(2),'adverse',n.support.adverse.toFixed(2),'pending',n.pending);
  const c=(E,a)=>E.callTotal({mode:'live',published_s:1,now:'2026-12-23 09:43:12',pos:null},{...a,side:'CE',strike:25400},{});
  console.log('  Market evidence reading for the total (net/covered): before',(o.net/o.coverage).toFixed(4),'now',(n.net/n.coverage).toFixed(4));
};
console.log('switches now',JSON.stringify(NEW.SWITCH),'turned',JSON.stringify(NEW.turned()));
console.log('switches 26 Dec 00:34',JSON.stringify(OLD.SWITCH),'turned',JSON.stringify(OLD.turned()));
console.log('CALL now',JSON.stringify({version:NEW.CALL.version,weights:NEW.CALL.weights,take:NEW.CALL.take,away:NEW.CALL.away,min:NEW.CALL.min}));
console.log('CALL same as 26 Dec 00:34',JSON.stringify(NEW.CALL)===JSON.stringify(OLD.CALL));
// 1. Worked by hand in score.md: AVWAP 0, stocks +10, queue +12, OI +4, S/R +3, sellers +2, all six answered, setup pending.
show('hand example, net +31, AVWAP setup pending',[[15,1,0],[20,1,50],[30,1,40],[12,1,100*4/12],[15,1,20],[8,1,25]],true,true);
show('the same with the setup confirmed (pending cleared)',[[15,1,0],[20,1,50],[30,1,40],[12,1,100*4/12],[15,1,20],[8,1,25]],true,false);
// 2. Two saved rows of 23 Dec (the held 25400 CALL), as doc 201 names them.
const L=fs.readFileSync('D:/ApexOptions/data/evidence/2026-12-23.jsonl','utf8').split('\n');
for(const i of [1718,1202]){
  const r=JSON.parse(L[i-1]);
  show('saved row '+i+' of 23 Dec, '+new Date((r.at+19800)*1000).toISOString().slice(11,23)+' IST, '+r.contract.join(' ')+', grade saved then: '+r.reading[3],r.detail,r.reading[4],r.reading[5]);
}
