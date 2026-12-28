'use strict';
// docs/195 step 1 (25 Dec): seconds whose prices the futures chart could not read must not settle a visit opened before them.
// Only the repair switch (LEVEL_HISTORY_REPAIR) is concerned. Constructed publications only.   node tests/blind195_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'resets195_25dec.cjs'),'utf8');
const {start,fut,rows,walk,last,base}=new Function('require','__dirname',js.slice(0,js.indexOf("test('a late print that erases"))+';return {start,fut,rows,walk,last,base}')(require,__dirname);
let passed=0,failed=0;const realNow=Date.now;
function test(name,fn){
  try{fn();passed++;console.log('PASS',name);}
  catch(e){failed++;console.error('FAIL',name,'|',e.message.slice(0,400));}
  finally{Date.now=realNow;}
}
// 25,000 has held once and a second visit has opened. Six seconds follow in which `middle` is published, then the price is back above.
function visit(on,middle){
  const r=start(on);walk(r);r.pub(5.4,fut(5.4,25001));
  for(let t=6.4;t<12;t++)r.pub(t,middle(t));
  for(let t=12.4;t<16;t++)r.pub(t,fut(t,25010));
  const v=last(rows(r)),e=rows(r).flatMap(o=>o.resets||[]).filter(x=>x.chart==='FUT').at(-1);r.stop();
  return {held:v.sup_held,failed:v.sup_failed,breaks:v.gaps,why:e.why};
}
// How far ahead of the laptop's clock a trade may be stamped and still be read: 2 s today, 5 s with part 10's first patch.
const limit=+/t-s\.published_s<=(\d)/.exec(fs.readFileSync(path.join(__dirname,'../apex/static/insight-levels.js'),'utf8'))[1];
const ahead=n=>t=>fut(t,24985,{stamp:Math.floor(base+t)+n});
test('repair on, exchange stamp '+(limit+1)+' s ahead of the laptop: 15 points through and back unseen is not a held test',()=>
  assert.deepEqual(visit(true,ahead(limit+1)),{held:1,failed:0,breaks:1,why:'stamp ahead'}));
test('repair on, stamp 1 s ahead: the prices are read, so the level counts as broken once',()=>
  assert.deepEqual(visit(true,ahead(1)),{held:1,failed:1,breaks:0,why:'recorder started'}));
test('repair on, quotes arriving without a trade: no price is hidden, the visit is settled as before',()=>
  assert.deepEqual(visit(true,t=>fut(t,25001,{stamp:Math.floor(base+5)})),{held:2,failed:0,breaks:0,why:'recorder started'}));
test('repair off: unchanged, every unread stretch leaves the visit undecided',()=>{
  for(const m of [ahead(limit+1),ahead(1),t=>fut(t,25001,{stamp:Math.floor(base+5)})])assert.deepEqual([visit(false,m).held,visit(false,m).failed],[1,0]);
});
console.log({passed,failed});if(failed)process.exitCode=1;
