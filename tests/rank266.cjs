'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const code=fs.readFileSync(path.join(__dirname,'../apex/session_evidence.cjs'),'utf8');
const meter=new Function(code.slice(code.indexOf('function steadyLatency()'),code.indexOf('// 23 Dec: `timers`'))+';return steadyLatency;')();
let checks=0;
function check(values){
  const h=meter();
  assert.equal(h.report(),'');
  for(const v of values)h.add(v);
  const index=Math.ceil(values.length*99/100)-1;
  const exact=values.slice().sort((a,b)=>a-b)[index];
  const upper=exact>1000?'>1000':'<='+(Math.ceil(10*exact)/10).toFixed(1);
  assert.equal(h.report(),' · after first state n '+values.length+' >100 ms '+values.filter(t=>t>100).length+' P99 '+upper+' ms');
  checks++;
}
for(const n of [0,71.2746,99.999,100,100.001,999.95,1000,1414.08])check([n]);
for(const n of [99,100,101,199,200,201,4500,14652]){
  const data=Array.from({length:n},(_,i)=>(i*53%1383)/10);
  check(data);
  check([...data,...Array(Math.ceil(n*.01)+2).fill(2600)]);
}
console.log(JSON.stringify({checks}));
