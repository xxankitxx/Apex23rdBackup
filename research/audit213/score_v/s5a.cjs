'use strict';
// Sizes of the parts the observer now writes on every row: the AVWAP setup object and the S/R gaps and continuity facts.
const fs=require('node:fs'),path=require('node:path');
const ROOT=path.resolve(__dirname,'..','..','..');
const SC=JSON.parse(fs.readFileSync(path.join(__dirname,'producer_scenarios.json'),'utf8'));
const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};new Function('window',fs.readFileSync(path.join(ROOT,'apex','static','insight-levels.js'),'utf8'))(w);
const L=w.ApexLevels,day='2026-12-22',expiry='2026-12-29',start=100000;
const sig=()=>[{kind:'high',t:'09:25',known:'09:28',line:103,src:'exchange',rank:6.2},{kind:'low',t:'09:40',known:'09:43',line:97,src:'sampled',rank:4.5}];
const state=clock=>({now:day+' '+clock+':05',feed:'LIVE',mode:'live',published_s:start,reconnects:1,w0:expiry,blackout:{on:false,gaps_today:0},eq:[],atm:25000,fut_age:.1,fut_trade_age_s:.1});
function packet(name,edit){
  const sc=SC[name],through=sc['25000|CE'].at,marks={FUT:[25015.35,start]},options={},rows={},days={};
  for(const k of [24850,24900,24950,25000,25050,25100,25150])for(const rr of ['CE','PE']){
    const key=k+'|'+rr,up=rr==='CE';marks[key]=[up?105.35:95.15,start];options[key]=up?[101.2375,100.4125,99.1]:[99.3625,100.2875,101.1];rows[key]={minutes:45,pivots:[]};
    days[key]={bars:60,holes:0,seen:60,breaks:0,wicks:0,first:'09:15',sig:sig(),sig_at:through,stages:JSON.parse(JSON.stringify(sc['25000|'+rr]))};}
  const p={day,made:start,stream:'cash',anchors:{day,expiry,generation:1,previous:'2026-12-21',second:'2026-12-18',made:start,marks,options,
    swings:{through,rows,days},future:{today:25010,previous:25000,second:24980,expiry,earlier:[],pivots:[{kind:'low',start:'09:46',known:'09:49',line:24990,rank:7.5}]}}};
  if(edit)edit(p.anchors);return {p,through};
}
const sizes=[];
for(const name of Object.keys(SC)){
  for(const side of ['CE','PE']){
    L.reset();const {p,through}=packet(name);w.niftyBreadth=[p];
    let r;try{r=L(state(through),side,{});}catch(e){console.log(name,side,'error',e.message);continue;}
    const s=r.anchor.setup,f=r.structure.facts;
    const n=s?Buffer.byteLength(JSON.stringify(s)):null;
    if(n)sizes.push(n);
    console.log(name.padEnd(22),side,'setup',s?.state,'bytes',n,'| S/R facts gaps',f?.gaps===undefined?'-':Buffer.byteLength(JSON.stringify(f.gaps)),'continuity',f?.continuity===undefined?'-':Buffer.byteLength(JSON.stringify(f.continuity)));
  }
}
sizes.sort((a,b)=>a-b);
console.log('setup objects',sizes.length,'smallest',sizes[0],'median',sizes[sizes.length>>1],'largest',sizes.at(-1),'| the stand-in when there is none: about 127 bytes');
L.reset();const {p,through}=packet('aligned_1021');w.niftyBreadth=[p];
console.log('example',JSON.stringify(L(state(through),'CE',{}).anchor.setup));
