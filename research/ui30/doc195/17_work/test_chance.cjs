// node test_chance.cjs
const fs=require('fs'),path=require('path'),assert=require('assert'),C=require('./chance_reached.js'),at=(...f)=>path.join(__dirname,...f);
const cases=JSON.parse(fs.readFileSync(at('cases.json'))),call={chance:C.chanceReached,move:C.averageMinuteMove,usual:C.usualOptionMove};assert.equal(cases.length,25);
for(const c of cases){const got=call[c.call](...c.args);
  assert.ok((got===null)===(c.want===null)&&(got===null||Math.abs(got-c.want)<1e-9),`${c.what}: ${got} instead of ${c.want}`);}
let last=101;for(let d=0;d<80;d++){const x=C.chanceReached(d,4.8,10,4.8);assert.ok(x>0&&x<=last);last=x;}
const f=(mv,mins,us=4.8)=>C.chanceReached(14,mv,mins,us);assert.ok(f(4.8,5)<f(4.8,10)&&f(4.8,10)<f(4.8,20)&&f(2,10)<f(4.8,10)&&f(4.8,10)<f(9,10)&&f(4.8,10,3)<f(4.8,10,6));
for(const bad of [NaN,Infinity,'14',null,undefined])assert.ok(C.chanceReached(bad,4.8,10,4.8)===null&&C.chanceReached(14,4.8,10,bad)===null&&C.usualOptionMove(7.2,bad)===null);
const F=require('./frozen/chance_reached.js'),R=JSON.parse(fs.readFileSync(at('random_inputs.json'))),P=JSON.parse(fs.readFileSync(at('random_py.json')));let worst=0;
R.forEach((x,i)=>{assert.equal(F.chanceReached(...x),C.chanceReached(...x));worst=Math.max(worst,Math.abs(C.chanceReached(...x)-P[i]));});assert.equal(R.length,2000);
assert.ok(worst<1e-9);console.log(`javascript: 25 shared cases and the shape checks pass; 2,000 random answers equal the judged version; largest difference from python ${worst}`);
