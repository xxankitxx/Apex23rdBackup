'use strict';
// Child timing experiments start at spawn. The separate arrival268.py
// experiment includes the actual Python selection, pin and digest check.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
module.exports=function image(box,flags){
  const file=path.join(box,'node.blob'), opt='--snapshot-blob='+file;
  const script=path.join(box,'init.cjs');
  assert.deepEqual([...flags].sort(),['--no-lazy','--max-old-space-size=96','--max-semi-space-size=16'].sort());
  if(!fs.existsSync(file)){
    const src=fs.readFileSync(path.resolve(__dirname,'../apex/observer_prepare.py'),'utf8');
    const line=/^_BUILTINS = "([^"]+)"$/m.exec(src)[1];
    assert.equal(line,"for(const k of ['fs','path','url','net','crypto'])require(k);");
    fs.writeFileSync(script,line,{flag:'wx'});
    const env={};
    for(const k of ['SystemRoot','WINDIR'])if(process.env[k])env[k]=process.env[k];
    const cmd=spawnSync(process.execPath,[...flags,'--build-snapshot',opt,script],
      {cwd:box,env,windowsHide:true,timeout:30000,encoding:'utf8',input:''});
    assert.equal(cmd.status,0,cmd.error||cmd.stderr);
    assert.equal(cmd.stderr+cmd.stdout,'');
    assert.ok(fs.statSync(file).size>0);
  }
  return opt;
};
