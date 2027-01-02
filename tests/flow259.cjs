'use strict';
// Generated 150-option publications only. An optional reference checkout
// compares every returned field and its ordered JSON representation.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
function load(root){
  const w={ApexLevels:{source:()=>({a:w.anchors}),cross:()=>null},wings:0,polls:0};
  for(const name of ['flows','research']){
    const file=path.join(root,'apex/static/insight-'+name+'.js');
    const marker='function drift(old, strike, rr, shift) {';
    // The frozen OI marks have no ATM field. Count their IV work separately.
    const code=fs.readFileSync(file,'utf8').replace(marker,marker+
      'if(old.atm===undefined)window.polls++;else window.wings++;');
    new Function('window',code)(w);
  }
  return w;
}
const current=load(path.resolve(__dirname,'..')),control=process.argv[2]&&load(process.argv[2]);
const hz=2,warm=60*hz,normal=40;
let views=0,oi=0,directional=0,sweeps=0;
function read(w,s,packet,variant){
  w.anchors=packet.anchors;
  w.observerInputs={state:s};
  const evaluate=w.ApexFlows.prepare(s),results=[];
  const take=(r,slim)=>results.push(evaluate(r.rr,{strike:r.strike,qty:975,slim}));
  // Also exercise an upgrade from a compact put view to full seller tables.
  if(variant>=0)take(s.heroes[1],true);
  for(const [i,r] of s.heroes.slice(0,16).entries())take(r,i>=2);
  return results;
}
function change(s,n){
  for(const h of s.heroes){
    const k=(h.strike-s.atm)/50;
    h.iv+=k*(n%2?.75:-.65);
    h.vega+=h.id%3;
    if(n===2&&k===0||n===3&&k>0||n===4&&k===1)h.iv=null;
    if(n===5&&h.rr==='PE')h.age_s=6;
    if(n===6&&k===2)h.vega=0;
  }
  if(n===7)s.greek_age_s=4;
  if(n===8)s.fut_age=4;
  if(n===9){s.fut_bid+=60;s.fut_ask+=60;}
  if(n===10)s.heroes.at(-1).id=s.heroes[0].id;
  if(n===11)s.atm+=50;
  if(n===12)s.reconnects++;
}
let normalCalls;
for(let i=0;i<warm+normal+13;i++){
  const v=i/hz,{s,packet}=input(v,{f:.3*v});
  enrich(s,packet,150,i,hz);
  const variant=i-warm-normal;
  if(variant>=0)change(s,variant);
  const a=read(current,s,packet,variant);
  if(control){
    const b=read(control,s,packet,variant);
    assert.deepStrictEqual(a,b,'publication '+i);
    assert.equal(JSON.stringify(a),JSON.stringify(b),'JSON publication '+i);
  }
  views+=a.length;
  if(a[0].position.facts?.record.oi_strikes===21)oi++;
  sweeps+=a.filter(x=>x.flow.exitVerdict==='sweep').length;
  if(variant<0&&i>=warm){
    assert.equal(a[0].sellers.facts.record.sell_iv_legs,10);
    assert.equal(a[1].sellers.facts.record.sell_templates_marked,12);
  }
  if(variant===-1){
    normalCalls={current:current.wings,control:control?.wings};
    assert.equal(current.wings,normal*10);
  }
  if(variant>=0&&a[1].sellers.value){
    assert.equal(a[1].sellers.value,-a[2].sellers.value);
    directional++;
  }
}
assert.ok(oi&&sweeps&&directional&&current.polls);
if(control)assert.equal(current.polls,control.polls);
console.log({views,oi,sweeps,directional,fullComparison:!!control,normal,normalCalls,
  totalWingCalls:current.wings,priorWingCalls:control?.wings,oiCalls:current.polls});
