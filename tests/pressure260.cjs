'use strict';
// Reuse exactly the Doc 259 workload, clock placement and checks. Only the
// receipt directory changes. Never overwrite an earlier result.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const text=fs.readFileSync(path.join(__dirname,'pressure259.cjs'),'utf8');
assert.equal(text.split("docs/evidence259").length,2);
assert.match(process.argv[3],/^[a-z0-9_-]+$/i);
assert.ok(!fs.existsSync(path.join(__dirname,'../docs/evidence260',process.argv[3]+'.json')));
new Function('require','__dirname',text.replace('docs/evidence259','docs/evidence260'))(require,__dirname);
