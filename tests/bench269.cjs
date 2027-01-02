'use strict';
// Keep the original generated fixtures, assertions and measured region. Direct
// only the receipts and temporary directories to a fresh run. Both arms get
// the Doc 268 runtime, including the optional image in the prepared cases.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const name=process.argv[3];
const read=k=>fs.readFileSync(path.join(__dirname,k+'268.cjs'),'utf8').replaceAll('\r','').replaceAll('evidence268','evidence269');
function once(text,from,to) {
  assert.equal(text.split(from).length,2,from);
  return text.replace(from,()=>to);
}
function run(program){
  return new Function('require','__dirname','__filename',program)(require,__dirname,__filename);
}
if(name==='--clock'){
  process.argv.splice(3,1);
  let pipe=once(read('pipe'),"if(build==='after')args.push","args.push");
  pipe=once(pipe,"r.image,build==='after'","r.image,true");
  let clock=once(read('clock'),"fs.readFileSync(path.join(__dirname,'pipe268.cjs'),'utf8')",JSON.stringify(pipe));
  run(once(clock,"assert.equal(r.image,build===","assert.equal(r.image,true"));
}else if(/^\d+$/.test(name)){
  let start=once(read('startup'),"if(b==='after')flags.push","flags.push");
  run(once(start,"assert.equal(tm.image,b==='after')","assert.equal(tm.image,true)"));
}else if(/^((image|alt|iso)\w+|sameIndependent)$/.test(name)){
  let worker=read('isolate');
  worker=once(worker,"build==='after'&&image?","image?");
  worker=once(worker,"key==='after'&&!!image","!!image");
  if(/^(iso|imageSeq)/.test(name))run(worker);
  else{
    let driver=once(read('alternate'),"fs.readFileSync(path.join(__dirname,'isolate268.cjs'),'utf8')",JSON.stringify(worker));
    run(once(driver,"k==='after'&&image?","image?"));
  }
}else{
  assert.ok(/^[a-zA-Z0-9_-]+$/.test(name));
  run(read('pressure'));
}
