// K3: "If sold now" against "PROFIT NOW" and against the calculator; ages; how often the sale is shown higher than the profit
import {load,hh,n,rsn} from './q.mjs';
const med=a=>{a=a.slice().sort((x,y)=>x-y);return a.length?a[a.length>>1]:NaN;},pc=(a,p)=>{a=a.slice().sort((x,y)=>x-y);return a[Math.min(a.length-1,Math.floor(a.length*p))];};
for(const f of process.argv.slice(2)){const {Q}=load(f);let held=0,wait=0,over=0,plusMinus=0;const ov=[],ages=[],err=[],shownAge=[],hidden=[];let firstT=null;const genuine={n:0,over:0,by:[]};const seen=new Set();
  for(const q of Q){if(q.x.t?.status!=='held'||!q.near.length||q.near.some(h=>h.status!=='held'))continue;held++;const h=q.near.at(-1),net=rsn(q.p['c.rs']),t=q.p['c.mc']||'',s=/If sold now, after/.test(t)?rsn(t):NaN;
    if(!Number.isFinite(s)){wait++;continue;}firstT??=q.T/1000-h.s.pos.t_in;
    const a=/· (\d+) s old/.exec(t);if(a)shownAge.push(+a[1]);
    const v=h.v?.sale;if(v&&v.ageMs!=null){const real=v.ageMs/1000+(q.T/1000-h.s.published_s);ages.push(real);if(!a&&real>3)hidden.push(real);}
    if(s>net){over++;ov.push(s-net);}if(s>0!==net>0&&s*net<0)plusMinus++;
    if(h.f.saleNet!=null)err.push(Math.abs(s-h.f.saleNet));
  }
  for(const q of Q)for(const h of q.near)if(!seen.has(h)&&h.status==='held'){seen.add(h);if(h.f.saleNet!=null&&h.f.netRs!=null&&h.f.saleFresh){genuine.n++;if(h.f.saleNet>h.f.netRs){genuine.over++;genuine.by.push(h.f.saleNet-h.f.netRs);}}}
  console.log(`\n${f}: ${held} held seconds; "waiting for bids" ${wait}; first sale figure ${firstT?.toFixed(0)} s after purchase`);
  console.log(`  sale shown above profit: ${over} (${(100*over/(held-wait)).toFixed(0)} %), by middle Rs ${med(ov).toFixed(0)}, 9 in 10 under ${pc(ov,.9)?.toFixed(0)}, most ${Math.max(...ov).toFixed(0)}; one a gain and the other a loss: ${plusMinus}`);
  console.log(`  in the records themselves (same publication): sale above profit ${genuine.over} of ${genuine.n} (${(100*genuine.over/genuine.n).toFixed(0)} %), middle Rs ${med(genuine.by).toFixed(0)}, most ${Math.max(...genuine.by).toFixed(0)}`);
  console.log(`  age of the sale figure: middle ${med(ages).toFixed(1)} s, 9 in 10 under ${pc(ages,.9)?.toFixed(1)}, most ${Math.max(...ages).toFixed(1)}; age printed in ${shownAge.length} seconds; older than 3 s without a printed age: ${hidden.length} (most ${hidden.length?Math.max(...hidden).toFixed(1):0} s)`);
  console.log(`  printed sale against the calculator's latest: middle Rs ${med(err).toFixed(0)}, 9 in 10 under ${pc(err,.9)?.toFixed(0)}, most ${Math.max(...err).toFixed(0)}`);
}
