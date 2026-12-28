'use strict';
// Audit 213 (score): the day's highest and lowest S/R reading, worked by hand.
global.window={};require('D:/ApexOptions/apex/static/insight-extremes.js');
const X=window.ApexExtremes, day='2026-12-28', exp='2026-12-29';
const at=hms=>Date.parse(day+'T'+hms+'+05:30')/1000;
const pub=(hms,over={})=>{const t=at(hms);return {mode:'live',feed:'LIVE',now:day+' '+hms.slice(0,8),published_s:t,w0:exp,health:{lag_s:.2},blackout:{on:false},
  spot:25000,spot_range:{age:.2},fut_ltp:25040,fut_age:.2,fut_trade_age_s:.3,fut_trade_stamp_s:t-.3,...over};};
const reading=(s,side,value,q=.4)=>({at:s.published_s,side,rows:[0,0,0,0,{id:'structure',budget:15,value,quality:q,points:15*q*value/100}]});
const T=X.create(); let s;
const step=(hms,side,value,over)=>{s=pub(hms,over);const r=T.observe(s,reading(s,side,value));
  console.log(hms,side,String(value).padStart(4),'->',r?`n ${r.n} high ${r.high.value} at ${r.high.clock} (spot ${r.high.spot}, fut ${r.high.fut}) low ${r.low.value} at ${r.low.clock}`:'nothing kept');return r;};
step('09:14:59.900','CE',80);                       // before the open
step('09:15:00.000','CE',70);                       // the open itself: not counted (strictly after)
step('09:15:00.400','CE',40);                       // first counted
step('09:15:01.400','PE',60);                       // a put reading +60 is -60 for the Nifty
step('09:15:02.400','CE',40);                       // a tie keeps the first time
step('09:15:03.400','CE',90,{blackout:{on:true}});  // data pause: not counted
step('09:15:04.400','CE',95,{health:{lag_s:6}});    // delay over 5 s: not counted
step('09:15:05.400','CE',55,{fut_age:9});           // counted, futures price too old: kept without a price
const snap=T.snapshot();
// What comes back over a reload or a restart of the observer
const again=(label,x,s2)=>{const N=X.create();console.log('restore',label,'->',N.restore(x,s2));};
again('same day, later publication',snap,pub('09:20:00.000'));
again("yesterday's record on today's first publication",{...snap,day:'2026-12-24'},pub('09:20:00.000'));
again('the record of another expiry',snap,pub('09:20:00.000',{w0:'2027-01-05'}));
again('a record that ends after this publication',snap,pub('09:15:03.000'));
again('a record with a changed price',{...snap,high:{...snap.high,spot:25100}},pub('09:20:00.000'));
console.log('put view',JSON.stringify(X.view(snap,'PE').high),JSON.stringify(X.view(snap,'PE').low));
step('15:00:00.000','CE',99);                       // 15:00 itself: frozen
