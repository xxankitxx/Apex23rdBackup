'use strict';
// Test-only preload. Time actual OS calls inside both writeFileSync(Buffer)
// and the explicit write loop. Never read a payload or retain a pathname.
module.exports=function tap(fs){
  const matches=p=>typeof p==='string'&&/[\\/]snapshot-\d+(?:\.ready)?\.tmp$/.test(p);
  const old={open:fs.open,openSync:fs.openSync,writeSync:fs.writeSync,closeSync:fs.closeSync};
  const fds=new Map();
  const now=()=>performance.now(),ms=n=>Math.round(n*1e4)/1e4;
  let last=null;
  fs.openSync=function(p,...args){
    if(!matches(p))return old.openSync.call(this,p,...args);
    const t=now(),fd=old.openSync.call(this,p,...args);
    fds.set(fd,{open:ms(now()-t),data:0,bytes:0,close:0});
    return fd;
  };
  fs.open=function(p,...args){
    if(!matches(p))return old.open.call(this,p,...args);
    const cb=args.pop(),t=now();
    return old.open.call(this,p,...args,(err,fd)=>{
      if(!err)fds.set(fd,{open:0,prior:ms(now()-t),data:0,bytes:0,close:0});
      cb(err,fd);
    });
  };
  fs.writeSync=function(fd,...args){
    const io=fds.get(fd);
    if(!io)return old.writeSync.call(this,fd,...args);
    const t=now(),n=old.writeSync.call(this,fd,...args);
    io.data+=ms(now()-t);io.bytes+=n;
    return n;
  };
  fs.closeSync=function(fd){
    const io=fds.get(fd);
    if(!io)return old.closeSync.call(this,fd);
    fds.delete(fd);
    const t=now();
    try{return old.closeSync.call(this,fd);}
    finally{io.close=ms(now()-t);if(io.bytes)last=io;}
  };
  return ()=>{const result=last;last=null;return result;};
};
