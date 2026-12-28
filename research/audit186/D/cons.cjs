'use strict';
// Auditor D: real producer records (sc.json from prod.py), per strike, through the real page module.
const fs=require('node:fs'),path=require('node:path');
const w={};
new Function('window',fs.readFileSync('D:/ApexOptions/apex/static/insight-levels.js','utf8'))(w);
const L=w.ApexLevels;
const SC=JSON.parse(fs.readFileSync(path.join(__dirname,'sc.json'),'utf8'));
const day='2026-12-22',expiry='2026-12-29',start=100000;
const state=(clock,over={})=>({now:day+' '+clock+':05',feed:'LIVE',mode:'live',published_s:start,reconnects:0,w0:expiry,
  blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1,...over});
function packet(name,buy='CE',edit){
  const sc=SC[name],through=sc.through,marks={FUT:[buy==='CE'?25015:24985,start]},options={},rows={},days={};
  for(const key of Object.keys(sc.days)){
    const rr=key.split('|')[1],up=rr===buy;
    marks[key]=[up?105:95,start];options[key]=[100,100,100];rows[key]={minutes:45,pivots:[]};
    days[key]=JSON.parse(JSON.stringify(sc.days[key]));
  }
  const future=buy==='CE'?{today:25010,previous:25000,second:24980,expiry,earlier:[],pivots:[]}:
    {today:24990,previous:25000,second:25020,expiry,earlier:[],pivots:[]};
  const p={day,made:start,stream:'cash',anchors:{day,expiry,generation:0,previous:'2026-12-21',second:'2026-12-18',
    made:start,marks,options,swings:{through,rows,days},future}};
  if(edit)edit(p.anchors);
  return {p,through};
}
function read(name,side='CE',buy='CE',over={},edit){
  L.reset();
  const {p,through}=packet(name,buy,edit);
  w.niftyBreadth=[p];
  return L(state(through,over),side,{}).anchor;
}
const show=(label,r)=>console.log(label.padEnd(34),'conf',String(r.confirmation).padEnd(5),'pending',String(r.pending).padEnd(6),
  'seq',JSON.stringify(r.breakdown?.pairs.map(p=>p.sequence)),'q',r.quality?.toFixed(4),'val',r.value?.toFixed(1),
  '|',r.facts.record.sel_state,'|',(r.reason||'').slice(0,150));
for(const n of Object.keys(SC)) show(n,read(n,'CE',n.startsWith('mirror')?'PE':'CE'));
show('mirror read as PE',read('mirror_1021','PE','PE'));
// minute boundary: the page clock has rolled to 10:22:01, the freshest packet is still through 10:21
show('blink 10:22:01 thru 10:21',read('aligned_1021','CE','CE',{now:day+' 10:22:01'}));
// forged future follow / future bounce / forged looks on REAL records
const all=(a,rr,fn)=>{for(const k of Object.keys(a.swings.days))if(k.endsWith(rr))fn(a.swings.days[k].stages);};
show('forge c5.t=10:25',read('aligned_1021','CE','CE',{},a=>all(a,'CE',s=>s.c5.t='10:25')));
show('forge 1020 follow=true one=60',read('aligned_1021','CE','CE',{now:day+' 10:20:05'},a=>{a.swings.through='10:20';for(const d of Object.values(a.swings.days)){d.stages.at='10:20';d.sig_at='10:20';}}));
show('forge looks 45of60 -> 224',read('aligned_1021','CE','CE',{},a=>all(a,'CE',s=>s.c5.looks=224)));
show('forge c15 future 10:30',read('aligned_1021','CE','CE',{},a=>all(a,'PE',s=>s.c15=[['10:30',900,60]])));
show('forge c15 off grid 10:14',read('aligned_1021','CE','CE',{},a=>all(a,'PE',s=>s.c15=[['10:14',900,60]])));
show('forge since later 10:01',read('aligned_1021','CE','CE',{},a=>all(a,'PE',s=>{s.since='10:01';s.run=20;})));
// ATM shifts 25000 -> 25050 on real per-strike records
const r=read('aligned_1021','CE','CE',{atm:25050});
show('atm 25050',r);console.log('   pairs',r.breakdown.pairs.map(p=>p.label+' '+p.ce+'/'+p.pe+' '+p.sequence).join(' · '));
// stale buy-leg trade print (6 s) on the selected pair
show('buy mark 6s old',read('aligned_1021','CE','CE',{},a=>{a.marks['25000|CE'][1]=start-6;}));
