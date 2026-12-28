'use strict';
// docs/195 7.E: the day's record keeps support and resistance apart, each with its identity, its state and its own change.
// The row already holds forty names, the most the recorder writes, so this is a short list of its own. Constructed publications only.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'observer187.cjs'),'utf8');
const {rig,base}=new Function('require','__dirname',js.slice(0,js.indexOf('let passed=0'))+';return {rig,base}')(require,__dirname);
let passed=0,failed=0;const realNow=Date.now;
function test(name,fn){try{fn();passed++;console.log('PASS',name);}catch(e){failed++;console.error('FAIL',name,e.message.slice(0,400));}finally{Date.now=realNow;}}
const PATH=[25130,25120,25110,25102,25101,25110,25120,25130];                         // a visit to 25100 that holds, then 40 quiet seconds
function run(){
  const r=rig();let seq=0;
  for(let i=0;i<48;i++){const px=PATH[Math.min(i,PATH.length-1)],t=base+i;
    r.send(seq+=2,i+.4,{fut_ltp:px,fut:px,fut_age:.1,fut_trade_stamp_s:t,fut_trade_age_s:.4,fo_close:'15:45'});}
  const x=r.rows();r.stop();return x.filter(q=>q.votes);
}
test('each side has its own list, with the change of its own level',()=>{
  const row=run().at(-1),v=row.votes[4];assert.ok(row.sides,'the sides are saved');assert.equal(Object.keys(row).at(-1),'sides','at the end of the row');
  const [sup,res]=row.sides.FUT;assert.match(sup[0],/^FUT\|2026-12-24\|25100\|2026-12-23 10:00:0/);assert.equal(sup[1],'tested');
  assert.equal(typeof sup[4],'number','its change over 30 seconds, although no resistance was ever tested');assert.equal(sup[5],null);
  assert.equal(res,null);assert.equal(v.balance_30s,null,'the pair has none');
});
test('the forty names that were there stay as they were',()=>{
  const v=run().at(-1).votes[4],k=Object.keys(v).filter(x=>x!=='scope');
  assert.equal(k.length,40);assert.deepEqual(k.slice(-4),['premiums_tested','tests','covered','value']);
});
console.log(passed+' passed, '+failed+' failed');process.exit(failed?1:0);
