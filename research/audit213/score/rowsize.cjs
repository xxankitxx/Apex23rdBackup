'use strict';
// Audit 213 (score): how many bytes one journal row of the observer takes, before (26 Dec 00:34 copy) and now.
// Generated publications only, memory file system (the rig of tests/observer187.cjs). Writes nothing outside this folder.
const fs=require('node:fs'),path=require('node:path');
const home='D:/ApexOptions/tests', prior=path.join(__dirname,'base');
const src=fs.readFileSync(path.join(home,'observer187.cjs'),'utf8');
const helper=src.slice(0,src.indexOf('let passed=0'));
function run(old,n){
  const req=id=>{
    const b=path.basename(id);
    if(old && /^insight-.*\.js$/.test(b) && fs.existsSync(path.join(prior,b))){
      id=path.join(prior,b); delete require.cache[require.resolve(id)];
    }
    return require(id);
  };
  req.resolve=require.resolve;req.cache=require.cache;
  const {rig,base}=new Function('require','__dirname',helper+';return {rig,base}')(req,home);
  const r=rig(old?{script:path.join(prior,'session_evidence.cjs')}:{});
  const fixture={spot:24998,spot_range:{age:.1},fut_age:.1,fut_trade_age_s:0,book:{capital:120000},lot_size:65,
    heroes:['CE','PE'].flatMap(rr=>[24900,24950,25000,25050,25100].map((strike,k)=>({rr,strike,bid:125,ask:126,id:k+(rr==='CE'?1:6),depth_age_s:0,age_s:0,depth_bqty:975,depth_bid:125,bqty:975,aqty:975,ttq:10400})))};
  try{
    for(let i=0;i<n;i++){
      const t=i/2;fixture.fut_ltp=[25010,25010,25002,25008,25010,25012][Math.floor(t)%6];
      fixture.fut_trade_stamp_s=base+t;
      r.send(2*(i+1),t,fixture);
    }
    const rows=r.rows(), bytes=Buffer.byteLength(r.logs), last=rows.at(-1);
    const size=k=>last[k]===undefined?0:Buffer.byteLength(JSON.stringify(k)+':'+JSON.stringify(last[k]))+1;
    return {rows:rows.length,bytes,perRow:Math.round(bytes/rows.length),
      proof:size('proof'),otherProof:size('otherProof'),quoteClock:size('quoteClock'),gradeVersion:size('gradeVersion'),
      capped:r.read().health.capped,last};
  }finally{r.stop();}
}
const before=run(true,1200), now=run(false,1200);
const show=x=>({rows:x.rows,bytes:x.bytes,perRow:x.perRow,proof:x.proof,otherProof:x.otherProof,quoteClock:x.quoteClock,gradeVersion:x.gradeVersion,capped:x.capped});
console.log('before',JSON.stringify(show(before)));
console.log('now   ',JSON.stringify(show(now)));
console.log('added per row',now.perRow-before.perRow);
console.log('proof.avwap of the last row',JSON.stringify(now.last.proof?.avwap));
fs.writeFileSync(path.join(__dirname,'rowsize_lastrow_now.json'),JSON.stringify(now.last,null,1));
// A setup object as insight-levels.js setupProof() writes it in a live session (every key it has, plausible values).
const setup={v:1,state:'need_5',qualified:false,ce:25350,pe:25400,through:'10:14',seq:0,fut:-0.333,basket:-0.125,under:23,
  closed15:'10:00',prior15:'10:00',bounce:'10:10',ref:'prior',follow:null,held:true,reverse15:null,reverse5:null,reverse1:null,
  early:false,miss5:['10:10','below','above'],miss1:null,next5:'10:15',wait:'a 5m chart candle bounce after the 10:00 close',looks:[840,280,56]};
console.log('a live setup object, bytes',Buffer.byteLength(JSON.stringify(setup)));
// The day files on this laptop and the observer's limit of 128 MiB a day.
const budget=128*1024*1024;
for(const [day,bytes,rows] of [['2026-12-23',88853781,23462],['2026-12-24',69842759,22457]]){
  const room=(budget-bytes)/rows;
  console.log(day,'bytes a row then',Math.round(bytes/rows),'· room to the limit, bytes a row',Math.round(room));
}
