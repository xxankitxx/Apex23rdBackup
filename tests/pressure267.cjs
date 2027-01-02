'use strict';
// Keep Doc 259/260's input generator, warm-up rule, assertions and stage
// clocks. Add only host clock stamps OUTSIDE the measured region. A native
// Windows QPC timestamp lets us match each row with concurrent PDH samples.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
let code=fs.readFileSync(path.join(__dirname,'pressure259.cjs'),'utf8');
function swap(a,b){
  assert.equal(code.split(a).length,2,a);
  code=code.replace(a,()=>b);
}
const readFileTimes=require('./filetap265.cjs')(fs);
swap('docs/evidence259','docs/evidence267');
swap('pressure259-','pressure267-');
swap('const pre=fixed()', 'const at=Number(process.hrtime.bigint()/1000n)/1000,pre=fixed()');
swap('return {elapsed:ms(b-a)','return {io:readFileTimes(),at,elapsed:ms(b-a)');
swap("runs.push(await trial(spec));",`runs.push(await trial(spec));
      const target=process.env.CODEX_ACTIVITY_FILE;
      if(target) {
        fs.writeFileSync(target+'.part',JSON.stringify({stage:'Checked input, snapshots, sells and account parity',completed:runs.reduce((v,r)=>v+r.accepted,0)}));
        fs.renameSync(target+'.part',target);
      }`);
assert.match(process.argv[3],/^[a-zA-Z0-9_-]+$/);
assert.ok(!fs.existsSync(path.join(__dirname,'../docs/evidence267',process.argv[3]+'.json')));
new Function('require','__dirname','readFileTimes',code)(require,__dirname,readFileTimes);
