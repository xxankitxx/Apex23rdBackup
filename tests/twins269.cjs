'use strict';
// Second-stage A/A controls. Keep the benchmark, generated data, image
// selection and process entry point intact. Select the same frozen worker
// on both arms through alternate268's existing sameIndependent branch.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const name=process.argv[3];
assert.ok(['alt2Control','image5Control'].includes(name));
const file=path.join(__dirname,'bench269.cjs');
const src=fs.readFileSync(file,'utf8');
const call="read('alternate')";
assert.equal(src.split(call).length,2);
const use=src.replace(call,call+'.replace("name===\'sameIndependent\'","name===\'"+name+"\'")');
new Function('require','__dirname','__filename',use)(require,__dirname,__filename);
