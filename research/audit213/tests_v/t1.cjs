'use strict';
// T1: same input, today's model and older copies of the model. Reads only; writes nothing.
const fs=require('node:fs'),path=require('node:path');
const ROOT=path.join(__dirname,'../../..');
const six=x=>Object.fromEntries(['anchor','stocks','flow','position','structure','sellers'].map(id=>[id,{value:x,quality:1,detail:id,pending:false}]));
function load(file,name,to){
  let src=fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n');
  if(name){const t=src.replace(new RegExp('^(    '+name+': )(true|false)','m'),'$1'+to);if(!t.includes('    '+name+': '+to))throw new Error('switch not found in '+file);src=t;}
  const w={evidenceObserver:true};new Function('window',src)(w);return w.ApexEvidence;
}
const files={
  today:path.join(ROOT,'apex/static/insight-model.js'),
  K2_26dec:path.join(ROOT,'research/ui30/break/K2/root/apex/static/insight-model.js'),
  static_before:path.join(ROOT,'research/ui30/build/static_before/insight-model.js'),
};
for(const [k,f] of Object.entries(files)){
  if(!fs.existsSync(f)){console.log(k,'MISSING',f);continue;}
  const st=fs.statSync(f);
  try{
    const on=load(f,'ANCHOR_BLOCKS_GRADE',true),off=load(f,'ANCHOR_BLOCKS_GRADE',false),asis=load(f);
    const a=on.assess(six(50),true,true),b=off.assess(six(50),true,true),c=asis.assess(six(50),true,true);
    console.log(k,st.mtime.toISOString(),'| switch as shipped:',asis.SWITCH&&asis.SWITCH.ANCHOR_BLOCKS_GRADE,
      '| grade on/off:',a.grade,'/',b.grade,'| strictGrade on/off:',a.strictGrade,'/',b.strictGrade,
      '| as shipped grade:',c.grade,'| gradeVersion:',c.gradeVersion,'| score:',c.score,'| pending:',c.pending,'| net,cov:',c.net,c.coverage);
  }catch(e){console.log(k,'ERROR',String(e.message).split('\n')[0]);}
}
