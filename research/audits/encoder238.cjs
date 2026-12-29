'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {rig}=require('../../tests/observer187.cjs'),{message,settings}=require('./observer_compare234.cjs');
const initial=fs.readFileSync(path.join(process.argv[2],'apex/session_evidence.cjs'),'utf8');
const code=initial.slice(initial.indexOf('function encoder(origin)'),initial.indexOf('module.exports='));
const temp=fs.mkdtempSync(path.join(os.tmpdir(),'enc238-'));
const variants={
 original:code,
 native:code.replace("if(r.id==='flow'||r.id==='anchor')plain(r);","if(r.id==='flow')plain(r);").replace('else once(r,fields);','else once(r,plain);'),
 mixed:code.replace("if(r.id==='flow'||r.id==='anchor')plain(r);","if(r.id==='flow')plain(r);else if(!r.facts||r.id==='anchor')once(r,plain);"),
 full:code.replace("if(r.id==='flow'||r.id==='anchor')plain(r);","if(r.id==='flow')plain(r);"),
 plain:"function encoder(){return pack=>Buffer.from(JSON.stringify(pack))}"
};
const script=path.join(temp,'capture.cjs'),results=[];
try{
  fs.writeFileSync(script,initial.replace('function encode(pack,sec){','function encode(pack,sec){ global.current238=pack;'));
  for(const width of [150,10,8]){
    const o=rig({script,env:{APEX_SR_PAPER:JSON.stringify(settings)}});
    try{
      const enc=Object.values(variants).map(v=>new Function(v+';return encoder;')()(global.window.ApexResearch.origin));
      const times=Object.keys(variants).map(()=>[]);
      let size=0;
      for(let i=0;i<=136;i++){
        const [t,a,p]=message(i,width);o.now=t;o.pipe.emit('line',a);o.pipe.emit('line',p);
        if(i%4)continue;
        const pack=global.current238,expected=Buffer.from(JSON.stringify(pack));
        size+=expected.length;
        for(let k=0;k<10;k++)for(let j=0;j<enc.length;j++){
          const n=(k+j)%enc.length,fn=enc[n];
          const start=process.hrtime.bigint(),bytes=fn(pack);
          const ms=Number(process.hrtime.bigint()-start)/1e6;
          assert.ok(bytes.equals(expected));
          if(i>=24)times[n].push(ms);
        }
      }
      const stat=times.map(a=>{a.sort((x,y)=>x-y);return [.5,.95,.99,1].map(q=>+a[Math.ceil(q*a.length)-1].toFixed(4))});
      results.push({width,size,n:times[0].length,stats:Object.fromEntries(Object.keys(variants).map((k,i)=>[k,stat[i]]))});
    }finally{o.stop();}
  }
}finally{delete global.current238;fs.rmSync(temp,{recursive:true,force:true});}
console.log(JSON.stringify(results));
