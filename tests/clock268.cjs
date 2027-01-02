'use strict';
// Supplemental 5 Hz test only. Capture paired Windows monotonic clocks
// around the existing generated publisher and worker with the same checks.
// Leave both the original Date.now stamps and original trace files intact.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
function patch(source,match,replacement){
  assert.equal(source.split(match).length,2,match);
  return source.replace(match,()=>replacement);
}
function execute(script){
  function replaceOnce(match,replacement){script=patch(script,match,replacement);}
  replaceOnce('started:Date.now()', 'started:Date.now(),receivedNs:String(process.hrtime.bigint())');
  replaceOnce('current.ms=performance.now()-t;', 'current.ms=performance.now()-t;current.endNs=String(process.hrtime.bigint());');
  replaceOnce('const late=[];', 'const writes=[],late=[];');
  const send="if(!child.stdin.write(lines[i])){pressure++;await once(child.stdin,'drain');}";
  replaceOnce(send,
    "const sentNs=String(process.hrtime.bigint());"+send+
    "writes.push({sentNs,readyNs:String(process.hrtime.bigint())});");
  replaceOnce('r.publisher=late[i];delete r.started;',String.raw`r.publisher=late[i];delete r.started;
      Object.assign(r,writes[i]);
      const sent=BigInt(r.sentNs),began=BigInt(r.receivedNs),end=BigInt(r.endNs);
      assert.ok(sent<=began && began<=end && sent<=BigInt(r.readyNs),'invalid cross-process timestamps');
      if(i>0)assert.ok(BigInt(writes[i-1].readyNs)<=sent);
      r.inboundMs=Number(began-sent)/1e6;
      r.completeMs=Number(end-sent)/1e6;
      r.producerWaitMs=Number(BigInt(r.readyNs)-sent)/1e6;`);
  replaceOnce("'pipe-reverse.json':'pipe.json'","'clock-reverse.json':'clock.json'");
  assert.ok(script.includes('assert.equal(r.image,build===')&&script.includes('docs/evidence268'));
  const run=new Function('require','__dirname',script);
  if(process.argv.includes('--check-only'))console.log('Clock harness compiled. No workers launched.');
  else run(require,__dirname);
}
function finish(s){
  const code=patch(s,"new Function('require','__dirname',code)(require,__dirname);","execute(code);");
  new Function('require','__dirname','execute',code)(require,__dirname,execute);
}
const source=fs.readFileSync(path.join(__dirname,'pipe268.cjs'),'utf8');
const main=patch(source,"new Function('require','__dirname',s)(require,__dirname);","finish(s);");
new Function('require','__dirname','finish',main)(require,__dirname,finish);
