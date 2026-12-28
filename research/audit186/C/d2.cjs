const {model,strip,OLDAPP}=require('./lib.cjs');
const others=['spot_orb45','apex_edge','noise_brk','spot_pb45'],srcBook='ts_c20_9y',expiry='2026-12-24';
function snapshot(){const key='NIFTY|OPT|'+expiry+'|25000|CE';
  const p={rr:'CE',key,expiry,strike:25000,qty:65,id:4,t_in:101,trigger_t:100.5,src:srcBook,source_instance:srcBook};
  const alignment={...p,expected:[...others],rows:others.map(book=>({book,instance:book,state:'neutral',rr:null,strike:null}))};
  return {pos:p,champion:'conductor',mode:'live',feed:'LIVE',health:{lag_s:0},now:'2026-12-23 10:10:10',atm:25000,w0:expiry,published_s:102,
    conductor:{policy:'summit',members:[srcBook,...others].map(book=>({book})),features:[],alignment,src:srcBook}};}
const s=snapshot();s.conductor.alignment.rows[0].instance='someone_else';
console.log('NEW',strip(model()).show(s).html.match(/Unavailable.*/)[0]);
console.log('OLD',strip({},OLDAPP).show(s).html.match(/Unavailable.*/)[0]);
