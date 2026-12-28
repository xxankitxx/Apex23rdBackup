'use strict';
// Verifier's own check of S4: the installed producer's own records through the 26 Dec reader and the installed reader.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const ROOT=path.resolve(__dirname,'..','..','..');
const SC=JSON.parse(fs.readFileSync(path.join(__dirname,'producer_scenarios.json'),'utf8'));
const reader=file=>{const w={};new Function('window',fs.readFileSync(file,'utf8'))(w);return w;};
const model=file=>{const w={};vm.runInContext(fs.readFileSync(file,'utf8'),vm.createContext({window:w,console}));return w.ApexEvidence;};
const day='2026-12-22',expiry='2026-12-29',start=100000;
const sig=()=>[{kind:'high',t:'09:25',known:'09:28',line:103,src:'exchange',rank:6.2},{kind:'low',t:'09:40',known:'09:43',line:97,src:'sampled',rank:4.5}];
const state=clock=>({now:day+' '+clock+':05',feed:'LIVE',mode:'live',published_s:start,reconnects:1,w0:expiry,
  blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1});
function packet(name,edit){
  const sc=SC[name],through=sc['25000|CE'].at,marks={FUT:[25015,start]},options={},rows={},days={};
  for(const k of [24850,24900,24950,25000,25050,25100,25150])for(const rr of ['CE','PE']){
    const key=k+'|'+rr,up=rr==='CE';
    marks[key]=[up?105:95,start];options[key]=up?[101,100,99]:[99,100,101];rows[key]={minutes:45,pivots:[]};
    days[key]={bars:60,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig:sig(),sig_at:through,stages:JSON.parse(JSON.stringify(sc['25000|'+rr]))};
  }
  const p={day,made:start,stream:'cash',anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',made:start,marks,options,
    swings:{through,rows,days},future:{today:25010,previous:25000,second:24980,expiry,earlier:[],pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990,rank:7.5}]}}};
  if(edit)edit(p.anchors);
  return {p,through};
}
const cases=[
  ['1 plain aligned 10:21 packet (control)',null],
  ['2 bounce confirmed on the other line of the same 5m candle (call 103, today 100, prior 104)',a=>{const key='25000|CE',b=a.swings.days[key].stages;
     a.options[key]=[100,104,99];a.marks[key][0]=103;b.c5_alt={...b.c5,ref:'today'};}],
  ['3 put 0.004 under its prior line, shown as a tie (put 100, line 100.004)',a=>{a.marks['25000|PE'][0]=100;a.exactLines={'25000|PE':[99,100.004]};}],
  ['4 put exactly on its line (put 100, line 100)',a=>{a.marks['25000|PE'][0]=100;a.exactLines={'25000|PE':[99,100]};}],
  ['5 a failed rolling bounce, no 5m chart bounce yet',a=>{const st=a.swings.days['25000|CE'].stages;st.bounce.follow=false;st.c5=false;st.miss5=['10:20','never touched','never touched'];}],
];
const other={stocks:{quality:1,value:50},flow:{quality:1,value:40},position:{quality:1,value:100*4/12},structure:{quality:1,value:20},sellers:{quality:1,value:25}};
for(const [tag,lf,mf] of [['26 Dec   ',path.join(__dirname,'base','insight-levels.js'),path.join(__dirname,'base','insight-model.js')],
                          ['installed',path.join(ROOT,'apex','static','insight-levels.js'),path.join(ROOT,'apex','static','insight-model.js')]]){
  const w=reader(lf),L=w.ApexLevels,E=model(mf);
  for(const [name,edit] of cases){
    L.reset();const {p,through}=packet('aligned_1021',edit);w.niftyBreadth=[p];
    const r=L(state(through),'CE',{}).anchor,rec=r.facts?.record||{};
    const a=E.assess({anchor:r,...other},true,r.pending);
    console.log(tag,name,'\n     reading',r.value==null?'none':r.value.toFixed(2),'answered',r.quality,'pending',r.pending,'confirmation',r.confirmation??0,
      'sequence',JSON.stringify((r.breakdown?.pairs||[]).map(x=>x.sequence)),'chart_confirmed',rec.chart_confirmed,'state',rec.sel_state,r.setup?.state||'',
      '| AVWAP points',a.rows[0].points.toFixed(2),'six rows net',a.net.toFixed(2),'grade',a.grade,a.strictGrade?'(strict '+a.strictGrade+')':'',
      '| word',E.setupWord?E.setupWord(a):'-');
  }
}
