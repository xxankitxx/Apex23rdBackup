'use strict';
// Compare the existing prepared configuration with a separately prepared
// candidate. Do not let the candidate be the only one with cached code.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
let s=fs.readFileSync(path.join(__dirname,'startup260.cjs'),'utf8');
function sub(k,v){assert.equal(s.split(k).length,2);s=s.replace(k,()=>v);}
assert.ok(process.argv.includes('--primed')&&!process.argv.includes('--experiment')&&!process.argv.includes('--prototype'));
s=s.replaceAll('docs/evidence260','docs/evidence262');
sub('let prepMs;', 'const prepMs={};');
sub("if(primed&&b==='after')", "if(primed)");
sub("path.join(box,'prepared')","path.join(box,'prepared-'+b)");
sub('if(prepMs===undefined)','if(prepMs[b]===undefined)');
sub('prepMs=performance.now()', 'prepMs[b]=performance.now()');
sub('apex-cold260-','apex-cold262-');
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
    }
    for(let n=0;n<batches;n++){`);
  sub("b==='after'||(prototype&&b!=='before')?after:before","roots[b]");
}
if(process.argv.includes('--instrument')){
  sub('const clock={preload:t()},',`const clock={preload:t(),fileCount:0,fileMs:0},`);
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
new Function('require','__dirname',s)(require,__dirname);
