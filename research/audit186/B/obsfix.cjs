'use strict';
// runs a scenario file inside the scope of the tests/challenge171.cjs fake pipe/disk harness
const fs=require('node:fs'),path=require('node:path');
const dir=require('path').join(__dirname,'fix','tests').replace(/\\/g,'/');
const src=fs.readFileSync(path.join(dir,'challenge171.cjs'),'utf8');
const cut=src.indexOf("test('same-second restore");
const body=fs.readFileSync(path.resolve(process.argv[2]),'utf8');
new Function('require','__dirname','process',src.slice(0,cut)+'\n'+body+"\nDate.now=realNow;pipe?.emit('close');console.log({passed,failed});")(require,dir,process);
