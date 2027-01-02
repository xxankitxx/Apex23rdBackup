// Start the production observer in a private directory with a generated
// previous close supplied by the Python verifier. No tape or app access.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {rig,base,day}=require('./observer187.cjs'),{settings,input}=require('./premium232.cjs');
const disk=path.resolve(process.argv[2],'evidence');
fs.mkdirSync(disk);
const file=path.join(disk,'evolution-'+day+'.jsonl');
const r=rig({disk,env:{APEX_SR_PAPER:JSON.stringify(settings)},suffix:process.argv[3]||''});
try{
  const p={id:2,rr:'CE',strike:25000,key:'NIFTY|OPT|'+day+'|25000|CE',expiry:day,src:'apex_edge',
    t_in:base+1,trigger_t:base+.5,entry:100,fill_entry:100.25,qty:975,lots:15,fill_in:'sweep',true_fill:true};
  for(let i=0;i<=2;i++){
    const {s,packet}=input(i,{extra:{champion:'conductor',pos:i?p:null}});
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));r.send(2*i+2,i,s);
  }
  const all=fs.readFileSync(file,'utf8').trim().split('\n').map(JSON.parse);
  assert.ok(all.find(r=>r.kind==='idea'),JSON.stringify(r.err));
  const buys=all.filter(r=>r.kind==='account_buy');
  assert.ok(buys.every(r=>r.qty===975));
  const before=fs.readFileSync(file);
  r.start();
  const {s}=input(3);
  r.send(8,3,s);
  const after=fs.readFileSync(file);
  assert.deepEqual(after.subarray(0,before.length),before);
  const resumed=after.subarray(before.length).toString().trim().split('\n').map(JSON.parse);
  assert.equal(resumed[0].kind,'resumed');
  assert.equal(resumed.filter(r=>r.kind==='account_fault').length,buys.length);
  assert.ok(!resumed.some(r=>['start','account_signal','account_buy','account_sell'].includes(r.kind)),
    'no second portfolio after restart');
  console.log(JSON.stringify({method:all[0].method,plan:all[0].plan,books:buys.map(b=>b.book),
    withheld:all.filter(r=>r.kind==='account_displaced').map(x=>x.book)}));
}finally{r.stop();}
