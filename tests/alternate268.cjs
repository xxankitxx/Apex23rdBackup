'use strict';
// The two independent heaps are alive together. Process one callback at a
// time. Acknowledge each full callback and independent snapshot check before
// starting its peer. No IPC or time probe is added to the measured callback.
const fs=require('node:fs'),cp=require('node:child_process'),path=require('node:path');
const assert=require('node:assert/strict');
const [control,name,...args]=process.argv.slice(2);
let source=fs.readFileSync(path.join(__dirname,'isolate268.cjs'),'utf8').replaceAll('\r','');
function patch(a,b){
  assert.equal(source.split(a).length,2,a);
  source=source.replace(a,()=>b);
}
patch('const p=read(i), item=send', 'await new Promise(ok=>{process.once(\'message\',j=>{assert.equal(i,j);ok()});process.send(i);}); const p=read(i), item=send');
patch('trial(process.argv[4]).catch','trial(process.argv[4]).then(()=>{process.send(-1);process.disconnect()}).catch');
const start=source.indexOf('      for(const build of order){'),end=source.indexOf('      for(const key of order)',start);
assert.ok(start>=0&&end>start);
patch(source.slice(start,end),`
      await alternate(order,flags,folder,run,framesTotal,image,runs.length);
      for(const build of order)run[build]=JSON.parse(fs.readFileSync(path.join(folder,build+'.json')));`.replace('framesTotal','232*hz'));
patch('one268-','pair268-');
if(name==='sameIndependent'){
  // A/A measures scheduling variation with both arms on the frozen code.
  patch("build==='before'?control:root","control");
}
if(name.startsWith('imageOnly')){
  // Run the new sources in both heaps. Only the built-in image differs.
  patch("build==='before'?control:root","root");
}
function arm(build,flags,folder,spec){
  const child=cp.fork(__filename,[control,name,spec,'--child',build,folder],{execArgv:flags,windowsHide:true});
  let next;
  const end=new Promise((resolve,reject)=>{
    child.once('error',reject);
    child.once('exit',(code,signal)=>code===0?resolve():reject(Error(build+' exited '+code+' '+signal)));
  });
  const receive=expected=>Promise.race([
    new Promise((resolve,reject)=>child.once('message',i=>i===expected?resolve():reject(Error('Unexpected worker ack '+i)))),
    end.then(()=>{if(expected!==-1)throw Error('Worker exited before ack '+expected);})
  ]);
  next=receive(0);
  return {child,end,ready:next,step(i,n){
    const ack=receive(i===n-1?-1:i+1);
    child.send(i);
    return ack;
  }};
}
async function alternate(order,flags,folder,run,n,image,index){
  const arms=[],task=process.env.CODEX_ACTIVITY_FILE;
  // The parent only sends the index. Each child reads from the same
  // private fixture outside send() and checks its own delivery health.
  let timeout;
  try{

    for(const k of order)arms.push(arm(k,k==='after'&&image?[...flags,image]:flags,folder,run.spec));
    const dispatch=async()=>{
      await Promise.all(arms.map(a=>a.ready));
      for(let i=0;i<n;i++){
        const j=(i+(run.hz%2===0?Math.floor(i/run.hz):0))&1;
        await arms[j].step(i,n);
        await arms[1-j].step(i,n);
        if(task&&((i+1)%100===0||i+1===n)){
          fs.writeFileSync(task+'.part',JSON.stringify({stage:'Trial '+(index+1)+' of '+args.length+' · both workers acknowledged',completed:i+1,total:n}));
          fs.renameSync(task+'.part',task);
        }
      }
      await Promise.all(arms.map(a=>a.end));
    };
    await Promise.race([dispatch(),new Promise((_,reject)=>{timeout=setTimeout(()=>reject(Error('Paired worker timeout')),240000);})]);
  }finally{
    clearTimeout(timeout);
    for(const a of arms)if(a.child.exitCode===null&&a.child.signalCode===null)a.child.kill();
    await Promise.allSettled(arms.map(a=>a.end));
  }
  run.interleaved=true;
}
const execute=new Function('require','__dirname','alternate','return (async()=>{'+source+'\n})();');
execute(require,__dirname,alternate).catch(e=>{console.error(e);process.exitCode=1;});
