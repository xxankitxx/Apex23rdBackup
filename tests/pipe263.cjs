'use strict';
// Both temporary workers use the Doc 260 prepared configuration.
// Keep the full Doc 259 trace, account and delivery assertions intact.
const fs=require('node:fs'), path=require('node:path'),assert=require('node:assert/strict');
let s=fs.readFileSync(path.join(__dirname,'pipe260.cjs'),'utf8');
assert.equal(s.split("if(build==='after'){").length,2);
s=s.replace("if(build==='after'){","{")
   .replace('docs/evidence260','docs/evidence263')
   .replace('pipe260-','pipe263-');
new Function('require','__dirname',s)(require,__dirname);
