'use strict';
// Empty stdin only. Check both the physical source fallback and a loader
// providing different in-memory source. No edits to either worker tree.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const os=require('node:os'),crypto=require('node:crypto'),mod=require('node:module');
const {spawnSync}=require('node:child_process');
const extra=name=>'\r\n// source probe '+name+' Ω\r\n// end\r';
if(require.main!==module){
  const {fileURLToPath}=require('node:url');
  const hashes=[],loaded=[];
  const create=crypto.createHash;
  crypto.createHash=function(algorithm,...args){
    const h=create(algorithm,...args),digest=h.digest;
    h.digest=function(...args){
      const result=digest.apply(this,args);
      if(algorithm==='sha256')hashes.push(result);
      return result;
    };
    return h;
  };
  if(process.env.TEST_CAPTURE==='yes'){
    mod.registerHooks({load(url,context,next){
      const item=next(url,context);
      if(!url.startsWith('file:')||!url.endsWith('.js'))return item;
      const name=path.basename(fileURLToPath(url),'.js');
      loaded.push(name);
      return {...item,source:item.source+extra(name)};
    }});
  }else mod.registerHooks=undefined;
  process.once('exit',()=>fs.writeFileSync('probe.json',JSON.stringify({hashes,loaded})));
  return;
}
const {settings}=require('./premium232.cjs');
const roots=[...new Set([...process.argv.slice(2).map(p=>path.resolve(p)),path.resolve(__dirname,'..')])];
const core=['levels','stocks','flows','model','research'];
const studies=['entry253','exit253','studies253'];
const accounts=['accounts254','learning254','sr-paper','sr-level-books','premium-lab','discovery234','forward234','execution234'];
const files=[...core.map(k=>'insight-'+k),'insight-extremes','sr-history','sr-paper','sr-level-books','premium-lab',
  'discovery234','execution234','forward234',...studies,'accounts254','learning254'];
let runs=0;
for(const root of roots)for(const capture of typeof mod.registerHooks==='function'?[false,true]:[false]){
  const box=fs.mkdtempSync(path.join(os.tmpdir(),'loader265-'));
  try{
    const env={APEX_SR_PAPER:JSON.stringify(settings),APEX_GATEWAY_BUILD_ID:'abcd1234',APEX_OBSERVER_NS:'123',TEST_CAPTURE:capture?'yes':'no'};
    for(const k of ['SystemRoot','WINDIR','TEMP','TMP','PATH'])if(process.env[k])env[k]=process.env[k];
    const p=spawnSync(process.execPath,['-r',__filename,path.join(root,'apex/session_evidence.cjs'),box,box],
      {cwd:box,env,input:'',windowsHide:true,encoding:'utf8',timeout:15000});
    assert.equal(p.status,0,p.stderr);
    assert.match(p.stderr,/input closed by the gateway after 0 publications/);
    assert.doesNotMatch(p.stderr,/unavailable|uncaught/);
    assert.deepEqual(fs.readdirSync(box),['probe.json']);
    const {hashes,loaded}=JSON.parse(fs.readFileSync(path.join(box,'probe.json')));
    assert.deepEqual(loaded,capture?files:[]);
    function expected(names,seed='',prefix='',suffix=''){
      const text=names.map(name=>{
        const id=prefix+name;
        const raw=fs.readFileSync(path.join(root,'apex/static',id+'.js'),'utf8')+(capture?extra(id):'');
        return name+'\0'+raw.replace(/\r\n/g,'\n')+'\0';
      }).join('');
      return crypto.createHash('sha256').update(seed+text+suffix).digest('hex');
    }
    const score=expected(core,'','insight-'),study=expected(studies,score.slice(0,24));
    const worker=fs.readFileSync(path.join(root,'apex/session_evidence.cjs'),'utf8');
    const suffix=root===path.resolve(__dirname,'..')||worker.includes("digest.update('session_evidence.cjs")
      ?'session_evidence.cjs\0'+worker.replace(/\r\n/g,'\n')+'\0':'';
    assert.deepEqual(hashes,[score,study,expected(accounts,study.slice(0,24),'',suffix)]);
    runs++;
  }finally{fs.rmSync(box,{recursive:true,force:true});}
}
console.log(JSON.stringify({trees:roots.length,runs,digests:runs*3,capture:typeof mod.registerHooks==='function'}));
