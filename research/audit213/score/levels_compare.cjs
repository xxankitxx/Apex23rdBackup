'use strict';
// Audit 213 (score): the same generated publications through the S/R reader of 26 Dec (switch OFF, as installed then)
// and the installed one (switch ON, as installed now). Constructed prices only.
const fs=require('node:fs'),path=require('node:path');
const make=(file,on)=>{const w={ApexSwitches:{LEVEL_HISTORY_REPAIR:on},niftyBreadth:[]};
  new Function('window',fs.readFileSync(file,'utf8'))(w);return w;};
const day='2026-12-24',expiry='2026-12-29',start=Date.parse(day+'T10:00:00+05:30')/1000;
const base=(sec,px,over={})=>({mode:'live',feed:'LIVE',health:{lag_s:0},blackout:{on:false,gaps_today:0},reconnects:0,
  w0:expiry,atm:25000,published_s:start+sec,fut_ltp:px,fut_age:.1,fut_trade_stamp_s:start+sec,fut_trade_age_s:0,
  now:new Date((start+sec+19800)*1000).toISOString().slice(0,19).replace('T',' '),...over});
const M={};
for(const [name,file,on] of [['26 Dec ',path.join(__dirname,'base','insight-levels.js'),false],['installed','D:/ApexOptions/apex/static/insight-levels.js',true]]){
  const w=make(file,on);
  global.window={};delete require.cache[require.resolve(name==='installed'?'D:/ApexOptions/apex/static/insight-model.js':path.join(__dirname,'base','insight-model.js'))];
  require(name==='installed'?'D:/ApexOptions/apex/static/insight-model.js':path.join(__dirname,'base','insight-model.js'));
  M[name]={w,L:w.ApexLevels,E:global.window.ApexEvidence};
}
const other={anchor:{quality:1,value:0},stocks:{quality:1,value:50},flow:{quality:1,value:40},position:{quality:1,value:100*4/12},sellers:{quality:1,value:25}};
function six(E,structure){const a=E.assess({...other,structure},true,true);return a;}
function line(name,label,r,E){
  const a=six(E,r), c=E.callTotal({mode:'live',published_s:1,now:'x',pos:null},{...a,side:'CE',strike:25000},{});
  console.log(' ',name,label,'S/R reading',r.value==null?'none':r.value.toFixed(2),'share answered',(r.quality||0).toFixed(3),
    '| six rows net',a.net.toFixed(2),'covered',a.coverage.toFixed(2),'grade',a.grade,'| Market evidence reading',c.rows[0].x==null?null:c.rows[0].x.toFixed(4));
}
console.log('A. Futures hold a support (25010, 25010, 25002, 25008), then one print stamped 2 s older arrives');
for(const name in M){const {L,E}=M[name];L.reset();
  let r;[25010,25010,25002,25008].forEach((px,i)=>{r=L(base(i,px),'CE',{}).structure;});
  line(name,'after the hold    ',r,E);
  r=L(base(4,24970,{fut_trade_stamp_s:start+2,fut_trade_age_s:2}),'CE',{}).structure;
  line(name,'after the late print',r,E);
  r=L(base(5,25009),'CE',{}).structure;
  line(name,'one second later   ',r,E);
}
console.log('B. No futures price, eight option prices fresh, the two earlier sessions of AVWAP missing; the calls dip and recover');
for(const name in M){const {L,E,w}=M[name];L.reset();
  let r;[102,102,100.3,101.5].forEach((px,i)=>{const marks={};
    for(const rr of ['CE','PE'])for(const d of [0,1,2,-1]){const k=25000+(rr==='CE'?-50:50)*d;marks[k+'|'+rr]=[rr==='CE'?px:102,start+i];}
    w.niftyBreadth=[{day,made:start+i,anchors:{day,made:start+i,generation:0,expiry,marks}}];
    r=L(base(i,null),'CE',{}).structure;});
  line(name,'after the fourth price',r,E);
}
