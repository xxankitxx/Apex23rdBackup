'use strict';
// Time complete snapshot encodings of identical generated objects, with no disk in timer.
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const {message,settings}=require('./observer_compare234.cjs');
const {rig,day,base}=require('../../tests/observer187.cjs');
const prior=path.resolve(process.argv[2]);
const folder=fs.mkdtempSync(path.join(os.tmpdir(),'encode243-'));
const results=[];
try{
  const script=path.join(folder,'test.cjs');
  const source=fs.readFileSync(path.join(prior,'apex/session_evidence.cjs'),'utf8');
  fs.writeFileSync(script,source.replace('let bytes=encode(pack,sec);','global.onPack(pack,win.ApexResearch.origin);let bytes=encode(pack,sec);'));
  const compare=require(path.resolve(prior,'apex/session_evidence.cjs')).encoder;
  const after=require('../../apex/session_evidence.cjs').encoder;
  let i=0;
  const steps=[0,12,13,16,32,100,240,400,640,960,1176];
  global.onPack=(pack,origin)=>{
    if(!steps.includes(i))return;
    const expected=Buffer.from(JSON.stringify(pack));
    const enc=[compare(origin),x=>Buffer.from(JSON.stringify(x)),after(origin)];
    const us=enc.map(()=>[]);
    for(let j=0;j<54;j++)for(let a=0;a<enc.length;a++){
      const k=(j+a)%enc.length;
      const start=process.hrtime.bigint();
      const bytes=enc[k](pack);
      us[k].push(Math.round(Number(process.hrtime.bigint()-start)/1000));
      assert(bytes.equals(expected));
    }
    results.push({i,bytes:expected.length,held:!!pack.held,n:pack.analysis.series?.length,
      ladders:pack.analysis.books?.length,events:pack.analysis.queue?.events?.length,
      lengths:Object.fromEntries(Object.keys(pack).map(k=>[k,JSON.stringify(pack[k])?.length])),
      medians:us.map(g=>g.slice(6).sort((a,b)=>a-b)[23]),us});
  };
  const r=rig({script,env:{APEX_SR_PAPER:JSON.stringify(settings)},hrtime:process.hrtime.bigint});
  const pos={id:2,key:'NIFTY|OPT|'+day+'|25000|CE',rr:'CE',expiry:day,strike:25000,qty:975,entry:100.25,
             trigger_t:base+3,t_in:base+3.2,src:'apex_edge'};
  try{
    for(i=0;i<=1176;i++){
      const [t,a,p]=message(i,10);
      const s=JSON.parse(p.split('\t')[1]);
      if(i>=13&&i<1176)s.pos=pos;
      r.now=t+.2;r.pipe.emit('line',a);
      r.pipe.emit('line',(i*2+2)+'\t'+JSON.stringify(s));
    }
    const last=r.read();
    assert.equal(last.health.failures,0);
    assert.equal(last.srObserver.publications,1177);
    assert.equal(last.srObserver.publicationGaps,0);
    assert.deepEqual(results.map(r=>r.i),steps);
  }finally{r.stop();delete global.onPack;}
}finally{fs.rmSync(folder,{recursive:true,force:true});}
fs.writeFileSync(process.argv[3],JSON.stringify(results)+'\n');
for(const r of results)console.log(r.i,r.n,r.bytes,r.medians.join('/'));
