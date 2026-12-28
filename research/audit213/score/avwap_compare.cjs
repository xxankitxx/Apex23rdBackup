'use strict';
// docs 183 findings C-04, H-07 (support and resistance half) and C-01 (levels part), answered in docs 184.
// Constructed publications only. The AVWAP cases feed the page module the producer's OWN records
// (apex/option_swings.py run on generated prices by tests/test_ideas184_avwap_producer.py), so the
// producer and the page are checked together, not each against a hand-written copy of the other.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {execFileSync}=require('node:child_process');
const root='D:/ApexOptions';
const w={};
new Function('window',fs.readFileSync(process.env.LEVELS,'utf8'))(w);
const L=w.ApexLevels;
let SC;
try{
  SC=JSON.parse(execFileSync('py',['-3.13','D:/ApexOptions/tests/test_ideas184_avwap_producer.py'],
    {cwd:root,encoding:'utf8',env:{...process.env,APEX_PORT:process.env.APEX_PORT||'8942'}}));
}catch(e){
  console.error('FAIL ideas184_levels · the producer scenarios could not be generated with py -3.13 ·',e.message);
  process.exit(1);
}
const day='2026-12-22',expiry='2026-12-29',start=100000;
const CALLS=[25000,24950,24900,25050],PUTS=[25000,25050,25100,24950];
const near=(a,b,eps=1e-9)=>assert.ok(Math.abs(a-b)<eps,a+' differs from '+b);
const badges=r=>r.facts.badges.map(b=>b.text).join(' | ');
const tone=(r,re)=>r.facts.badges.find(b=>re.test(b.text))?.tone;
let passed=0,failed=0;
function check(name,fn){
  L.reset();w.niftyBreadth=[];
  try{fn();passed++;console.log('ok',name);}
  catch(e){failed++;console.error('FAIL',name,'·',e.message);}
}

// ---------------------------------------------------------------- C-04 · AVWAP
const sig=()=>[{kind:'high',t:'09:25',known:'09:28',line:103,src:'exchange',rank:6.2},
  {kind:'low',t:'09:40',known:'09:43',line:97,src:'sampled',rank:4.5}];
const state=(clock,over={})=>({now:day+' '+clock+':05',feed:'LIVE',mode:'live',published_s:start,reconnects:1,w0:expiry,
  blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1,...over});
// Every call strike carries the scenario's 25000 CE record and every put strike its 25000 PE record.
// `buy` is the side whose premium is above its lines (105) while the other sits under them (95).
function packet(name,buy='CE',edit){
  const sc=SC[name],through=sc['25000|CE'].at,marks={FUT:[buy==='CE'?25015:24985,start]},options={},rows={},days={};
  const put=(k,rr)=>{
    const key=k+'|'+rr,up=rr===buy;
    marks[key]=[up?105:95,start];options[key]=up?[101,100,99]:[99,100,101];
    rows[key]={minutes:45,pivots:[]};
    days[key]={bars:60,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig:sig(),sig_at:through,
      stages:JSON.parse(JSON.stringify(sc['25000|'+rr]))};
  };
  for(const k of [24850,24900,24950,25000,25050,25100,25150])for(const rr of ['CE','PE'])put(k,rr);
  const future=buy==='CE'?{today:25010,previous:25000,second:24980,expiry,earlier:[],
      pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990,rank:7.5}]}:
    {today:24990,previous:25000,second:25020,expiry,earlier:[],
      pivots:[{kind:'high',start:'09:46',known:'09:49',line:25010,rank:7.5}]};
  const p={day,made:start,stream:'cash',anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',
    made:start,marks,options,swings:{through,rows,days},future}};
  if(edit)edit(p.anchors);
  return {p,through};
}
function read(name,side='CE',buy='CE',over={},edit){
  const {p,through}=packet(name,buy,edit);
  w.niftyBreadth=[p];
  return L(state(through,over),side,{}).anchor;
}
const rec=r=>r.facts.record;
// Audit 213 (score): the AVWAP row of the same scenarios through the reader named in LEVELS.
const show=(label,r)=>console.log(process.env.NAME,label.padEnd(34),'reading',r.value,'answered',r.quality,'pending',r.pending,'sequence',r.confirmation,'|',String(r.reason).slice(0,120));
L.reset();show('1 chart setup complete',read('aligned_1021'));
L.reset();show('2 bounce on the other line',read('aligned_1021','CE','CE',{},a=>{const key='25000|CE',b=a.swings.days[key].stages;a.options[key]=[100,104,99];a.marks[key][0]=103;b.c5_alt={...b.c5,ref:'today'};}));
L.reset();show('3 put 0.004 under its line',read('aligned_1021','CE','CE',{},a=>{a.marks['25000|PE'][0]=100;a.exactLines={'25000|PE':[99,100.004]};}));
L.reset();show('4 rolling bounce failed',read('aligned_1021','CE','CE',{},a=>{const st=a.swings.days['25000|CE'].stages;st.bounce.follow=false;st.c5=false;st.miss5=['10:20','never touched','never touched'];}));
L.reset();show('5 same, seen from the put',read('aligned_1021','PE','CE'));
