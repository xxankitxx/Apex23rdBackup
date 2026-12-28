'use strict';
// Verifier's own check of S6: the installed page's own strip, drawn through the helpers of tests/live187_panel.cjs.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const TESTS=path.join(__dirname,'../../../tests');
function part(file,stop,names){
  const js=fs.readFileSync(path.join(TESTS,file+'.cjs'),'utf8').replace(/\r\n/g,'\n'),i=js.indexOf(stop),log=console.log;
  assert.ok(i>0,file+': '+stop);console.log=()=>{};
  try{return new Function('require','__dirname',js.slice(0,i)+';return {'+names+'}')(require,TESTS);}finally{console.log=log;}
}
const {E,page,memory,data,pos,heldOf}=part('live187_panel',"test('fold closed: word",'E,page,memory,data,pos,heldOf');
const text=h=>String(h).replace(/<[^>]+>/g,' | ').replace(/( \| )+/g,' | ').replace(/\s+/g,' ').trim();
const q=page(memory(),true);
q.w.ApexInsights.update(heldOf(102));
console.log('STRIP (insSignal), held trade:',text(q.get('insSignal').innerHTML));
console.log('TITLE (insHeadline):',text(q.get('insHeadline').innerHTML));
const q2=page(memory(),true);
q2.w.ApexInsights.update(data(102));
console.log('STRIP, no trade:',text(q2.get('insSignal').innerHTML));
console.log('TITLE, no trade:',text(q2.get('insHeadline').innerHTML));
// The model's own words.
const w={};vm.runInContext(fs.readFileSync(path.join(TESTS,'../apex/static/insight-model.js'),'utf8'),vm.createContext({window:w,console}));
const M=w.ApexEvidence;
const a=M.assess({anchor:{value:60,quality:1,setup:{v:1,state:'confirmed',qualified:true,ce:25350,pe:25400,seq:1}},stocks:{value:31,quality:.94},flow:{value:31.6,quality:1},
  position:{value:9.3,quality:.95},structure:{value:3.5,quality:.3},sellers:{value:0,quality:1}},true,false);
console.log('AVWAP setup small line:',M.setupNote(a));
console.log('sentence under the score:',M.supportText(a));
const b=M.assess({anchor:{value:0,quality:1},stocks:{value:20,quality:1},flow:{value:-15,quality:1},position:{value:10,quality:1},structure:{value:0,quality:1},sellers:{value:0,quality:1}},true,true);
console.log('a Mixed reading: grade',b.grade,'| title word now:',M.directionWord(b),'| 25 Dec word:',M.gradeWord(b.grade),'| sentence:',M.supportText(b));
const c=M.assess({anchor:{value:0,quality:1},stocks:{value:20,quality:1},flow:{value:null,quality:0},position:{value:10,quality:1},structure:{value:0,quality:1},sellers:{value:0,quality:1}},true,true);
console.log('no queue answer: dial text:',M.dials(c)[0].text);
