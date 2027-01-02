'use strict';
// A JS accessor can change while encoding. It is not a wire input. Verify
// that the next ordinary row neither throws nor reuses the accessor's bytes.
const assert=require('node:assert/strict'),path=require('node:path');
const keys='id,label,budget,value,quality,points,overlap,breakdown,levels,reactions,observer,facts,detail,scope,face,matrix,reason,items'.split(',');
const row={...Object.fromEntries(keys.map(k=>[k,null])),id:'flow',items:['x']};
const pack=r=>({candidates:[['CE',{rows:[r]}]]});
const expected=Buffer.from(JSON.stringify(pack(row)));
let checks=0;
for(const root of [process.argv[2],path.join(__dirname,'..')].filter(Boolean)){
  const {encoder}=require(path.resolve(root,'apex/session_evidence.cjs'));
  for(const changed of [null,undefined,'x',{0:'x',length:1}]){
    const encode=encoder();
    let reads=0;
    encode(pack({...row,get items(){return ++reads===1?['x']:changed;}}));
    assert.ok(reads>0);
    for(let n=0;n<2;n++){
      assert.ok(encode(pack(row)).equals(expected),'stale flow bytes on recovery');
      checks++;
    }
  }
}
// Deliberately separate the misses. A tiny persistent sub-buffer must
// not keep every previous Node allocation slab alive. The test hook
// sees only the private array of generated rows.
const fs=require('node:fs');
const file=path.join(__dirname,'../apex/session_evidence.cjs');
const src=fs.readFileSync(file,'utf8');
const a=src.indexOf('function encoder(origin)'),b=src.indexOf('function boundedSnapshot',a);
assert.ok(a>0&&b>a);
let slots;
const make=new Function('capture',src.slice(a,b).replace('let flowIndex=0;','let flowIndex=0;capture(flowSlots);')+';return encoder;')(out=>slots=out);
const encode=make();
const boxes={candidates:[]};
for(let i=0;i<16;i++){
  for(let n=0;n<24;n++)Buffer.allocUnsafe(3500);
  boxes.candidates.push(['CE',{rows:[{...row,reason:'sample '+i+'₹'.repeat(420)}]}]);
  const expected=Buffer.from(JSON.stringify(boxes));
  assert.ok(encode(boxes).equals(expected));
  assert.ok(encode(boxes).equals(expected));
}
assert.equal(slots.length,16);
const used=slots.reduce((n,s)=>n+s.bytes.byteLength,0);
const backing=[...new Set(slots.map(s=>s.bytes.buffer))].reduce((n,b)=>n+b.byteLength,0);
assert.equal(used,backing);
console.log(JSON.stringify({checks,storageChecks:32,used,backing}));
