'use strict';
// Generated publications. Exercise two independent account suites, including
// accidental reuse of a frame whose nominal clocks and identifiers are unchanged.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input,settings}=require('./premium232.cjs'),{position}=require('./accounts254.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function load(dir){
  const w={evidenceObserver:true};
  for(const name of ['insight-levels','insight-flows','insight-research','accounts254'])
    new Function('window',fs.readFileSync(path.join(name==='accounts254'?dir:reference,'apex/static',name+'.js'),'utf8'))(w);
  return w;
}
const sides=[load(reference),load(root)];
let comparisons=0;
function run(w,when,mutation){
  const labs=[0,1].map(()=>w.ApexAccounts254.create(settings,{}));
  const pos=position(1),log=[];
  for(let i=1;i<=when;i++){
    const {s,packet}=input(-2101+i,{f:0,extra:{champion:'conductor',pos:i<3?pos:{...pos,pending:true}}});
    w.niftyBreadth=[packet];w.observerInputs={state:s};
    const heroes=w.ApexFlows.heroRows(s),side=when===2?'asks':'bids',d=packet.anchors.context.depth['25000|CE'];
    const r=labs[0].step(s,null,{heroes});
    if(i===when){
      assert.equal(r.rows.length,4);
      const fill=r.rows[0];
      assert.equal(fill.kind,when===2?'account_buy':'account_sell');
      switch(mutation){
        case 'price':d[side][0][0]+=2;break;
        case 'size':d[side][0][1]=1;break;
        case 'short':d[side]=[[d[side][0][0],1]];break;
        case 'hole':delete d[side][0];break;
        case 'age':d.stamp-=1;break;
        case 'lot':s.lot_size=25;break;
        case 'slice':s.slice_limit=1000;break;
        case 'receipt':fill.levels[0][0]+=5;assert.notEqual(fill.levels[0][0],d[side][0][0]);break;
      }
    }
    const b=labs[1].step(s,null,{heroes});
    if(i===when){
      const filled=b.rows.filter(v=>v.kind===r.rows[0].kind);
      assert.equal(filled.length,['receipt','intact'].includes(mutation)?4:0,mutation);
      if(filled.length){
        assert.notStrictEqual(filled[0].levels[0],r.rows[0].levels[0]);
        assert.equal(filled[0].levels[0][0],d[side][0][0]);
      }
    }
    log.push(JSON.stringify([r,b]));
  }
  return log;
}
for(const when of [2,4])for(const mutation of ['intact','price','size','short','hole','age','lot','slice','receipt']){
  const [a,b]=sides.map(w=>run(w,when,mutation));
  assert.deepStrictEqual(a,b);comparisons+=a.length;
}
console.log(JSON.stringify({comparisons,scenarios:18}));
