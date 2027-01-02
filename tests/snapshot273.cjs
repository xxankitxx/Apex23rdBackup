'use strict';
// Isolated real files. Simulate adapters that ignore or reject bigint options
// without disabling any ownership, size or link checks.
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const {test}=require('node:test');
const {snapshotWriter}=require('../apex/session_evidence.cjs');

function exercise(mode,fn){
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'apex-owner273-'));
  const primary=path.join(dir,'test.tmp'),current=path.join(dir,'current.json');
  const io={...fs};
  for(const op of ['lstatSync','fstatSync']){
    io[op]=(pathOrFd,opts)=>{
      if(mode==='unsupported'&&opts?.bigint)throw Object.assign(Error('bigint unsupported'),{code:'ENOTSUP'});
      if(mode==='unsafe'||mode==='missing'){
        const v=fs[op](pathOrFd,opts);
        v.ino=mode==='unsafe'?Number.MAX_SAFE_INTEGER+1:undefined;
        return v;
      }
      if(mode==='mixed'&&op==='fstatSync')return fs[op](pathOrFd,opts);
      if(mode==='birthtime'&&op==='lstatSync'){
        const v=fs[op](pathOrFd);v.birthtimeMs+=1;return v;
      }
      return fs[op](pathOrFd);
    };
  }
  // Numeric adapters need an exactly representable inode. Simulate such
  // a provider also on Windows volumes where node's numeric stat rounds it.
  if(!['unsafe','missing'].includes(mode)){
    const ids=new Map();
    for(const op of ['lstatSync','fstatSync']){
      const stat=io[op];
      io[op]=(p,opts)=>{
        const x=stat(p,opts),k=fs[op](p,{bigint:true}).ino;
        if(!ids.has(k))ids.set(k,ids.size+1);
        x.ino=typeof x.ino==='bigint'?BigInt(ids.get(k)):ids.get(k);
        return x;
      };
    }
  }
  const writer=snapshotWriter(io,primary,false);
  try{
    fs.writeFileSync(current,'earlier',{flag:'wx'});
    fn(writer,current);
  }finally{
    writer.close();
    fs.rmSync(dir,{recursive:true,force:true});
  }
}
for(const mode of ['numeric','unsupported','mixed']){
  test('publish with exact '+mode+' stat identity',()=>exercise(mode,(w,current)=>{
    for(const text of ['first','second']){
      const p=w.write(Buffer.from(text),{});
      w.place(p,current);
      w.placed(p,false);
      assert.equal(fs.readFileSync(current,'utf8'),text);
    }
  }));
  for(const action of ['replace','truncate','link']){
    test(mode+' refuses '+action+' before placement',()=>exercise(mode,(w,current)=>{
      const p=w.write(Buffer.from('owner'),{});
      if(action==='replace'){
        fs.renameSync(p,p+'.old');
        fs.writeFileSync(p,'other',{flag:'wx'});
      }else if(action==='link')fs.linkSync(p,p+'.other');
      else fs.truncateSync(p,1);
      assert.throws(()=>w.place(p,current),/staging file changed/);
      assert.equal(fs.readFileSync(current,'utf8'),'earlier');
      w.close();
      if(action!=='truncate')assert.equal(fs.readFileSync(p,'utf8'),action==='replace'?'other':'owner');
    }));
  }
}
for(const mode of ['unsafe','missing','birthtime']){
  test('refuse '+mode+' identity',()=>exercise(mode,(w,current)=>{
    assert.throws(()=>w.place(w.write(Buffer.from('owner'),{}),current),/staging file changed/);
    assert.equal(fs.readFileSync(current,'utf8'),'earlier');
  }));
}
