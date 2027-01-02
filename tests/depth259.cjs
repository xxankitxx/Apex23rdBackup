'use strict';
// Generated history samples. Count Map constructions only inside research,
// with the same flow reader and publication data in both versions.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..');
function load(dir){
  const w={evidenceObserver:true,ApexLevels:{cross:()=>null}};
  const read=(dir,name)=>fs.readFileSync(path.join(dir,'apex/static/insight-'+name+'.js'),'utf8');
  new Function('window',read(root,'flows'))(w);
  let maps=0;
  const counted=new Proxy(Map,{construct(target,args){maps++;return new target(...args);}});
  new Function('window','Map',read(dir,'research'))(w,counted);
  const history=w.ApexResearch.create();
  return {count:()=>maps,sample(s,frame,b){
    w.observerInputs={state:s};
    return history.sample(s,frame,b);
  }};
}
const current=load(root),control=process.argv[2]&&load(process.argv[2]);
let pulses=0,unknown=0,signed=0,quiet;
for(let i=0;i<120;i++){
  const {s,packet}=input(i/2);
  // Advance receipt clocks but hold ladders and cumulative volume still.
  enrich(s,packet,150,i<30?0:i,2);
  const frame={current:{side:'CE',strike:s.atm,at:s.published_s,qty:975,coverage:90,score:20,
    net:12,essential:true,rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10}))}};
  if(i>=30){
    for(const d of Object.values(packet.anchors.context.depth)){
      d.bids[0][1]=i%2?3000:150;
      d.volume=10000+3000*i;
    }
    for(const [j,h] of s.heroes.slice(0,10).entries()){
      h.agg_b=[12,0,-1,Infinity,NaN,null,undefined,1,1,5][j];
      h.agg_s=j===7?-1:j===8?1:5;
    }
    if(i%11===0)s.heroes.at(-1).id=s.heroes[0].id;
    if(i%17===0)delete packet.anchors.context.depth['25000|PE'];
    if(i===80)s.health.lag_s=9;
  }
  const out=current.sample(s,frame,packet);
  if(control){
    const ref=control.sample(s,frame,packet);
    assert.deepStrictEqual(out,ref,'sample '+i);
    assert.equal(JSON.stringify(out),JSON.stringify(ref),'ordered sample '+i);
  }
  for(const row of out.books||[])for(const p of row.pulses){
    pulses++;
    if(p.prints===null)unknown++;else signed++;
  }
  if(i===29){
    assert.equal(pulses,0);
    quiet={maps:current.count(),prior:control?.count()};
  }
}
assert.ok(unknown&&signed);
if(control)assert.ok(quiet.prior-quiet.maps>=30*11);
console.log(JSON.stringify({samples:120,width:150,quietSamples:30,quiet,pulses,unknown,signed,
  maps:current.count(),prior:control?.count()}));
