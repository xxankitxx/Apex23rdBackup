'use strict';
// Verifier's own check of S7: does the switch ANCHOR_BLOCKS_GRADE still move the grade the page shows?
const fs=require('node:fs'),path=require('node:path');
const load=(file,to)=>{let src=fs.readFileSync(file,'utf8');
  if(to!==undefined){const n=src.replace(/^(    ANCHOR_BLOCKS_GRADE: )(true|false)/m,'$1'+to);if(n===src&&to!==true)throw new Error('switch line not found');src=n;}
  const w={};new Function('window',src)(w);return w.ApexEvidence;};
const ids=['anchor','stocks','flow','position','structure','sellers'];
const six=x=>Object.fromEntries(ids.map(id=>[id,{value:x,quality:1}]));
for(const [tag,file] of [['26 Dec   ',path.join(__dirname,'base','insight-model.js')],['installed',path.join(__dirname,'../../../apex/static/insight-model.js')]]){
  const on=load(file,true),off=load(file,false);
  const a=on.assess(six(50),true,true),b=off.assess(six(50),true,true);
  console.log(tag,'setup pending, six rows +50 | switch true: grade',a.grade,a.strictGrade?'(strict '+a.strictGrade+')':'','| switch false: grade',b.grade,b.strictGrade?'(strict '+b.strictGrade+')':'');
}
const src=fs.readFileSync(path.join(__dirname,'../../../apex/static/insight-model.js'),'utf8').replace(/\r\n/g,'\n').split('\n');
console.log('installed lines 4-13:');for(let i=3;i<13;i++)console.log('  '+(i+1)+': '+src[i]);
