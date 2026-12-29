'use strict';
// The research panels (Queue, Risk, Room) drawn from a real research sample:
// the new idea 3, 4 and 6 fields must render, stay escaped and never throw,
// and an older snapshot without those fields must still draw.
// Constructed publications only. No account, recording, service or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const queue=fs.readFileSync(path.join(__dirname,'ideas182_queue.cjs'),'utf8');
const stop=queue.indexOf('let cases=0;');
assert.ok(stop>0);
const h=new Function('require','__dirname',queue.slice(0,stop)+
  ';return {make,hold,carry,view,deep,warm,flow,R,T,K,day,window,plain};')(require,__dirname);
function panels(){
  const nodes=new Map();
  const get=id=>{if(!nodes.has(id))nodes.set(id,{hidden:false,open:false,innerHTML:'',lastElementChild:{},parentElement:{open:false,addEventListener(){}},addEventListener(){}});return nodes.get(id);};
  const w={ApexEvidence:h.window.ApexEvidence},document={getElementById:get,hidden:false,addEventListener(){}};
  const js=fs.readFileSync(path.join(__dirname,'..','apex','static','session-panel.js'),'utf8')
    .replace('window.SessionPanel={','window.__panels=panels;window.SessionPanel={');
  new Function('window','document',js)(w,document);
  assert.ok(w.__panels);
  return w.__panels;
}
let cases=0;
const test=(name,fn)=>{try{fn();cases++;}catch(e){console.error('FAIL',name);throw e;}};
function sample(rr='CE'){
  h.warm(12);
  const s=h.hold(h.make(12),rr);
  h.carry(s,h.deep(s.published_s-.1));
  return [s,h.plain(h.view(s))];
}
const P=panels();
for(const rr of ['CE','PE'])test(rr+' queue panel shows the full-quantity exit, the size-test rule and the six models',()=>{
  const [,d]=sample(rr);
  assert.ok(d.queue&&d.queue.exit,'research sample carries the queue object');
  const html=P.Queue(d);
  assert.match(html,/Full-quantity exit · 25000 (CALL|PUT) · 1040 units held/);
  assert.match(html,/the grade’s size test stays top bid only/);
  assert.match(P.Queue({...d,queue:{...d.queue,gate:'Full visible quantity'}}),/short or unknown exit fails/);
  assert.match(html,/Selling the full quantity now/);
  assert.match(html,/Sweep of visible bids/);
  assert.match(html,/Six execution models · status and evidence · no score credit/);
  for(const name of d.queue.models.map(m=>m.name))assert.ok(html.includes(name.replace(/&/g,'&amp;')),name);
  assert.match(html,/Square-root impact · a what-if, coefficient assumed/);
  assert.doesNotMatch(html,/undefined|NaN|\[object/);
});
test('risk and room panels draw the open-interest reading and the cost to a target',()=>{
  const [s,d]=sample();
  d.writers=[{k:'25000|CE',oi:-1200,pct:-1.5,mid:2.4,through:'ask',cls:'OI down · premium up <b>',checks:3,of:4,cover:'plausible',volume:900,move:7,scored:false}];
  d.writersSeen=1;d.oiBasis='Display only <i>';
  d.stress={...d.stress,moved:7,column:50,exposed:['Short call'],basis:'Hypothetical templates'};
  if(d.stress.result){
    const risk=P.Risk(d);
    assert.match(risk,/Open interest with its own premium · last minute · 1 of 1 changes/);
    assert.ok(risk.includes('OI down · premium up &lt;b&gt;')&&!risk.includes('<b>'),'values are escaped');
    assert.ok(risk.includes('Display only &lt;i&gt;'));
    assert.match(risk,/Futures moved \+7 pts in the last minute\. If that extends to \+50 pts these templates lose · Short call\./);
    assert.doesNotMatch(risk,/undefined|NaN|\[object/);
  }
  d.rank={reason:'A position is held',why:[['No full top bid',2]]};
  d.cost=[{k:'25000|CE',qty:1040,buy:90,bid:100,held:true,nowPct:10.4,needs:[[10,1.2,2.4],[20,22.1,24],[30,41,null]],why:null}];
  d.costBasis='Held fill and quantity against the displayed bid';
  const room=P.Room(d,{sessionStamp:s.published_s,pack:{at:s.published_s},reviews:[],current:{strike:25000,side:'CE',rows:[15,20,30,12,15,8].map(budget=>({budget,label:'x',value:null,quality:0,points:0}))}});
  assert.match(room,/No ranking · A position is held · No full top bid ×2/);
  assert.match(room,/Cost to a target without a grade · Held fill and quantity against the displayed bid/);
  assert.match(room,/25000 CALL · held/);
  assert.doesNotMatch(room,/undefined|NaN|\[object/);
});
test('an older snapshot without the new fields still draws',()=>{
  const [s,d]=sample();
  for(const k of ['queue','writers','writersSeen','oiBasis','rank','cost','costBasis','oiFacts','sellerFacts'])delete d[k];
  for(const k of ['midPairs','lambdaMid','lambdaR2','lambdaMidR2','rollWhy','lambdaWhy','lambdaMidWhy'])delete d.micro[k];
  const html=P.Queue(d);
  assert.doesNotMatch(html,/Full-quantity exit|undefined|NaN/);
  assert.match(html,/Displayed queues/);
  assert.ok(P.Room(d,{sessionStamp:s.published_s,pack:{at:s.published_s},reviews:[],current:{strike:25000,side:'CE',rows:[15,20,30,12,15,8].map(budget=>({budget,label:'x',value:null,quality:0,points:0}))}}).length>0);
});
console.log('PASS '+cases+' research panel cases: queue exit and models, open interest, cost to target, older snapshot');
