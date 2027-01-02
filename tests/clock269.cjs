'use strict';
// Second direct-clock pair. Only the two destination file names change.
// Driver and assertions are inherited unchanged from the initial pair.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const fixture=fs.readFileSync(path.join(__dirname,'bench269.cjs'),'utf8');
const match="once(read('clock'),";
assert.equal(fixture.split(match).length,2);
assert.equal(process.argv[3],'--clock');
const program=fixture.replace(match,"once(read('clock').replaceAll('clock-reverse.json','more-clock-reverse.json').replaceAll('clock.json','more-clock.json'),");
new Function('require','__dirname','__filename',program)(require,__dirname,__filename);
