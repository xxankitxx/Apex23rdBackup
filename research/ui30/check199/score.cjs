'use strict';
// Test semantics with generated numbers and a synthetic order, no market data.
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const tests=path.resolve(__dirname,'../../../tests');
const src=fs.readFileSync(path.join(tests,'dashboard_169.cjs'),'utf8');
const {model,pos,data}=new Function('require','__dirname',src.slice(0,src.indexOf("test('AVWAP timing"))+';return {model,pos,data};')(require,tests);
const w=model(),E=w.ApexEvidence;
const six=(flow=0,quality=0,up=7.5,down=7.5,v=null)=>({
  anchor:{value:0,quality:1},stocks:{value:0,quality:1},flow:{value:flow,quality:1},position:{value:0,quality:1},
  structure:{value:v,quality,remainingFor:up,remainingAgainst:down},sellers:{value:0,quality:1}
});
const eq=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,a+' != '+b);
const a=E.assess(six(40),false,true);
assert.equal(a.net,12);assert.equal(a.grade,'Insufficient evidence');assert.equal(a.direction,'for');
eq(a.lo,-3);eq(a.hi,27);eq(a.directionLo,4.5);eq(a.directionHi,19.5);
assert.equal(E.assess(six(-40),true,true).direction,'against');
assert.equal(E.assess(six(25),true,false).direction,'open');
assert.equal(E.assess(six(25.01),true,false).direction,'for');
assert.equal(E.assess(six(24.99),true,false).direction,'open');
assert.equal(E.assess({},true,false).direction,'thin');
const r=E.assess(six(40,.2,4.5,7.5,50),true,true);
assert.equal(r.grade,'Mixed');assert.equal(r.direction,'for');assert.ok(E.gradeChecks(r)&8);
eq(r.net,13.5);eq(r.directionLo,6);eq(r.directionHi,18);
assert.equal(E.assess(six(40,.2,2,2,50),true,true).directionLo,r.lo);
const invalid=E.assess(six(40,.2,7.5,4.5,50),true,true);
eq(invalid.directionLo,r.lo); // wrong side given all the credit
for(const depth of ['short','unknown','sweep']){
 const parts=E.dials({...r,sizeBasis:'sweep',exitVerdict:depth,qty:975,bidQty:260,sweepAvg:101});
 assert.equal(parts.length,4);assert.match(parts[0].text,/Favours/);assert.match(parts[3].text,/pending/);
 assert.equal(parts[2].tone==='plus',depth==='sweep');
}
let n=0;
for(let i=0;i<=20;i++)for(let j=0;j<=20;j++)for(const x of [-100,-55,-1,0,1,55,100]){
  const f=i*.375,d=j*.375,q=(f+d)/15,v=q?100*(f*.8-d*.6)/(f+d):null;
  const b=E.assess(six(x,q,7.5-f,7.5-d,v),true,true);
  const c=E.assess(six(-x,q,7.5-d,7.5-f,q?-v:null),true,true);
  eq(b.directionLo,b.net-(7.5-d));eq(b.directionHi,b.net+(7.5-f));
  eq(b.directionLo,-c.directionHi);eq(b.directionHi,-c.directionLo);
  assert.ok(b.directionLo>=b.lo-1e-8&&b.directionHi<=b.hi+1e-8);
  const repeat=E.assess(Object.fromEntries(b.rows.map(x=>[x.id,x])),true,true);
  eq(b.directionLo,repeat.directionLo);eq(b.directionHi,repeat.directionHi);
  const stored=E.recordedDirection({levelRoom:[7.5-f,7.5-d],split:E.split(b.rows),coverage:b.coverage});
  eq(stored.directionLo,b.directionLo);eq(stored.directionHi,b.directionHi);assert.equal(stored.direction,b.direction);
  n++;
}
const calc=E.create();
const s=t=>data(t,pos,t<102?1:1000);
calc.next(data(101),'CE');calc.next(s(101.2),'CE');
const read=m=>m.journal().stages[0][1];
assert.equal(read(calc).fill.score,null);
calc.next(s(102),'CE');calc.next(s(103),'CE');
const z=read(calc);assert.equal(z.fill.score,null);assert.equal(z.verified.at,102);assert.equal(z.verified.lag,.8);
assert.ok(z.verified.score>0);assert.equal(calc.journal().entries[0][1].at,101);
const b=E.create();b.merge(s(103),JSON.parse(JSON.stringify(calc.journal())));
assert.equal(read(b).verified.at,102);
const bad=structuredClone(calc.journal());bad.stages[0][1].verified.lag=0;
const c=E.create();c.merge(s(103),bad);assert.equal(read(c).verified,undefined);
console.log('PASS',n,'mirrored allocations, thresholds, missing, setup and exit checks, separate verified stage and recovery');
