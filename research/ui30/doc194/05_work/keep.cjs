// how often the CALL itself was kept (flat and held), and with the price of a later second beside it
const {series,E}=require('./sim.cjs');
for(const v of series){let k=null,last=null,na=0,ag=0,ch=0,gone=0;for(const p of v.pts){if(!p.c){k=null;continue;}const s=E.steady(k,p.key,p.t,p.c.bucket!=='none'?p.c:null);k=s.keep;
 if(s.held){s.age<=2?na++:ag++;if(s.value.bucket==='cheaper')ch++;}else if(s.value==null)gone++;}console.log(v.name,'kept without age',na,'with age',ag,'of these TAKE CHEAPER (bid of the new second beside it)',ch,'no call',gone);}
