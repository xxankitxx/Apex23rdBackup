// Verifier page_v, P1. (1) What does the installed page set the switch to?  (2) Does that change the row "Support & resistance"?
const fs=require('node:fs'),path=require('node:path');
const NOW='D:/ApexOptions/apex/static', OLD='D:/ApexOptions/research/ui30/doc194/07_work/copy/apex/static';
const sw=dir=>{const w={};try{new Function('window','document',fs.readFileSync(path.join(dir,'insight-model.js'),'utf8'))(w,undefined);}catch(e){w.err=e.message.split('\n')[0];}
  return {switches:w.ApexSwitches,turned:w.ApexEvidence?.turned?.(),version:w.ApexEvidence?.CALL?.version,err:w.err};};
const a=sw(NOW),b=sw(OLD);
console.log('installed  :',JSON.stringify(a));
console.log('26 Dec copy:',JSON.stringify(b));
// (2) the installed insight-levels.js, fed the same publications, once with the installed switches and once with the 26 Dec ones
const day='2026-12-24',expiry='2026-12-29',T=Date.parse(day+'T10:00:00+05:30')/1000;
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
const base=t=>({now:ist(t),published_s:t,mode:'live',feed:'LIVE',w0:expiry,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[]});
const PATH=[25030,25030,25012,25001,25000,25001,25012,25020];   // futures come to 25000, hold, leave
function run(switches){
  const w={niftyBreadth:[],ApexSwitches:switches};
  new Function('window',fs.readFileSync(path.join(NOW,'insight-levels.js'),'utf8'))(w);
  const L=w.ApexLevels, fut=(t,px,stamp=t)=>L({...base(t),fut_ltp:px,fut_age:.1,fut_trade_stamp_s:stamp,fut_trade_age_s:stamp>t?null:t-stamp,atm:25000},'CE',{}).structure;
  L.reset();PATH.forEach((p,i)=>fut(T+i,p));
  const before=fut(T+8,25020), after=fut(T+9,25020,T+7);        // the last print is stamped two seconds late
  const pick=r=>({support:r.reactions?.FUT?.support?{level:r.reactions.FUT.support.level,count:r.reactions.FUT.support.count}:null,value:r.value,quality:r.quality,state:r.state});
  return {before:pick(before),after_late_print:pick(after)};
}
console.log('switches as installed  ->',JSON.stringify(run(a.switches||{LEVEL_HISTORY_REPAIR:true})));
console.log('switches as on 26 Dec  ->',JSON.stringify(run(b.switches||{LEVEL_HISTORY_REPAIR:false})));
