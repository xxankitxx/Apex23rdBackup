// Detached observer only. These hypotheses produce candidate observations.
// No sizing, fills, timer, I/O, live account mutation or model feedback here.
((root)=>{
  'use strict';
  const num=Number.isFinite, positive=n=>num(n)&&n>0, units=n=>Number.isSafeInteger(n)&&n>0;
  const fresh=(n,max=3)=>num(n)&&n>=0&&n<=max;
  const sign=rr=>rr==='CE'?1:-1, round=n=>Math.round(n*100)/100;
  const leg=(k,rr)=>k+rr;
  const both=['CE','PE'];

  // Current flow comes from the already evaluated option. A sector move, an
  // unsigned queue withdrawal or falling OI alone cannot pass this check.
  function support(frame,s,rr,h,prior){
    if(!h||!num(h.agg_b)||!num(h.agg_s)||h.agg_s<0||h.agg_b<=h.agg_s||
        h.cls_s==='PULLED'||h.cls_so==='PULLED')return null;
    // The signed rates are estimates with a ten-second half life. Require
    // actual recent volume and a rising bid on this leg, even when the
    // aggregate queue score is driven by other instruments.
    const b=prior(s.published_s-10)?.prices.get(leg(s.atm,rr));
    if(!b||b.id!==h.id||h.ttq<=b.ttq||h.bid<=b.bid)return null;
    const prints=h.ttq-b.ttq;
    if(units(h.ss)&&units(b.ss)&&b.ss-h.ss>4*prints)return null;
    const a=frame?.current?.side===rr?frame.current:frame?.other;
    if(!a||a.at!==s.published_s||a.side!==rr||a.strike!==s.atm||a.quoteId!==h.id||
        !a.flowReady||a.holdReason||!Array.isArray(a.rows))return null;
    const r=a.rows.find(x=>x?.id==='flow');
    return positive(r?.quality)&&r.quality<=1&&positive(r.value)&&r.value<=100&&round(r.value*r.quality)>0?
      {flow:round(r.value*r.quality),signedRate:round(h.agg_b-h.agg_s),recentVolume:prints}:null;
  }
  function validQuote(h){
    return h&&Number.isSafeInteger(h.id)&&h.id>=0&&fresh(h.age_s)&&fresh(h.depth_age_s)&&
      positive(h.bid)&&h.ask>=h.bid&&positive(h.ask)&&units(h.bqty)&&units(h.aqty)&&
      positive(h.depth_bid)&&Math.abs(h.bid-h.depth_bid)<=.011&&units(h.depth_bqty)&&units(h.ttq);
  }
  const through=(h,b)=>validQuote(h)&&b&&h.id===b.id&&h.bid>b.ask&&h.ttq>b.ttq;
  // Retain only the bounded hero band on the first publication of a second.
  function sample(s,rows){
    const prices=new Map();
    const frame=root.observerInputs;
    const band=frame?.state===s&&frame.heroes===rows&&frame.heroActive;
    for(const [k,h] of band||rows)if(validQuote(h))prices.set(k,{id:h.id,bid:h.bid,ask:h.ask,ttq:h.ttq,ss:h.ss});
    return {t:s.published_s,f:s.fut_ltp,prices};
  }
  function create(){
    const path=[];
    let link,last,lastTrade,chain,pending,seen,rotationAt,coverAt,range;
    function clear(){
      path.length=0;link=last=lastTrade=chain=pending=range=null;
      seen=rotationAt=coverAt=0;
    }
    clear();
    const prior=t=>{
      let lo=0,hi=path.length;
      while(lo<hi){
        const mid=(lo+hi)>>>1;
        if(path[mid].t<=t)lo=mid+1;else hi=mid;
      }
      const point=path[lo-1];
      return point&&t-point.t<=4.5?point:null;
    };

    // Non-breakout: futures turned back INSIDE the preceding minute's sampled
    // range. At the turn and now both premiums must belong to the same pair.
    // These fixed research thresholds are neither odds nor live entry gates.
    function rotation(s,frame,read){
      const t=s.published_s, f=s.fut_ltp, k=s.atm;
      const start=prior(t-60);
      if(!start)return null;
      // Intrasecond quotes can change both support and the retracement.
      // Only reuse extrema of the identical immutable sample window.
      if(range?.start!==start){
        let high=start,low=start;
        for(let i=path.length-1;i>=0&&path[i].t>start.t;i--){
          const x=path[i];
          if(x.f>high.f)high=x;
          if(x.f<low.f)low=x;
        }
        range={start,high,low};
      }
      const {high,low}=range;
      if(f<=low.f||f>=high.f)return null;
      for(const rr of both){
        const turn=rr==='CE'?low:high, d=sign(rr);
        const span=d*(start.f-turn.f), regain=d*(f-turn.f);
        if(turn.t<=rotationAt||t-turn.t<10||t-turn.t>30||span<Math.max(5,.35*(high.f-low.f))||
            regain<.25*span||regain>.75*span)continue;
        const rows=read(),other=rr==='CE'?'PE':'CE',h=rows.get(leg(k,rr)),opp=rows.get(leg(k,other));
        const b=turn.prices.get(leg(k,rr)),o=turn.prices.get(leg(k,other));
        if(!through(h,b)||!validQuote(opp)||!o||opp.id!==o.id||opp.ttq<=o.ttq||opp.ask>=o.bid)continue;
        const supportNow=support(frame,s,rr,h,prior);
        if(!supportNow)continue;
        return {kind:'rotation',rr,strike:k,turnAt:turn.t,turn:turn.f,rangeLow:low.f,rangeHigh:high.f,
          regained:round(regain/span*100),bidLift:round(h.bid-b.ask),oppositeFall:round(o.bid-opp.ask),...supportNow,
          why:'Futures retraced '+Math.round(regain/span*100)+'% inside the last minute. '+rr+
            ' bid cleared its turn ask, '+other+' ask fell below its old bid and flow agrees.'};
      }
      return null;
    }

    // A decline is dated only between receipts of two distinct chain files.
    // Require price pressure already visible before the earlier file, allowing
    // for the call/put receipt skew and a further two seconds. The exchange
    // event time and the identity of anyone closing remain unknown.
    function poll(s){
      const t=s.published_s, stamp=s.chain_stamp_s, skew=s.pressure?.pair_skew_s, age=s.pressure?.chain_age;
      if(!positive(stamp)||s.chain_expiry!==s.w0||s.pressure?.chain_rejected||
         !Array.isArray(s.chain)||!s.chain.length||!fresh(age,135)||!fresh(skew,5)||
         !fresh(t-stamp,135-skew)||Math.abs(t-stamp-age)>2||stamp<seen){
        chain=pending=null;return 'OI unavailable or stale';
      }
      if(stamp===seen)return chain?'Monitoring OI changes':'Waiting for a fresh OI poll';
      const prev=chain;
      pending=chain=null;seen=stamp;
      // Old receipts carried into a restart cannot be paired with later quotes.
      if(t-stamp>5)return 'Waiting for a fresh OI poll';
      const prices=prior(stamp-skew-2), base=prior(stamp-skew-32);
      if(!prices||!base)return 'Warming pre-poll history';
      const pairs=new Map();
      for(const row of s.chain){
        if(!Array.isArray(row))continue;
        const [k,c,p]=row;
        if(!units(k)||k%50)continue;
        pairs.set(k,!pairs.has(k)&&units(c)&&units(p)?{CE:c,PE:p}:null);
      }
      const start=stamp-skew;
      chain={stamp,prices,base,pairs};
      if(!prev||start<=prev.stamp)return 'Waiting for a second OI poll';
      const k=s.atm, before=prev.pairs.get(k), after=pairs.get(k);
      if(!before||!after)return 'No matched ATM OI';
      if(before.CE===after.CE&&before.PE===after.PE){
        // Repeated figures never renew the baseline or pre-poll stress.
        chain=prev;
        return 'Unchanged ATM OI';
      }
      if(stamp-prev.stamp>135)return 'Prior OI observation too old';
      const rr=prev.prices.f>prev.base.f?'CE':'PE';
      const key=leg(k,rr), early=prev.base.prices.get(key), stress=prev.prices.prices.get(key);
      const move=sign(rr)*(prev.prices.f-prev.base.f);
      if(move<5||!stress||!early||stress.id!==early.id||stress.bid<=early.ask||
          stress.ttq<=early.ttq||after[rr]>=before[rr])return 'No aligned OI decline following stress';
      pending={rr,k,stamp,from:prev.stamp,stress,stressAt:prev.prices.t,fut:prev.prices.f,
        drop:before[rr]-after[rr],initial:before[rr],move};
      return 'Checking premium and flow';
    }
    function covering(s,frame,rows){
      const p=pending,t=s.published_s;
      if(!p)return null;
      if(t-p.stamp>15||p.k!==s.atm||p.stamp<=coverAt){pending=null;return null;}
      // A moving chain grid cannot silently substitute another strike, or
      // revise the pending observation under an unchanged file timestamp.
      let matched=0;
      for(const row of s.chain)if(Array.isArray(row)&&row[0]===p.k){
        if(row[p.rr==='CE'?1:2]!==p.initial-p.drop){pending=null;return null;}
        matched++;
      }
      if(matched!==1){pending=null;return null;}
      const h=rows.get(leg(p.k,p.rr));
      // A fresh bid and depth observed after the newer receipt are required.
      if(!through(h,p.stress)||t-Math.max(h.age_s,h.depth_age_s)<=p.stamp||
          s.fut_trade_stamp_s<=p.stamp||sign(p.rr)*(s.fut_ltp-p.fut)<=0)return null;
      const supportNow=support(frame,s,p.rr,h,prior);
      if(!supportNow)return null;
      return {kind:'covering',rr:p.rr,strike:p.k,stressAt:p.stressAt,stressMove:round(p.move),
        oiFrom:p.from,oiTo:p.stamp,oiDrop:p.drop,priorOI:p.initial,bidLift:round(h.bid-p.stress.ask),
        volume:h.ttq-p.stress.ttq,...supportNow,
        why:'Possible covering only. '+p.rr+' OI fell '+p.drop+' between polls after earlier price pressure. '+
          'Bid, volume, futures and flow advanced. Closers unknown.'};
    }
    function step(s,frame,heroes){
      const t=s?.published_s, day=s?.now?.slice?.(0,10), stamp=s?.fut_trade_stamp_s;
      const key=[day,s?.w0,s?.reconnects,s?.blackout?.gaps_today].join('|');
      if(!positive(t)||!day||!/^\d{4}-\d\d-\d\d$/.test(s.w0)||s.w0<day||s.mode!=='live'||s.phase!=='CTS'||s.feed!=='LIVE'||
         s.blackout?.on||!s.conductor||s.conductor.inputs?.paused||s.pos?.unresolved||
         !num(s.health?.lag_s)||Math.abs(s.health.lag_s)>5||!positive(s.fut_ltp)||
         !fresh(s.fut_age)||!fresh(s.fut_trade_age_s)||!positive(stamp)||!fresh(t-stamp)||
         !units(s.atm)||s.atm%50){
        clear();return {candidates:[],status:'Waiting for fresh futures and contract identity'};
      }
      if(key!==link||t-last>4.5)clear();
      if(last&&(t<=last||stamp<lastTrade))return {candidates:[],status:'Out-of-order observation'};
      link=key;last=t;lastTrade=stamp;
      const quiet=!(s.pos||s.pos_pending||s.conductor.owner);
      const save=!path.length||Math.floor(path.at(-1).t)!==Math.floor(t);
      const oi=poll(s);
      const warm=path.length>0&&t-path[0].t>=60;
      // The observer can lend this publication's validated hero map. Avoid a
      // second scan of the option band on ordinary non-candidate frames.
      const read=()=>heroes??=root.ApexFlows.heroRows(s);
      const cover=quiet&&pending?covering(s,frame,read()):null;
      const turn=quiet&&warm&&t-rotationAt>10?rotation(s,frame,read):null;
      if(save){
        path.push(sample(s,read()));
        range=null;
        while(path.length&&t-path[0].t>66)path.shift();
      }
      // One underlying opportunity per publication. An opposing turn makes
      // the observation ambiguous. Do not enter either branch on a conflict.
      if(cover){coverAt=cover.oiTo;pending=null;}
      if(turn)rotationAt=t;
      if(cover&&turn&&cover.rr!==turn.rr)return {candidates:[],status:'Conflicting directions',oi};
      if(cover&&turn)cover.alsoRotation=true;
      const candidate=cover||turn;
      const status=candidate?candidate.why:!quiet?'Live pair occupied':pending?'Checking OI decline against live flow':
        !warm?'Warming one minute of prices':'Watching for a range turn or OI decline';
      return {candidates:candidate?[candidate]:[],status,oi};
    }
    return {step};
  }
  root.ApexDiscovery234=Object.freeze({create});
})(window);
