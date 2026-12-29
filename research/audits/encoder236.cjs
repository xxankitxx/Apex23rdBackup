'use strict';
// Measure only the encoder, giving both versions the same in-memory generated
// objects with shared references intact. Never read price history or live files.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {rig}=require('../../tests/observer187.cjs'),{message,settings}=require('./observer_compare234.cjs');
const source=path.resolve(__dirname,'../../apex/session_evidence.cjs');
const versions=[path.resolve(process.argv[2],'apex/session_evidence.cjs'),source];
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'obs236-'));
const script=path.join(temp,'capture.cjs');
const metric=()=>({before:[],after:[]});
const result=metric();
try{
  fs.writeFileSync(script,fs.readFileSync(source,'utf8').replace('function encode(pack,sec){','function encode(pack,sec){ global.actual236=pack;'));
  const o=rig({script,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
  try{
    for(let i=0;i<=304;i++){
      const [t,a,p]=message(i,8);o.now=t;o.pipe.emit('line',a);o.pipe.emit('line',p);
    }
    const pack=global.actual236,bytes=Buffer.from(JSON.stringify(pack));
    const enc=versions.map(v=>require(v).encoder(global.window.ApexResearch.origin));
    assert.ok(enc.every(fn=>fn(pack).equals(bytes)));
    for(let i=0;i<400;i++){
      for(const j of (i%2?[1,0]:[0,1])){
        const f=enc[j],t=process.hrtime.bigint(),buf=f(pack);
        const ms=Number(process.hrtime.bigint()-t)/1e6;
        assert.ok(bytes.equals(buf));
        if(i>=80)result[j?'after':'before'].push(+ms.toFixed(4));
      }
    }
    const stat=a=>{
      a=a.slice().sort((x,y)=>x-y);
      return [.5,.95,.99,1].map(q=>a[Math.ceil(a.length*q)-1]);
    };
    console.log(JSON.stringify({bytes:bytes.length,before:stat(result.before),after:stat(result.after),samples:result}));
  }finally{o.stop();}
}finally{delete global.actual236;fs.rmSync(temp,{recursive:true,force:true});}
