'use strict';
// Verifier's own check of S3 case B: the change at insight-levels.js 1443, with the switch OFF in both files.
const fs=require('node:fs'),path=require('node:path');
const ROOT=path.resolve(__dirname,'..','..','..');
const levels=(file,on)=>{const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:on},niftyBreadth:[]};
  new Function('window',fs.readFileSync(file,'utf8'))(w);return w;};
const day='2026-12-22',expiry='2026-12-29',start=Date.parse(day+'T11:20:00+05:30')/1000,atm=24900;
const pub=(sec)=>({mode:'live',feed:'LIVE',health:{lag_s:0},blackout:{on:false,gaps_today:0},reconnects:0,
  w0:expiry,atm,published_s:start+sec,fut_ltp:null,fut_age:.1,fut_trade_stamp_s:start+sec,fut_trade_age_s:0,
  now:new Date((start+sec+19800)*1000).toISOString().slice(0,19).replace('T',' ')});
for(const series of [[101.8,101.8,100.2,101.4],[151.9,151.9,150.2,151.5]]){
  console.log('No futures price; eight option prices fresh; no earlier AVWAP sessions; the calls go',series.join(', '));
  for(const [tag,file,on] of [['26 Dec file, switch OFF  ',path.join(__dirname,'base','insight-levels.js'),false],
                              ['copy, 1443 taken back, OFF',path.join(__dirname,'tree2','apex','static','insight-levels.js'),false],
                              ['installed file, switch ON ',path.join(ROOT,'apex','static','insight-levels.js'),true]]){
    const w=levels(file,on),L=w.ApexLevels;L.reset();let r;
    series.forEach((px,i)=>{const marks={};
      for(const rr of ['CE','PE'])for(const d of [0,1,2,-1]){const k=atm+(rr==='CE'?-50:50)*d;marks[k+'|'+rr]=[rr==='CE'?px:series[0],start+i];}
      w.niftyBreadth=[{day,made:start+i,anchors:{day,made:start+i,generation:0,expiry,marks}}];
      r=L(pub(i),'CE',{}).structure;});
    console.log('  ',tag,'| S/R',r.value==null?'none':r.value.toFixed(2),'answered',(r.quality||0).toFixed(3),'|',String(r.reason||r.detail||'').slice(0,90));
  }
}
