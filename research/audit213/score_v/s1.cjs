'use strict';
// Verifier's own check of S1: same six rows through the 26 Dec scorer and the installed one.
const vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const ROOT=path.resolve(__dirname,'..','..','..');
function load(file){
  const w={};const ctx=vm.createContext({window:w,console,Math,Number,Object,Array,String,JSON,Map,Set,Date,Symbol,Intl});
  vm.runInContext(fs.readFileSync(file,'utf8'),ctx,{filename:file});
  return w;
}
const OLD=load(path.join(__dirname,'base','insight-model.js'));
const NEW=load(path.join(ROOT,'apex','static','insight-model.js'));
const keys=['anchor','stocks','flow','position','structure','sellers'];
function score(E,points,opt={}){
  const raw={};
  keys.forEach((k,i)=>{const q=opt.q?.[i]??1;raw[k]={value:q?100*(points[i]??0)/E.budgets[i]/q:null,quality:q};});
  raw.anchor.confirmation=opt.confirm;
  return E.assess(raw,opt.essential??true,opt.pending??true);
}
const show=(tag,E,a)=>console.log(tag,'| net',a.net.toFixed(2),'covered',a.coverage.toFixed(2),'score',a.score,'| grade',a.grade,
  '| strictGrade',a.strictGrade,'| gradeVersion',a.gradeVersion,'| without',a.support?.without?.toFixed(2),'adverse',a.support?.adverse?.toFixed(2),
  '| pending',a.pending,'| word',E.gradeWord?E.gradeWord(a.grade,a):'-');
console.log('SWITCH old',JSON.stringify(OLD.ApexEvidence.SWITCH),'turned',JSON.stringify(OLD.ApexEvidence.turned));
console.log('SWITCH new',JSON.stringify(NEW.ApexEvidence.SWITCH),'turned',JSON.stringify(NEW.ApexEvidence.turned));
const cases=[
  ['hand +31 pending',[0,10,12,4,3,2],{}],
  ['hand -31 pending',[0,-10,-12,-4,-3,-2],{}],
  ['hand +31 not pending',[0,10,12,4,3,2],{pending:false}],
  ['+40 pending',[5,10,15,4,4,2],{}],
  ['+40 not pending',[5,10,15,4,4,2],{pending:false}],
];
for(const [name,p,o] of cases){
  show('26 Dec    '+name,OLD.ApexEvidence,score(OLD.ApexEvidence,p,o));
  show('installed '+name,NEW.ApexEvidence,score(NEW.ApexEvidence,p,o));
}
