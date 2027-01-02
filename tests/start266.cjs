'use strict';
// A stale file may occupy the primary path again after each successful
// atomic replacement. Never extend the previous fallback name indefinitely.
const assert=require('node:assert/strict'),fs=require('node:fs');
const os=require('node:os'),path=require('node:path');

function exercise(root,frozen){
  const {snapshotWriter}=require(path.resolve(root,'apex/session_evidence.cjs'));
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'start266-'));
  const primary=path.join(dir,'snapshot-100.tmp'),current=path.join(dir,'current.json');
  const foreign=new Map(),lengths=[];
  // Make the 255-character component limit deterministic across filesystems.
  const io={...fs,openSync(name,flags){
    assert.equal(flags,'wx');
    const n=path.basename(name).length;
    lengths.push(n);
    if(n>255)throw Object.assign(Error('Oversized temporary name'),{code:'ENAMETOOLONG'});
    return fs.openSync(name,flags);
  }};
  const writer=snapshotWriter(io,primary,false);
  let published=0,blocked=0;
  function occupy(file){
    const contents='foreign file '+foreign.size;
    fs.writeFileSync(file,contents,{flag:'wx'});
    foreign.set(file,contents);
  }
  try{
    occupy(primary);
    for(let i=1;i<=34;i++){
      let tmp;
      try{tmp=writer.write(Buffer.from(String(i)),{});}
      catch(e){
        if(!frozen||e.code!=='ENAMETOOLONG')throw e;
        blocked++;
        assert.equal(fs.readFileSync(current,'utf8'),String(published));
        if(blocked===3)break;
        continue;
      }
      writer.place(tmp,current);
      writer.placed(tmp,false);
      assert.equal(fs.readFileSync(current,'utf8'),String(i));
      published++;
      // 32 collisions followed by two ordinary replacements.
      if(i<32)occupy(tmp);
    }
    writer.close();
    for(const [file,contents] of foreign)assert.equal(fs.readFileSync(file,'utf8'),contents);
    assert.equal(fs.readdirSync(dir).length,foreign.size+1);
    const longest=Math.max(...lengths);
    if(frozen){
      assert.ok(published>0&&published<32&&longest>255);
      assert.equal(blocked,3);
    }else{
      assert.equal(published,34);
      assert.equal(foreign.size,32);
      assert.ok(longest<=255);
    }
    return {published,blocked,foreign:foreign.size,longest};
  }finally{writer.close();fs.rmSync(dir,{recursive:true,force:true});}
}
const result={};
if(process.argv[2])result.frozen=exercise(process.argv[2],true);
result.current=exercise(path.join(__dirname,'..'),false);
console.log(JSON.stringify(result));
