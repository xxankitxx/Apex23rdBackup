'use strict';
// Generated publications only. Optional argument is a frozen repository root.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..');
function load(dir){
  const w={},work={lead:0,order:0};
  let src=fs.readFileSync(path.join(dir,'apex/static/insight-stocks.js'),'utf8');
  for(const [name,key] of [['leadership','lead'],['order','order']])
    src=src.replace(new RegExp('function '+name+'[(][^)]*[)] [{]'),'$&work.'+key+'++;');
  new Function('window','work',src)(w,work);
  function next(raw,i){
    const {s,packet}=JSON.parse(raw),batch={brief:i%9===7};
    w.niftyBreadth=[packet];w.observerInputs={state:s};
    return (i%2?['PE','CE']:['CE','PE']).map(side=>{
      const out=w.ApexStocks(s,side,batch);
      return [out,out.facts?.tradeVotes];
    });
  }
  return {next,work};
}
const a=load(process.argv[2]||root),b=load(root);
let held=0,long=0;
for(let i=0;i<240;i++){
  const {s,packet}=input(-2120+10*i,{price:100,f:0,extra:{champion:'conductor',trades:[]}});
  enrich(s,packet,8,i,1);
  s.pos=i%3===1?{side:'CE'}:null;
  for(const [j,row] of packet.stocks.entries())if(j%4)row[4]+=(i%13)*(j%3-1);
  if(i%5===3)packet.stocks.reverse();
  if(i%6===2)packet.stocks[i%50][4]=null;
  const raw=JSON.stringify({s,packet}),x=a.next(raw,i),y=b.next(raw,i);
  assert.deepStrictEqual(y,x,'publication '+i);
  assert.equal(JSON.stringify(y),JSON.stringify(x),'order '+i);
  if(y[0][1]?.length)held++;
  if(y[0][0].facts?.record.full_15m)long++;
}
assert.ok(held&&long&&b.work.lead&&b.work.order);
assert.ok(b.work.lead<=a.work.lead&&b.work.order<=a.work.order);
console.log(JSON.stringify({exact:240,held,long,calls:[a.work,b.work]}));
