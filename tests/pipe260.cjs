'use strict';
// Reuse Doc 259's generated 5 Hz producer, assertion set and trace. The
// after process is started like the prepared worker, with a private cache.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
let code=fs.readFileSync(path.join(__dirname,'pipe259.cjs'),'utf8');
function replace(k,v){
  assert.equal(code.split(k).length,2);
  code=code.replace(k,()=>v);
}
replace("docs/evidence259","docs/evidence260");
replace("pipe259-","pipe260-");
const timing=code.slice(code.indexOf('const start=Date.now()+2600;'),code.indexOf('const env={APEX_OBSERVER_NS:'));
assert.ok(timing.includes('trace.toString()'));
replace(timing,'');
replace("child=spawn(process.execPath,['--max-old-space-size=96','--max-semi-space-size=16','-r',clock,script,disk,disk],",`
    const args=['--max-old-space-size=96','--max-semi-space-size=16'];
    if(build==='after'){
      env.NODE_COMPILE_CACHE=path.join(disk,'bytecode');
      args.unshift('--no-lazy');
      const empty=path.join(disk,'empty');
      fs.mkdirSync(empty);
      execFileSync(process.execPath,[...args,script,empty,empty],
        {cwd:empty,input:'',env,windowsHide:true,stdio:'pipe',timeout:30000});
      assert.ok(fs.existsSync(env.NODE_COMPILE_CACHE)&&!fs.existsSync(path.join(empty,'current.json')));
    }
    ${timing}
    child=spawn(process.execPath,[...args,'-r',clock,script,disk,disk],`);
new Function('require','__dirname',code)(require,__dirname);
