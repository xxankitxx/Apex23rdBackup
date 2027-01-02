'use strict';
// Keep the Doc 259 callback and assertions. Generate inputs in a separate
// process, one observer per heap. Fixture reads and digests outside timing.
const fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const assert=require('node:assert/strict'),cp=require('node:child_process');
const [control,name,...args]=process.argv.slice(2);
assert.match(name,/^[a-z0-9_-]+$/i);
const target=path.join(__dirname,'../docs/evidence268',name+'.json');
if(args[1]==='--child'){
  let s=fs.readFileSync(path.join(__dirname,'pressure259.cjs'),'utf8').replace(/\r\n/g,'\n');
  const replace=(a,b)=>{
    assert.equal(s.split(a).length,2,a);
    s=s.replace(a,()=>b);
  };
const readFileTimes=require('./filetap265.cjs')(fs);
  const block=(a,b,v)=>{
    const end=s.indexOf(b,s.indexOf(a));
    assert.ok(end>s.indexOf(a)&&s.indexOf(a)>=0);
    replace(s.slice(s.indexOf(a),end),v);
  };
  block('const frames=packets','const disk=fs.mkdtempSync',[
    "const [spec0,flag,build,folder]=process.argv.slice(4);",
    "const frames={length:232*hz},digest=crypto.createHash('sha256');",
    "const heap={start:process.memoryUsage().heapUsed};",
    "const read=i=>JSON.parse(fs.readFileSync(path.join(folder,i+'.json'),'utf8'));"
    ].join('\n'));
  replace("of [[control,'before'],[same?control:root,'after']]", "of [[build==='before'?control:root,build]]");
  replace('const pre=fixed()', 'const at=Number(process.hrtime.bigint()/1000n)/1000,pre=fixed()');
  replace('return {elapsed:ms(b-a)','return {io:readFileTimes(),at,elapsed:ms(b-a)');
  block('const j=((i+','if(!previous',[
      "const p=read(i), item=send(both[0],p);item.i=i;",
      "const b=fs.readFileSync(both[0].r.snap);",
      "digest.update(String(b.length)+':').update(b);",
      "if(i%16===0)heap.sampledMax=Math.max(heap.sampledMax||0,process.memoryUsage().heapUsed);"
    ].join('\n'));
  replace('for(const x of [row.before,row.after])','for(const x of [row])');
  block('assert.deepStrictEqual(ledgers','}finally{',[
    "const result={spec,build,methods,accepted:rows.length,changes,held,heap,",
    "image:process.execArgv.some(f=>f.startsWith('--snapshot-blob=')),",
    "ledger:ledgers[0].length,hash:sha(JSON.stringify(ledgers[0])),snapshotHash:digest.digest('hex'),",
    "warm:stats(rows.slice(10*hz).map(r=>r.elapsed)),rows};",
    "fs.writeFileSync(path.join(folder,build+'.json'),JSON.stringify(result),{flag:'wx'});",
    "return result;"
    ].join('\n'));
  s=s.slice(0,s.indexOf('(async()=>{'))+"for(let i=0;i<80;i++)fixed();"+
    "trial(process.argv[4]).catch(e=>{console.error(e);process.exitCode=1;});";
  new Function('require','__dirname','readFileTimes',s)(require,__dirname,readFileTimes);
}else{
  assert.ok(!fs.existsSync(target));
  const {packets,enriched}=require('./latency258.cjs'),runs=[],utc=new Date().toISOString();
  const flags=['--max-old-space-size=96','--max-semi-space-size=16','--no-lazy'];
  for(const spec of args){
    const [width,hz,reverse=0]=spec.replace(/r$/,'').split('@').map(Number);
    assert.equal(enriched,spec.endsWith('r'));
    const folder=fs.mkdtempSync(path.join(os.tmpdir(),'one268-'));
    try{
      const run={spec,width,hz,reverse};
      packets(width,hz,232).forEach((p,i)=>fs.writeFileSync(path.join(folder,i+'.json'),JSON.stringify(p)));
      const order=['before','after'];if(reverse)order.reverse();
      const image=name.startsWith('image')?require('./image268.cjs')(folder,flags):null;
      for(const build of order){
        const opts=build==='after'&&image?[...flags,image]:flags;
        cp.execFileSync(process.execPath,[...opts,__filename,control,name,spec,'--child',build,folder],
          {stdio:'inherit',windowsHide:true});
        run[build]=JSON.parse(fs.readFileSync(path.join(folder,build+'.json')));
        const task=process.env.CODEX_ACTIVITY_FILE;
        if(task){
          fs.writeFileSync(task+'.part',JSON.stringify({stage:spec+' '+build,completed:runs.length*2+order.indexOf(build)+1,total:args.length*2}));
          fs.renameSync(task+'.part',task);
        }
      }
      for(const key of order)assert.equal(run[key].image,key==='after'&&!!image);
      for(const k of ['ledger','accepted','changes','held','snapshotHash','hash'])
        assert.equal(run.before[k],run.after[k],k);
      console.log(spec,run.before.warm.max,run.after.warm.max);
      runs.push(run);
      fs.writeFileSync(target,JSON.stringify({utc,node:process.version,flags,runs})+'\n');
    }finally{fs.rmSync(folder,{force:true,recursive:true});}
  }
}
