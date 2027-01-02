'use strict';
// Generated inputs, frozen source and original public mutability.
const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..');
function load(folder,privateWorker){
  const w={evidenceObserver:privateWorker};
  new Function('window',fs.readFileSync(path.join(folder,'apex/static/insight-stocks.js'),'utf8'))(w);
  return function next(raw,i,interrupt=false){
    const {s,packet}=JSON.parse(raw),batch={brief:i%9===7};
    w.niftyBreadth=i%13===0?[]:[packet];
    w.observerInputs={state:s,shareStockTables:privateWorker};
    const answers=(i%2?['PE','CE']:['CE','PE']).map((side,n)=>{
      if(n&&interrupt)w.ApexStocks.interrupt();
      return w.ApexStocks(s,side,batch);
    });
    return answers.map(a=>[a,a.facts?.tradeVotes]);
  };
}
const before=load(process.argv[2],true),after=load(root,true),external=load(root,false),externalOld=load(process.argv[2],false);
let count=0,duplicates=0,bytes=0,held=0;
for(let i=0;i<320;i++){
  const {s,packet}=input(-2120+8*i,{price:100,f:0,extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,8,i,1);
  s.pos=i%4===1?{rr:'CE'}:null;
  if(s.pos)held++;
  for(const [j,row] of packet.stocks.entries())if(j%4)row[4]+=(i%13)*(j%3-1);
  if(i%5===3)packet.stocks.reverse();
  if(i%6===2)packet.stocks[i%50][4]=null;
  if(i%13===0)s.eq=[];
  const raw=JSON.stringify({s,packet}),x=before(raw,i),y=after(raw,i),z=external(raw,i);
  assert.deepStrictEqual(y,x);
  assert.equal(JSON.stringify(y),JSON.stringify(x));
  assert.deepStrictEqual(z,externalOld(raw,i));
  for(const p of [y,z]){
    const a=p[0][0].facts?.tables||[],b=p[1][0].facts?.tables||[];
    for(const t of a)if(b.includes(t)){
      assert.ok(!s.pos&&p===y);
      assert.match(t.title,/^(Missing weight by sector|Price source by name|Relative performance|The 50-name index roster)/);
      bytes+=Buffer.byteLength(JSON.stringify(t));duplicates++;
    }
    if(a.length&&b.length)assert.notEqual(a[0],b[0]);
  }
  count++;
}
assert.ok(duplicates>0&&bytes>0);
let cuts=0;
for(const idx of [1,2,13,26]){
  const {s,packet}=input(-2120,{price:100,f:0,extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,8,0,1);
  s.pos=null;
  const raw=JSON.stringify({s,packet});
  const a=load(process.argv[2],true)(raw,idx,true),b=load(root,true)(raw,idx,true);
  assert.deepStrictEqual(b,a);
  assert.match(JSON.stringify(b[1]),/last interruption 0 s ago/);
  cuts++;
}
console.log(JSON.stringify({count,held,duplicates,bytes,cuts}));
