'use strict';
// Private follow-up for elapsed-time drift. Run the same direct-clock
// driver with the two real workers alive together. Offset sends by 100 ms
// rather than measuring one worker 45 seconds later than its counterpart.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const name=process.argv[3];
assert.ok(['offsetAB','offsetBA','offsetAA'].includes(name));
process.argv[3]='--clock';
if(name==='offsetBA')process.argv.push('--reverse');
const code=fs.readFileSync(path.join(__dirname,'bench269.cjs'),'utf8');
const script=code.replace("once(read('clock'),","once(offset(read('clock')),");
assert.notEqual(code,script);
function offset(timing){
  const marker="const run=new Function('require','__dirname',script);";
  const injection=`
  replaceOnce("const start=Date.now()+2600;","const start=origin+order.findIndex(x=>x[0]===build)*100;");
  replaceOnce("const reports=[];","const reports=[],origin=Date.now()+8000;");
  replaceOnce("async function run(build,dir)","async function run(build,dir,origin,order)");
  const a=script.indexOf("for(const [build,dir] of order){"),b=script.indexOf("assert.deepStrictEqual(reports[0].fills",a);
  assert.ok(a>0&&b>a);
  replaceOnce(script.slice(a,b),
    "const finished=await Promise.allSettled(order.map(([k,d])=>run(k,d,origin,order)));"+
    "for(const p of finished){if(p.status==='rejected')throw p.reason; reports.push(p.value);}"+
    "assert.deepStrictEqual(reports[0].trace.map(t=>t.io?.bytes),reports[1].trace.map(t=>t.io?.bytes));");
  replaceOnce("process.argv.includes('--reverse')?'clock-reverse.json':'clock.json'","'${name}.json'");
  ${name==='offsetAA'?`replaceOnce("['after',root]","['after',control]");`:''}
  `;
  assert.equal(timing.split(marker).length,2);
  return timing.replace(marker,()=>injection+marker);
}
new Function('require','__dirname','__filename','offset',script)(require,__dirname,__filename,offset);
