'use strict';
// Extract the production display helper without starting the observer.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const src=fs.readFileSync(path.join(__dirname,'../apex/static/insight-model.js'),'utf8');
const a=src.indexOf('  let grouped;'), b=src.indexOf('  const two=',a);
assert.ok(a>=0 && b>a);
const load=new Function('window','Intl',src.slice(a,b)+'\nreturn whole;');
const worker=load({evidenceObserver:true},{NumberFormat(){throw Error('unexpected Intl load');}});
const browser=load({},Intl);
const expected=new Intl.NumberFormat('en-IN');
const cases=[0,-0,1,-1,NaN,Infinity,null,'1000',undefined,1.234,Number.MAX_SAFE_INTEGER,-Number.MAX_SAFE_INTEGER,Number.MAX_SAFE_INTEGER+1];
for(let p=1;p<=15;p++) for(const d of [-1,0,1]) cases.push(10**p+d,-(10**p+d));
let s=42;
for(let i=0;i<10000;i++){
  s=(Math.imul(s,1664525)+1013904223)>>>0;
  cases.push((i%2===0?1:-1)*Math.floor(s/4294967296*Number.MAX_SAFE_INTEGER));
}
for(const n of cases){
  const text=Number.isSafeInteger(n)?expected.format(n):'—';
  assert.equal(worker(n),text);assert.equal(browser(n),text);
}
console.log(JSON.stringify({worker:cases.length,browser:cases.length}));
