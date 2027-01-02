'use strict';
// Actual CLI, source-capture fallback and receipt identity. All writes private.
const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path');
const {spawnSync}=require('node:child_process'),{createHash}=require('node:crypto');
const {settings,input}=require('./premium232.cjs'),{base}=require('./observer187.cjs');
const script=path.resolve(__dirname,'../apex/session_evidence.cjs');
const box=fs.mkdtempSync(path.join(os.tmpdir(),'hooks262-'));
const packets=[0,1,2].map(i=>{
  const {s,packet}=input(i,{extra:{champion:'conductor'}});
  return 'anchors\t'+JSON.stringify(packet)+'\n'+(2+2*i)+'\t'+JSON.stringify(s)+'\n';
}).join('');
try{
  const hook=path.join(box,'pre.cjs');
  fs.writeFileSync(hook,`
    const fs=require('node:fs'),m=require('node:module'),register=m.registerHooks;
    const mode=process.env.PROBE;
    Date.now=()=>${base*1000}+2000;
    const read=fs.readFileSync;
    let removed=0,files=0;
    fs.readFileSync=function(p,...args){
      if(String(p).endsWith('.js'))files++;
      return read.call(this,p,...args);
    };
    if(mode==='missing')m.registerHooks=undefined;
    else if(mode==='throws')m.registerHooks=()=>{throw Error('test only')};
    else if(register)m.registerHooks=function(hook){
      const item=register(hook);
      return {deregister(){removed++;item.deregister()}};
    };
    process.on('exit',()=>fs.writeFileSync('instrument.json',JSON.stringify({removed,files})));
  `);
  const runs={};
  let reference;
  for(const mode of ['missing','throws','normal']){
    const dir=path.join(box,mode);
    fs.mkdirSync(dir);
    const env={APEX_SR_PAPER:JSON.stringify(settings),APEX_GATEWAY_BUILD_ID:'abcd1234',APEX_OBSERVER_NS:'123',PROBE:mode};
    for(const k of ['SystemRoot','WINDIR','TEMP','TMP','PATH'])if(process.env[k])env[k]=process.env[k];
    const p=spawnSync(process.execPath,['--no-lazy','-r',hook,script,dir,dir],{input:packets,cwd:dir,env,encoding:'utf8',timeout:30000,windowsHide:true});
    assert.equal(p.status,0,p.stderr);assert.match(p.stderr,/8\/8 verified/);
    const r=runs[mode]=JSON.parse(fs.readFileSync(path.join(dir,'instrument.json')));
    assert.equal(r.removed,+(mode==='normal'&&typeof require('node:module').registerHooks==='function'));
    const snap=JSON.parse(fs.readFileSync(path.join(dir,'current.json')));
    assert.equal(snap.health.sequence,6);
    assert.equal(snap.srObserver.publications,3);
    const files=Object.fromEntries(fs.readdirSync(dir).filter(n=>n!=='instrument.json').map(n=>
      [n,createHash('sha256').update(fs.readFileSync(path.join(dir,n))).digest('hex')]));
    assert.ok(Object.keys(files).length>=10);
    reference??=files;
    assert.deepStrictEqual(files,reference);
  }
  if(runs.normal.removed)assert.ok(runs.normal.files<=runs.missing.files);
  console.log(JSON.stringify({runs,identicalFiles:Object.keys(reference).length}));
}finally{fs.rmSync(box,{recursive:true,force:true});}
