'use strict';
// Compare the existing prepared configuration with a separately prepared
// candidate. Do not let the candidate be the only one with cached code.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
let s=fs.readFileSync(path.join(__dirname,'startup260.cjs'),'utf8');
function sub(k,v){assert.equal(s.split(k).length,2);s=s.replace(k,()=>v);}
assert.ok(process.argv.includes('--primed')&&!process.argv.includes('--experiment')&&!process.argv.includes('--prototype'));
s=s.replaceAll('docs/evidence260','docs/evidence268');
sub('let prepMs;', 'const prepMs={};');
sub("if(primed&&b==='after')", "if(primed)");
sub("path.join(box,'prepared')","path.join(box,'prepared-'+b)");
sub('if(prepMs===undefined)','if(prepMs[b]===undefined)');
sub('prepMs=performance.now()', 'prepMs[b]=performance.now()');
sub('apex-cold260-','apex-cold268-');
sub("flags.push('--no-lazy');\n      env.NODE_COMPILE_CACHE", "flags.push('--no-lazy');\n      if(b==='after')flags.push(require('./image268.cjs')(box,flags));\n      env.NODE_COMPILE_CACHE");
sub('const r=create.apply(this,args),emit=r.emit;', 'const r=create.apply(this,args),emit=r.emit;clock.created=t();');
sub('const clock={preload:t()},', "const clock={preload:t(),image:process.execArgv.some(k=>k.startsWith('--snapshot-blob='))},");
sub('assert.ok(tm.preload>0', "assert.equal(tm.image,b==='after');assert.ok(tm.preload>0");
sub('rows.push({build:b,n,...tm','rows.push({build:b,n,origin:Number(BigInt(env.TEST_ORIGIN)/1000n)/1000,...tm');
// Optional matched parent directory, path length and disk. Only static code
// is copied. The raw comparison does not alter the target under measurement.
sub('{hash:expected,node:','{hash:expected,siblings:process.argv.includes("--siblings"),node:');
if(process.argv.includes('--siblings')){
  sub('for(let n=0;n<batches;n++){',`
    const roots={};
    for(const [kind,dir] of [['before',before],['after',after]]){
      const dest=roots[kind]=path.join(box,kind==='before'?'workerA':'workerB');
      fs.mkdirSync(path.join(dest,'apex/static'),{recursive:true});
      const files=['session_evidence.cjs',...fs.readdirSync(path.join(dir,'apex/static'))
        .filter(k=>k.endsWith('.js')).map(k=>'static/'+k)];
      for(const file of files)fs.copyFileSync(path.join(dir,'apex',file),path.join(dest,'apex',file));
      if(process.argv.includes('--sink-only')){
        // Reproduce the discarded log experiment in these scratch copies only.
        // Do not change logging when comparing the two shipped builds.
        for(const file of files)fs.copyFileSync(path.join(after,'apex',file),path.join(dest,'apex',file));
        if(kind==='after'){
          const p=path.join(dest,'apex','session_evidence.cjs');
          const old="  const sink=process.stderr&&typeof process.stderr.write==='function'?process.stderr:null;";
          const trial=[
            "  function logSink(){",
            "    if(require.main===module&&process.platform==='win32')try{",
            "      if(fs.fstatSync(2).isFile())return {write(line){",
            "        const bytes=Buffer.from(line);",
            "        for(let at=0;at<bytes.length;){",
            "          const n=fs.writeSync(2,bytes,at,bytes.length-at);",
            "          if(!n)throw Error('Short observer log write');",
            "          at+=n;",
            "        }",
            "      }};",
            "    }catch{}",
            "    return process.stderr&&typeof process.stderr.write==='function'?process.stderr:null;",
            "  }",
            "  const sink=logSink();"
          ].join(String.fromCharCode(10));
          const code=fs.readFileSync(p,'utf8');
          assert.equal(code.split(old).length,2);
          fs.writeFileSync(p,code.replace(old,trial));
        }
      }
    }
    for(let n=0;n<batches;n++){`);
  sub("b==='after'||(prototype&&b!=='before')?after:before","roots[b]");
}
if(process.argv.includes('--reverse')){
  sub('if(n%2)order.reverse();','if(!(n%2))order.reverse();');
}
if(process.argv.includes('--instrument')){
  sub('preload:t(),image:',`preload:t(),fileCount:0,fileMs:0,image:`);
  sub('fs.renameSync=function',`
  const read=fs.readFileSync;
  fs.readFileSync=function(file,...args){
    if(!String(file).endsWith('.js'))return read.call(this,file,...args);
    const started=t();
    try{return read.call(this,file,...args);}
    finally{clock.fileCount++;clock.fileMs+=t()-started;clock.last=t();}
  };
  fs.renameSync=function`);
}
if(process.argv.includes('--profile')){
  // Diagnostic only, never installed on the production interpreter.
  sub('fs.renameSync=function',`
    const mod=require('node:module'),orig=mod.prototype.require;
    clock.load=[];
    mod.prototype.require=function(name,...rest){
      const begin=t();
      try{return orig.call(this,name,...rest)}
      finally{clock.load.push([name.split(/[\\\\/]/).pop(),begin,t()-begin])}
    };
    fs.renameSync=function`);
}
if(process.argv.includes('--log')){
  // The recorder passes an append-mode file, whereas the older launch
  // harness captures stderr through a pipe. Time file setup separately.
  sub("env.TEST_ORIGIN=String",`const output=path.join(temp,'log.txt');
    const log=fs.openSync(output,'a');
    env.TEST_ORIGIN=String`);
  sub("input:payload,env,windowsHide:true","input:payload,env,stdio:['pipe','ignore',log],windowsHide:true");
  sub("assert.equal(job.status",`fs.closeSync(log);
    job.stderr=fs.readFileSync(output,'utf8');
    assert.equal(job.status`);
}
sub("{hash:expected,siblings:", "{hash:expected,stderrFile:process.argv.includes('--log'),siblings:");
new Function('require','__dirname',s)(require,__dirname);
