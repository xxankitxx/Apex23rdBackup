'use strict';
// Verifier's own check of S3. Generated prices only. Each S/R reader gets its own window object.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const ROOT=path.resolve(__dirname,'..','..','..');
const INST=path.join(ROOT,'apex','static'),BASE=path.join(__dirname,'base');
const levels=(dir,on)=>{const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:on},niftyBreadth:[]};
  new Function('window',fs.readFileSync(path.join(dir,'insight-levels.js'),'utf8'))(w);return w;};
const model=dir=>{const w={};vm.runInContext(fs.readFileSync(path.join(dir,'insight-model.js'),'utf8'),vm.createContext({window:w,console}));return w.ApexEvidence;};
const day='2026-12-22',expiry='2026-12-29',start=Date.parse(day+'T11:20:00+05:30')/1000;
const pub=(sec,px,over={})=>({mode:'live',feed:'LIVE',health:{lag_s:0},blackout:{on:false,gaps_today:0},reconnects:0,
  w0:expiry,atm:24900,published_s:start+sec,fut_ltp:px,fut_age:.1,fut_trade_stamp_s:start+sec,fut_trade_age_s:0,
  now:new Date((start+sec+19800)*1000).toISOString().slice(0,19).replace('T',' '),...over});
const rest={anchor:{quality:1,value:0},stocks:{quality:1,value:50},flow:{quality:1,value:40},position:{quality:1,value:100*4/12},sellers:{quality:1,value:25}};
const say=(tag,when,r,E)=>{
  const a=E.assess({...rest,structure:r},true,true);
  let x=null;try{x=E.callTotal({mode:'live',published_s:1,now:'x',pos:null},{...a,side:'CE',strike:24900},{}).rows[0].x;}catch(e){x='err '+e.message;}
  console.log(' ',tag,when,'| S/R',r.value==null?'none':r.value.toFixed(2),'answered',(r.quality||0).toFixed(3),
    '| six rows net',a.net.toFixed(2),'on',a.coverage.toFixed(2),'| Market evidence reading',typeof x==='number'?x.toFixed(4):x);
};
const EI=model(INST),EB=model(BASE);
console.log('switch as installed:',EI.SWITCH.LEVEL_HISTORY_REPAIR,'| stands in the file\'s own table: false | turned():',JSON.stringify(EI.turned()),
  '| 26 Dec:',EB.SWITCH.LEVEL_HISTORY_REPAIR,JSON.stringify(EB.turned()));
const runs=[['26 Dec file, switch OFF (as it was)   ',BASE,false,EB],['installed file, switch ON (as it is)  ',INST,true,EI],
            ['installed file, switch OFF (the fix)  ',INST,false,EI],['26 Dec file, switch ON               ',BASE,true,EB]];
for(const late of [1,2,3]){
  console.log('Futures hold a support (24910, 24910, 24902, 24908), then one print stamped '+late+' s older than the last:');
  for(const [tag,dir,on,E] of runs){
    const w=levels(dir,on),L=w.ApexLevels;L.reset();let r;
    [24910,24910,24902,24908].forEach((px,i)=>{r=L(pub(i,px),'CE',{}).structure;});
    say(tag,'after the hold      ',r,E);
    r=L(pub(4,24870,{fut_trade_stamp_s:start+3-late,fut_trade_age_s:1+late}),'CE',{}).structure;
    say(tag,'after the late print',r,E);
    r=L(pub(5,24909),'CE',{}).structure;
    say(tag,'one second later    ',r,E);
  }
}
