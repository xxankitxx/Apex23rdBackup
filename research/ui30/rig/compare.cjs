// How close is the rig to the real session? Recorded observer record of the day against the rig's own, second by second.
//   node compare.cjs [PORT] [DAY]
const fs=require('fs'),rl=require('readline'),path=require('path'),R=path.resolve(__dirname,'../../..');
const port=process.argv[2]||'8801',day=process.argv[3]||'2026-12-24';
async function rd(f){const m=new Map();for await(const l of rl.createInterface({input:fs.createReadStream(f)})){try{const r=JSON.parse(l);if(r.reading&&r.trade)m.set(Math.floor(r.at),r);}catch{}}return m;}
(async()=>{
  const a=await rd(path.join(R,'data/evidence',day+'.jsonl')),b=await rd(path.join(__dirname,'run',port,'evidence',day+'.jsonl'));
  let n=0,both=0,sa=0,sb=0,d=[],c=[],i=0;
  for(const [k,y] of b){const x=a.get(k)||a.get(k-1);if(!x)continue;n++;const p=x.reading,q=y.reading;sa+=p[2]!=null;sb+=q[2]!=null;
    if(p[2]!=null&&q[2]!=null){both++;d.push(Math.abs(p[2]-q[2]));}c.push(Math.abs(p[1]-q[1]));
    if(i++%30===0)console.log(new Date((k+19800)*1000).toISOString().slice(11,19),'recorded',p.slice(0,3).map(v=>v?.toFixed(1)),'rig',q.slice(0,3).map(v=>v?.toFixed(1)));}
  d.sort((x,y)=>x-y);c.sort((x,y)=>x-y);
  console.log({seconds:n,scored_recorded:sa,scored_rig:sb,both,median_total_gap:d[d.length>>1],worst_total_gap:d.at(-1),median_coverage_gap:c[c.length>>1]});
})();
