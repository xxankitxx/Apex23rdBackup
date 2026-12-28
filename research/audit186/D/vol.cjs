'use strict';
// Auditor D · independent ladder generator for the queue tracker (bookEvents). Conservation only.
const fs=require('node:fs'),vm=require('node:vm');
const window={ApexLevels:{cross:()=>null,source:()=>({a:null,b:null})}};
for(const name of ['flows','research'])vm.runInNewContext(fs.readFileSync('D:/ApexOptions/apex/static/insight-'+name+'.js','utf8'),{window},{filename:name});
const R=window.ApexResearch;
function rng(a){return()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
const T=1.8e9;
const stats={intervals:0,eligible:0,shared:0,aggr:0,absorb:0,withdraw:0,identityBad:0,over:0,sumBad:0,multiGroup:0,sharedHasAttr:0,
  totVol:0,totClaim:0,defOnShared:0,dropped:0,maxClaimRatio:0};
for(const seed of [11,22,33,44,55,66]){
  const r=rng(seed),int=(a,b)=>a+Math.floor(r()*(b-a+1));
  let mid=2000+int(0,200);                       // in ticks of 0.05
  const mk=()=>{const bids=[],asks=[];for(let i=0;i<5;i++){bids.push([mid-1-i,int(1,12)*65,int(1,9)]);asks.push([mid+1+i,int(1,12)*65,int(1,9)]);}return {bids,asks};};
  let book=mk(),volume=1000,t=T,prev=new Map(),events=new Map();
  for(let stepNo=0;stepNo<2500;stepNo++){
    let dv=0;
    const u=r();
    const side=r()<.5?'bids':'asks',L=book[side];
    if(u<.30){               // trade into the best level (maybe through it)
      const take=Math.min(int(1,3)*L[0][1]>>1||1,L[0][1]+(L[1]?.[1]||0));
      let left=take;dv+=take;
      while(left>0&&L.length){if(L[0][1]>left){L[0][1]-=left;left=0;}else{left-=L[0][1];L.shift();}}
    }else if(u<.45){         // two levels each lose size, volume covers only one (183's shape)
      const a=Math.floor(L[0][1]*.8),b=Math.floor((L[1]?.[1]||0)*.8);
      if(a>0){L[0][1]-=a;dv+=a;} if(b>0&&L[1])L[1][1]-=b;
    }else if(u<.60){         // pure cancel
      const i=int(0,L.length-1);const c=Math.floor(L[i][1]*(.5+.5*r()));if(c>0&&L[i][1]-c>0)L[i][1]-=c;else if(L.length>2)L.splice(i,1);
    }else if(u<.72){         // add size
      const i=int(0,L.length-1);L[i][1]+=int(1,10)*65;L[i][2]+=1;
    }else if(u<.80){         // volume with no visible change (hidden / inside)
      dv+=int(1,20)*65;
    }else if(u<.88){         // both sides traded
      for(const s of ['bids','asks']){const x=book[s][0];const q=Math.max(1,Math.floor(x[1]*.6));if(x[1]-q>0){x[1]-=q;dv+=q;}}
    }else if(u<.94){         // mid shifts one tick
      const d=r()<.5?-1:1;mid+=d;for(const s of ['bids','asks'])for(const x of book[s])x[0]+=d;
    }
    // refill to five levels, strictly ordered
    for(const s of ['bids','asks']){const Lx=book[s];while(Lx.length<5){const last=Lx.length?Lx.at(-1)[0]:(s==='bids'?mid:mid);Lx.push([s==='bids'?(Lx.length?last-1:mid-1):(Lx.length?last+1:mid+1),int(1,12)*65,int(1,9)]);}}
    if(book.asks[0][0]<=book.bids[0][0]){book=mk();}
    volume+=dv;
    const gap=r()<.08?int(2,3):1;t+=gap;
    const d={received:t,stamp:t,volume,bids:book.bids.map(x=>[+(x[0]*.05).toFixed(2),x[1],x[2]]),asks:book.asks.map(x=>[+(x[0]*.05).toFixed(2),x[1],x[2]])};
    const buy=int(0,400),sell=int(0,400),signed=r()<.8?new Map([['K|CE',{buy,sell}]]):undefined;
    const hadOld=prev.has('K|CE');
    const out=R.bookEvents({depth:{'K|CE':d}},prev,events,t,t,signed);prev=out.now;
    const row=out.rows[0];if(!row){continue;}
    stats.intervals++;
    const b=row.budget;if(!hadOld||!b||b.at!==t)continue;
    stats.eligible++;stats.totVol+=dv;
    if(b.volume!==dv)stats.identityBad++;
    if(Math.abs(b.attributed+b.shared+b.unattributed-b.volume)>1e-9||b.unattributed<-1e-9)stats.identityBad++;
    const born=row.pulses.filter(p=>p.at===t);
    const attr=born.reduce((v,p)=>v+(p.attributed||0),0);
    const groups=new Map();for(const p of born)if(p.shared)groups.set(p.shared.id,p.shared.volume);
    const pooled=[...groups.values()].reduce((v,x)=>v+x,0);
    if(groups.size>1)stats.multiGroup++;
    if(attr>b.attributed+1e-9)stats.sumBad++;
    if(attr<b.attributed-1e-9)stats.dropped++;
    if(attr+pooled>dv+1e-9)stats.over++;
    stats.totClaim+=b.attributed+b.shared;
    if(dv)stats.maxClaimRatio=Math.max(stats.maxClaimRatio,(attr+pooled)/dv);
    for(const p of born){
      if(p.cls==='shared'){if(p.attributed!==null)stats.sharedHasAttr++;}
      if(p.cls==='aggression')stats.aggr++;if(p.cls==='absorption')stats.absorb++;if(p.cls==='withdrawal')stats.withdraw++;
    }
    if(groups.size)stats.shared++;
    // a size loss larger than the volume must never be reported as fully executed
    for(const p of born)if(p.cls==='aggression'&&p.attributed>dv)stats.over++;
  }
}
console.log(JSON.stringify(stats,null,1));
