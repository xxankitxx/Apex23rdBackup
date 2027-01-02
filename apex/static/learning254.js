// Prospective research in the detached evidence worker ONLY. No subscriptions,
// timers, orders, score mutations, strategy hooks, or outcome-dependent retries.
((root)=>{
  'use strict';
  const num=Number.isFinite, pos=n=>num(n)&&n>0, fresh=(n,m=3)=>num(n)&&n>=0&&n<=m;
  const round=x=>Math.round((x+Number.EPSILON)*100)/100;
  const sources=['apex_edge','spot_orb45','srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
    'labExpansion','labContinuation','labProtection'];
  const longGrids=[60,120,360], sessions=['up','down','quiet','range','unknown'];
  const local=['avwap','reversal','heavy','divergence','vacuum','premium','trend'];
  const externalTypes=['failedLow','failedHigh','cover'];
  const rights=['CE','PE'], offsets=[0,1,2,-1], direction=rr=>rr==='CE'?1:-1;
  const slots=rights.flatMap(rr=>offsets.map(offset=>({
    rr,dir:direction(rr),distance:direction(rr)*50*offset,name:rr+'/'+offset
  })));
  const increment=(obj,key)=>obj[key]=(obj[key]||0)+1;
  const refValid=(x,t)=>x&&t-x.t>=10&&t-x.t<=25;
  const count=x=>Number.isSafeInteger(x)&&x>0;
  const contract=(expiry,k,rr)=>'NIFTY|OPT|'+(expiry??'')+'|'+(k??'')+'|'+(rr??'');
  const band=(rr,k)=>k+rr;
  function weighted(r){
    return pos(r?.quality)&&r.quality<=1&&num(r.value)&&Math.abs(r.value)<=100?round(r.quality*r.value):null;
  }
  function evidence(s,f,h){
    if(!h)return null;
    let a=typeof f?.candidates?.get==='function'?f.candidates.get(contract(s.w0,h.strike,h.rr)):null;
    if(a==null){
      a=f?.current;
      if(a?.strike!==h.strike||a.side!==h.rr)a=f?.other;
    }
    if(!a||a.holdReason||a.at!==s.published_s||a.quoteId!==h.id||a.side!==h.rr||a.strike!==h.strike)return null;
    const anchor=a.rows?.[0],z=anchor?.setup,dir=direction(h.rr);
    const reactions=a.rows?.[4]?.reactions?.FUT;
    const zone=reactions?.[dir===1?'support':'resistance'];
    const room=reactions?.[dir===1?'resistance':'support'];
    const valid=pos(reactions?.price)&&Math.abs(s.fut_ltp-reactions.price)<.01;
    const recognized=v=>valid&&count(v?.count)&&pos(v.level)&&v.found<=s.published_s&&
      pos(v.found)&&typeof v.id==='string'&&v.id.length>0;
    const touch=recognized(zone)&&dir*(s.fut_ltp-zone.level)>=0&&Math.abs(s.fut_ltp-zone.level)<=3?
      {at:s.published_s,level:zone.level,id:zone.id,held:zone.count,price:s.fut_ltp}:null;
    // The first matching row wins, even if its quality fails validation.
    // A held frame can have different row order or omit a factor entirely.
    let flow=a.flowReady?undefined:null,stocks,structure;
    if(Array.isArray(a.rows))for(const r of a.rows){
      const id=r?.id;
      if(id==='flow'&&flow===undefined)flow=weighted(r);
      if(id==='stocks'&&stocks===undefined)stocks=weighted(r);
      if(id==='structure'&&structure===undefined)structure=weighted(r);
      if(flow!==undefined&&stocks!==undefined&&structure!==undefined)break;
    }
    return {flow:flow??null,stocks:stocks??null,structure:structure??null,
      touch,room:recognized(room)&&dir*(room.level-s.fut_ltp)>=0?Math.abs(room.level-s.fut_ltp):null,
      score:num(a.score)?a.score:null,
      confirmed:a.pending===false&&anchor?.id==='anchor'&&anchor.confirmation===1&&z?.v===1&&z.qualified===true&&
        z.state==='confirmed'&&z.seq===1&&z.follow===true&&z.held===true&&!!z.prior15&&!!z.bounce&&z[h.rr.toLowerCase()]===h.strike};
  }
  function source(s){
    const a=root.ApexLevels.source(s)?.a;
    return a?.day===s.now.slice(0,10)&&a.expiry===s.w0&&a.generation===s.reconnects&&fresh(s.published_s-a.made,3.5)?a:null;
  }
  function depthQty(s,a,h){
    const d=a?.context?.depth?.[h.strike+'|'+h.rr],asks=d?.asks;
    if(!Array.isArray(asks)||!asks.length||!count(h.aqty)||d.stamp>a.made||d.received>a.made||
       !fresh(s.published_s-d.stamp)||!fresh(s.published_s-d.received)||Math.abs(asks[0]?.[0]-h.ask)>.011)return null;
    let prev=0,total=0;
    for(let j=0;j<Math.min(3,asks.length);j++){
      const z=asks[j];
      if(!Array.isArray(z)||!pos(z[0])||z[0]<=prev||!count(z[1]))return null;
      prev=z[0];total+=j?z[1]:Math.min(h.aqty,z[1]);
    }
    return {qty:total,n:Math.min(3,asks.length)};
  }
  function quote(h){
    return Number.isSafeInteger(h?.id)&&h.id>=0&&fresh(h.age_s)&&pos(h.bid)&&num(h.ask)&&h.ask>=h.bid;
  }
  function regime(points){
    // Once-per-second observations, not tick count. Missing seconds are
    // neither zero returns nor a reason to erase an entire minute. A long
    // break or a nearly empty sample is explicitly unknown.
    const size=points.length;
    if(size<8||points[size-1].t-points[0].t<45)return 'unknown';
    let quadratic=0,lo=points[0].f,hi=lo;
    for(let i=1;i<size;i++){
      const z=points[i],p=points[i-1];
      if(z.t-p.t>15||z.t<=p.t||!pos(z.f)||!pos(p.f))return 'unknown';
      const change=z.f-p.f;
      quadratic+=change*change;
      lo=Math.min(lo,z.f);hi=Math.max(hi,z.f);
    }
    const change=points[size-1].f-points[0].f;
    // A single discontinuous jump is not sustained momentum.
    return hi-lo<5?'quiet':Math.abs(change)<1.5*Math.sqrt(quadratic)?'range':change>0?'up':'down';
  }
  // Pick one primary explanation. Overlapping families are tags, never extra votes or extra fills.
  function patterns(x,b,d,fail){
    const tags=[];
    if(!b||b.instrument!==x.instrument||!pos(x.f)||!pos(b.f))return tags;
    const move=d*(x.f-b.f),flow=x.flow>0,printed=pos(x.ttq)&&pos(b.ttq)&&x.ttq>b.ttq;
    // Price support and breadth can lead a quote. They do not depend on
    // paying a spread twice just to see the early setup.
    if(x.confirmed&&b.confirmed===false&&move>=0)tags.push('avwap');
    if(x.structure>=20&&num(b.structure)&&b.structure<=0&&move>0){
      if(x.lastTouch&&x.lastTouch.at>=b.t&&x.lastTouch.at<x.t&&d*(x.f-x.lastTouch.price)>0)
        tags.push('reversal');
      else fail?.('noTestedTouch');
    }
    if(x.stocks>=25&&num(b.stocks)&&x.stocks-b.stocks>=15&&move>=0)tags.push('heavy');
    // A disagreement has no predetermined winner. Require this option
    // and its side of the weighted cash basket to agree independently.
    if(pos(x.peer)&&pos(b.peer)&&Math.abs(move)>=3&&(x.f-b.f)*(x.peer-b.peer)<0){
      if(x.stocks>0&&printed&&x.bid>b.ask)tags.push('divergence');
      else fail?.('disagreementUnconfirmed');
    }
    if(x.ask>b.ask&&pos(x.aqty)&&pos(b.aqty)&&x.aqty*2<=b.aqty&&move>0){
      if(flow&&x.aggression>0&&printed&&x.ttq-b.ttq>=b.aqty&&x.depthLevels>=2&&
          x.depthLevels===b.depthLevels&&pos(x.depthQty)&&x.depthQty*2<=b.depthQty&&x.askConfirmed)
        tags.push('vacuum');
      else fail?.('supplyUnconfirmed');
    }
    if(x.bid>=b.ask*1.02&&move>=0){
      if(printed&&flow&&x.aggression>0)tags.push('premium');
      else fail?.('expansionUnconfirmed');
    }
    if(move>=5&&(d>0?x.regime==='up':x.regime==='down')){
      if(flow&&printed&&x.bid>b.bid)tags.push('trend');
      else fail?.('trendUnconfirmed');
    }
    return tags;
  }
  function choose(plan,family,market,rr,isExpiry){
    if(rr&&typeof isExpiry==='boolean'){
      const specific=plan.cells?.[family+'/'+market+'/'+rr+'/'+(isExpiry?'expiry':'regular')];
      if(specific)return specific;
    }
    return plan.cells?.[family+'/'+market]??plan.cells?.[family]??null;
  }
  function policy(progress,day,method){
    const z=progress?.automation254?.plan;
    return z&&method&&z.method===method&&progress.day<day&&z.asOf<=progress.day&&z.until>=day&&
      [z.cells,z.variants].every(v=>v&&typeof v==='object'&&!Array.isArray(v))?z:{cells:{},variants:{}};
  }
  function create(settings,day,method,build,progress){
    const plan=policy(progress,day,method), api=root.ApexResearch,cash=settings.start;
    const suite=root.ApexAccounts254.create(settings,plan);
    const probes=[],path=[],last=new Map(),seen=new Set(),branches=new Map(),lastStudy=new Map();
    let leadKey,leadTime;
    let seq=0,first=null,previous=0,stream='',breaks=0,n=0,stamp=0,pulse=0,counted=0,extended=0;
    const coverage={samples:0,quiet:0,unavailable:0,conflicts:0,capacity:0,missingBook:0,extendedCapacity:0,
      failures:0,bars:0,regimes:Object.fromEntries(sessions.map(k=>[k,0])),refusals:{},
      external:{seen:0,accepted:0,refused:{}},bySlot:{},tags:Object.fromEntries([...local,...externalTypes].map(k=>[k,0]))};
    const refuse=why=>increment(coverage.refusals,why);
    const invalid=why=>{coverage.failures++;refuse(why);};
    const refusedNews=why=>increment(coverage.external.refused,why);
    function addBranch(book){
      if(!sources.includes(book)||branches.has(book))throw Error('Unexpected research book');
      const test=plan.variants[book]??'protect';
      const variants={};
      for(const v of ['base','test'])variants[book+'_'+v]={entries:true,includePair:false,
        adaptive:v==='test'&&test==='protect',accept:d=>v==='base'||test==='protect'||
          test==='confirm'&&d.features.flow>0&&d.features.stocks>0||
          test==='structure'&&d.features.structure>0&&d.features.stocks>0||
          test==='anchor'&&d.features.confirmed===true&&d.features.flow>0||
          test==='premium'&&d.features.aggression>0&&d.features.bid>=.99*d.features.ask};
      const suite=root.ApexAccounts254.create(settings,plan,{variants});
      branches.set(book,{suite,stats:Object.values(suite.x.books),busy:false});
    }
    // Attached only to the last receipt of an existing append. A partial
    // path cannot become a return. Leave completed horizons untouched.
    let recovery=null;
    function checkpoint(){
      return {first,previous,seq,n,breaks,pulse,counted,coverage,last:[...last],seen:[...seen],
        refusals:[...lastStudy].filter(([,t])=>previous-t<180),
        pending:probes.filter(u=>!u.far).map(u=>u.d.id),extended,
        main:suite.checkpoint(),branches:[...branches].map(([k,b])=>[k,b.suite.checkpoint()])};
    }
    function restore(saved,through){
      if(first||saved.main.x.day!==day||saved.main.x.at!==saved.previous||through<saved.previous)
        throw Error('Invalid research recovery point');
      ({first,seq,n,breaks,pulse,counted}=saved);
      Object.assign(coverage,saved.coverage);
      previous=through;
      for(const id of saved.seen)seen.add(id);
      for(const pair of saved.last)last.set(...pair);
      for(const pair of saved.refusals)lastStudy.set(...pair);
      recovery=saved;
    }
    function step(s,f,{terminal=false,sequenceBreak=false,heroes,events=[],external=[],unavailable=false}={}){
      const rows=[],t=s.published_s,hh=s.now.slice(11,16);
      const emit=(kind,x)=>rows.push({...x,kind});
      const read=()=>heroes??=root.ApexFlows.heroRows(s);
      const generation=s.reconnects+'/'+s.blackout?.gaps_today+'/'+s.w0;
      if(recovery&&t<=previous)return rows;
      const changed=!!previous&&stream!==generation;
      const gap=!!recovery||!terminal&&!!previous&&(sequenceBreak||t-previous>4.5||changed);
      if(!first){
        first=t;
        emit('start',{method,build,settings,plan,prior:progress?.day??null,close:s.fo_close||'15:45'});
      }
      if(recovery){
        breaks++;
        const unknown=suite.restore(recovery.main,t);
        for(const [book,state] of recovery.branches){
          addBranch(book);
          unknown.push(...branches.get(book).suite.restore(state,t));
        }
        emit('resumed',{previous,checkpoint:recovery.previous,seconds:t-previous,
          unknown:recovery.pending.length,unknownAccounts:unknown.length,unfinishedHorizons:recovery.extended});
        for(const id of recovery.pending)emit('path',{id,reason:'interrupted',outcome:'unknown',marks:[]});
        rows.push(...unknown);
        recovery=null;
      }else if(gap){breaks++;emit('break',{previous,why:changed?'generation':sequenceBreak?'sequence':'elapsed'});}
      if(!previous&&sequenceBreak)refuse('initialSequence');
      if(unavailable)coverage.missingBook++;
      const active=!terminal&&s.mode==='live'&&s.phase==='CTS'&&s.feed==='LIVE'&&!s.blackout?.on&&
        !s.conductor?.inputs?.paused&&s.champion==='conductor'&&s.conductor?.policy==='pair'&&!s.conductor?.fault&&
        num(s.health?.lag_s)&&Math.abs(s.health.lag_s)<=5;
      if(changed||!active){path.length=0;stamp=0;}
      const updated=active&&!gap&&pos(s.fut_ltp)&&pos(s.fut_trade_stamp_s)&&fresh(s.fut_age)&&
        fresh(t-s.fut_trade_stamp_s)&&fresh(s.fut_trade_age_s)&&Math.abs(t-s.fut_trade_stamp_s-s.fut_trade_age_s)<=.00051&&
        s.fut_trade_stamp_s>=stamp;
      if(updated)stamp=s.fut_trade_stamp_s;
      previous=t;stream=generation;n++;
      const until=[s.conductor?.buys_until,s.voice?.buys_until].find(z=>/^([01]\d|2[0-3]):[0-5]\d$/.test(z))||'14:45';
      const hours=hh>=settings.entry&&hh<until&&(day!==s.w0||hh<settings.zeroEnd);
      const flat=!s.pos&&!s.pos_pending&&!s.conductor?.owner&&!s.conductor?.src;
      const second=Math.floor(t),sample=updated&&second!==pulse;
      // A later fresh observation can replace a provisional unknown in this
      // second. Repeated intrasecond updates never increase the denominator.
      if(active&&counted!==second){counted=second;coverage.bars++;coverage.regimes.unknown++;}
      if(sample){
        pulse=second;
        while(path.length&&t-path[0].t>64.5)path.shift();
        path.push({t,f:s.fut_ltp,legs:{}});
      }
      let reg;
      const market=()=>reg??=updated?regime(path):'unknown';
      if(sample){coverage.regimes.unknown--;increment(coverage.regimes,market());}
      let a;
      const snapshot=()=>a===undefined?a=source(s):a;
      const validSpot=pos(s.spot)&&fresh(s.spot_range?.age,5);
      const k=validSpot?Math.ceil((s.spot-25)/50)*50:0;
      const gridFrame=Number.isSafeInteger(k+100)&&root.observerInputs?.state===s?root.observerInputs:null;
      let cache,peer,liveGreeks;
      function current(h,slot){
        const code=band(h.rr,h.strike);
        const known=cache?.get(code);
        if(known)return known;
        let b=null,lastTouch=null,prior=null;
        // Search at most one minute of points. Old rows or a different
        // instrument must never supply a baseline, a touch or depletion.
        // The point just appended for this sample has time t. It cannot
        // supply a prior observation, even if an earlier slot filled it.
        for(let i=path.length-(sample?2:1);i>=0;i--){
          const p=path[i];
          if(t-p.t>25)break;
          const z=p.legs[code];
          if(!z||z.t>=t)continue;
          if(z.instrument!==h.id)break;
          if(!prior&&t-z.t>=1&&t-z.t<=5)prior=z;
          if(!lastTouch&&z.touch)lastTouch=z.touch;
          if(refValid(z,t)){b=z;break;}
        }
        const src=snapshot(),depth=depthQty(s,src,h),sign=direction(h.rr);
        // Only the peer market and Greek clock are common to every leg
        // in this publication. A missing peer is a checked result too.
        if(peer===undefined){
          const bank=src?.context?.markets?.['BANKNIFTY|FUT'];
          peer=Array.isArray(bank)&&pos(bank[0])&&bank[1]<=src.made&&fresh(t-bank[1],5)?bank[0]:null;
          liveGreeks=fresh(s.greek_age_s,2);
        }
        const e=evidence(s,f,h),{bid,ask,aqty,ttq}=h;
        const aggression=num(h.agg_b)&&num(h.agg_s)&&h.agg_b>=0&&h.agg_s>=0?h.agg_b-h.agg_s:null;
        const instrument=h.id,future=updated?s.fut_ltp:null,spot=validSpot?s.spot:null,strike=h.strike;
        const regime=market(),reference=b?.t??null,fChange=updated&&b?s.fut_ltp-b.f:null;
        const delta=liveGreeks&&num(h.delta)&&sign*h.delta>0&&Math.abs(h.delta)<=1?h.delta:null;
        const iv=liveGreeks&&pos(h.iv)?h.iv:null;
        const gamma=liveGreeks&&num(h.gamma)&&h.gamma>=0?h.gamma:null;
        const vega=liveGreeks&&pos(h.vega)?h.vega:null;
        const theta=liveGreeks&&num(h.theta)&&h.theta<=0?h.theta:null;
        const ivChange=iv!==null&&pos(b?.iv)?iv-b.iv:null;
        const qty=depth?.qty??null,depthLevels=depth?.n??null;
        const priorDepth=prior&&prior.depthLevels>=2?{t:prior.t,ask:prior.ask,levels:prior.depthLevels,qty:prior.depthQty}:null;
        const askConfirmed=!!(prior&&b&&prior.depthLevels>=2&&prior.depthLevels===b.depthLevels&&
          pos(prior.depthQty)&&prior.depthQty*2<=b.depthQty&&prior.ask>b.ask&&h.ask>=prior.ask);
        // Build each sampled leg at its full width. Unscored legs omit the
        // evidence fields entirely. Both layouts preserve journal key order.
        const x=e?{flow:e.flow,stocks:e.stocks,structure:e.structure,touch:e.touch,room:e.room,
          score:e.score,confirmed:e.confirmed,t,bid,ask,aqty,ttq,aggression,instrument,f:future,spot,strike,
          peer,regime,reference,fChange,delta,iv,gamma,vega,theta,ivChange,depthQty:qty,depthLevels,
          lastTouch,priorDepth,askConfirmed}:
          {t,bid,ask,aqty,ttq,aggression,instrument,f:future,spot,strike,peer,regime,reference,fChange,
            delta,iv,gamma,vega,theta,ivChange,depthQty:qty,depthLevels,lastTouch,priorDepth,askConfirmed};
        // Decompose the *already observed* midpoint change. IV is derived
        // from price too, so this residual is diagnostic, never a new vote.
        if(b&&num(x.fChange)&&num(x.ivChange)&&num(b.delta)&&num(b.gamma)&&num(b.theta)&&num(b.vega)){
          x.premiumMove=((x.bid+x.ask)-(b.bid+b.ask))/2;
          x.greekMove=api.move({delta:b.delta,gamma:b.gamma,theta:b.theta,vega:b.vega,rr:h.rr},
            x.fChange,(t-b.t)/60,x.ivChange);
          x.residual=x.premiumMove-x.greekMove;
        }
        if(b&&prior&&num(prior.stocks)&&num(b.stocks)&&num(x.fChange)){
          x.stocksAhead=prior.stocks>=25&&prior.stocks-b.stocks>=15&&sign*(prior.f-b.f)<=0&&sign*x.fChange>0;
          if(x.stocksAhead)x.stockLead={at:prior.t,f:prior.f,stocks:prior.stocks};
        }
        const view={x,b};
        // The grid is the final consumer and visits each normal slot once.
        // Still consult entries from lead, book and news proposals. Preserve
        // the general cache for mismatched rows or unsafe strike arithmetic.
        if(slot!==code||!gridFrame||heroes!==gridFrame.heroes)(cache??=new Map()).set(code,view);
        return view;
      }
      // Fixed grid after the actual funded purchase. A missing level is never
      // carried forward, and a missing horizon is never turned into zero P&L.
      // Several probes may request the very same quote in this publication.
      // Reuse only an identical request on this immutable frame. Each probe
      // still verifies its own ladder, cost, size and receipt. Nothing here
      // is shared with a funded account or survives step().
      let lastBid,lastAsk;
      function probeQuote(d,after,qty){
        const prior=qty===undefined?lastAsk:lastBid;
        if(prior&&prior.key===d.key&&prior.instrument===d.instrument&&prior.after===after&&prior.qty===qty&&
           prior.strike===d.strike&&prior.rr===d.rr&&prior.expiry===d.expiry)
          return prior.quote;
        const quote=qty===undefined?api.shadowQuote(s,d,after,cash):
          api.shadowQuote(s,{key:d.key,rr:d.rr,strike:d.strike,expiry:d.expiry,id:d.instrument,qty},after,0);
        const entry={key:d.key,instrument:d.instrument,strike:d.strike,rr:d.rr,expiry:d.expiry,after,qty,quote};
        if(qty===undefined)lastAsk=entry;else lastBid=entry;
        return quote;
      }
      function endProbe(i,u,reason){
        if(!u.far)emit('path',{id:u.d.id,reason,marks:u.marks});
        else extended--;
        probes.splice(i,1);
      }
      function advance(u){
        if(u.far){u.grid=longGrids[++u.far-1];return;}
        if(++u.grid<=36)return;
        emit('path',{id:u.d.id,reason:'complete',marks:u.marks});
        // Long horizons have separate capacity and retain no old ladder.
        // They never displace a new short probe or affect its account.
        if(extended>=48){coverage.extendedCapacity++;u.grid=null;return;}
        u.marks=null;u.far=1;extended++;u.grid=longGrids[0];
      }
      for(let i=probes.length-1;i>=0;i--){
        const u=probes[i],d=u.d,b=u.buy;
        if(terminal||s.w0!==d.expiry||s.lot_size!==d.lot||s.slice_limit!==d.slice||(!b&&(gap||!active))){
          endProbe(i,u,terminal?'close':'interrupted');continue;
        }
        const code=u.code,quotes=read(),h=quotes.get(code);
        if(h?h.id!==d.instrument:quotes.has(code)){endProbe(i,u,'changed token');continue;}
        if(gap||!active){u.blockedThrough=t;continue;}
        if(b&&t<=b.fill+5*u.grid)continue;
        if(!b){
          if(t>d.signal+5){endProbe(i,u,'no funded ask');continue;}
          const q=h&&probeQuote(d,d.signal);
          if(!pos(q?.price))continue;
          const depth=snapshot()?.context?.depth?.[d.strike+'|'+d.rr];
          if(!depth||depth.stamp!==q.depthAt)continue;
          const asks=depth.asks.map(([p,m],j)=>[p,j?m:Math.min(m,h.aqty)]);
          if(api.affordable(cash,d.lot,d.slice,asks)!==q.qty||api.sweep(asks,q.qty,true)!==q.price)continue;
          const fee=round(api.fees(q.qty,q.price*q.qty,true,d.slice)),debit=round(q.price*q.qty+fee);
          if(!(debit>0&&debit<=cash))continue;
          u.buy={id:d.id,fill:t,qty:q.qty,price:q.price,fee,debit,quoteAt:q.quoteAt,depthAt:q.depthAt,
            key:d.key,instrument:d.instrument,asks};
          emit('funded',u.buy);continue;
        }
        while(u.grid&&(t>b.fill+5*u.grid+3||b.fill+5*u.grid<=u.blockedThrough))advance(u);
        if(u.grid&&t>b.fill+5*u.grid){
          const due=b.fill+5*u.grid,q=h&&probeQuote(d,due,b.qty);
          if(pos(q?.price)&&q.qty===b.qty){
            const depth=snapshot()?.context?.depth?.[d.strike+'|'+d.rr];
            if(depth?.stamp!==q.depthAt||!Array.isArray(depth.bids))continue;
            const cap=Math.min(h.bqty,fresh(h.depth_age_s)&&Math.abs(h.depth_bid-h.bid)<=.011&&
              pos(h.depth_bqty)?h.depth_bqty:Infinity);
            const bids=depth.bids.slice(0,5).map(([p,m],j)=>[p,j?m:Math.min(m,cap)]);
            if(api.sweep(bids,b.qty,false)!==q.price)continue;
            const fee=round(api.fees(b.qty,q.price*b.qty,false,d.slice));
            let offer=null;
            if(u.grid<=3&&depth?.stamp===q.depthAt){
              const a=probeQuote(d,due);
              if(pos(a?.price)&&a.depthAt===q.depthAt&&a.quoteAt===q.quoteAt){
                const asks=depth.asks.map(([p,m],j)=>[p,j?m:Math.min(m,h.aqty)]);
                const price=api.sweep(asks,b.qty,true);
                if(pos(price))offer={price,asks};
              }
            }
            const mark={grid:u.grid,t,quote:q.quoteAt,depth:q.depthAt,price:q.price,fee,
              net:round(q.price*b.qty-fee-b.debit),offer,bids};
            if(u.far)emit('horizon',{id:d.id,...mark});
            else u.marks.push(mark);
            advance(u);
          }
        }
        if(!u.grid){if(u.far)extended--;probes.splice(i,1);}
      }
      let idle,branchSignals;
      function proposal(book,family,leg,h,tags,features){
        const rr=leg.rr,k=leg.strike,key=contract(s.w0,k,rr),regime=market(),cell=choose(plan,family,regime,rr,s.w0===day);
        const d={book,family,key,rr,strike:k,instrument:h?.id??leg.id,expiry:s.w0,signal:t,id:'i'+(++seq),
          regime,lot:s.lot_size,slice:s.slice_limit,cash,tags,features,forecast:cell,eligible:false};
        return d;
      }
      function record(d){
        emit('idea',d);
        if(d.book==='lead'&&!d.timely){
          emit('path',{id:d.id,marks:[],reason:'late source'});return;
        }
        if(probes.length-extended>=24){
          coverage.capacity++;emit('path',{id:d.id,marks:[],reason:'capacity'});return;
        }
        probes.push({d,code:band(d.rr,d.strike),marks:[],grid:1});
      }
      function branch(book,d){
        if(!sources.includes(book))return;
        (branchSignals??=new Map()).set(book,[{...d,eligible:true}]);
      }
      let decision;
      const p=s.pos;
      // A lead may remain visible through hundreds of updates. The set is
      // append-only, so a repeated primitive identity is already covered.
      const leadId=!terminal&&p&&p.key&&pos(p.t_in)&&(p.key!==leadKey||p.t_in!==leadTime)?
        p.key+'/'+p.t_in:null;
      if(leadId&&!seen.has(leadId)){
        seen.add(leadId);
        if(typeof p.key==='string'){leadKey=p.key;leadTime=p.t_in;}
        const h=read().get(band(p.rr,p.strike)),ok=quote(h)&&p.id===h.id;
        const d=proposal('lead',p.src||'unknown',p,ok?h:null,[],ok?current(h).x:{});
        d.sourceAt=p.t_in;d.timely=!p.pending&&fresh(t-p.t_in,5)&&ok;
        d.assessed=!!(d.timely&&updated);d.branch=!!(active&&hours&&d.timely&&sources.includes(p.src));
        decision={key:p.key,sourceAt:p.t_in,allow:d.forecast?.action!=='avoid'||!d.assessed,
          reason:'Prior sessions · '+(d.forecast?.action||'insufficient evidence')};
        d.allow=decision.allow;
        record(d);
        if(d.branch)branch(p.src,d);
      }
      if(!Array.isArray(events)){invalid('eventBatch');events=[];}
      if(!Array.isArray(external)){invalid('newsBatch');external=[];}
      if(active&&hours)for(const e of events){
        const book=e?.book,leg=e?.leg;
        if(!sources.includes(book)||!rights.includes(leg?.rr)||!count(leg?.strike)||leg.strike%50!==0||
           leg.expiry!==s.w0||leg.key!==contract(s.w0,leg.strike,leg.rr)){
          invalid('malformedBook');coverage.missingBook++;continue;
        }
        if(branchSignals?.has(book)){refuse('duplicateBook');continue;}
        const h=read().get(band(leg.rr,leg.strike));
        if(!quote(h)){coverage.missingBook++;refuse('sourceQuote');continue;}
        const d=proposal(book,book,leg,h,[],current(h).x);d.eligible=true;
        record(d);branch(book,d);
      }
      const gate=!active?'inactive':!hours?'hours':!flat?'busy':!updated?'staleFutures':null;
      coverage.external.seen+=external.length;
      if(gate)for(const _ of external)refusedNews(gate);
      if(sample||!gate&&external.length){
        if(!gate)coverage.quiet++;
        let legs;
        function add(h,tag,view,news=false){
          const code=band(h.rr,h.strike),reason=(h.ask-h.bid)>.02*h.ask?'spread':
            news&&!(view.x.flow>0)?'flow':null;
          if(reason){if(news)refusedNews(reason);refuse(reason);return;}
          legs??=new Map();
          if(!legs.has(code))legs.set(code,{h,tags:[],view,news:0});
          const z=legs.get(code);
          if(z.tags.includes(tag)){if(news)refusedNews('duplicate');return;}
          z.tags.push(tag);
          increment(coverage.tags,tag);
          if(news)z.news++;
        }
        if(!gate)for(const e of external){
          if(!externalTypes.includes(e?.family)||!rights.includes(e?.rr)||!count(e.strike)||e.strike%50!==0||
             (e.family==='failedLow'&&e.rr!=='CE')||(e.family==='failedHigh'&&e.rr!=='PE')||e.signal!==t){
            invalid('malformedNews');refusedNews('invalid');continue;
          }
          const h=read().get(band(e.rr,e.strike));
          if(!quote(h)){refusedNews('quote');continue;}
          if(h.id!==e.instrument){refusedNews('token');continue;}
          add(h,e.family,current(h),true);
        }
        if(sample)for(const {rr,dir,distance,name} of slots){
          const code=band(rr,k-distance),h=k&&read().get(code);
          const slot=coverage.bySlot[name]??={samples:0,misses:0};
          if(!quote(h)){coverage.unavailable++;slot.misses++;refuse(k?'optionQuote':'spot');continue;}
          const view=current(h,code);
          path.at(-1).legs[code]=view.x;
          coverage.samples++;slot.samples++;
          if(gate)continue;
          if(!view.b){refuse('baseline');continue;}
          const tags=patterns(view.x,view.b,dir,refuse);
          if(!tags.length)refuse('noSetup');
          for(const tag of tags)add(h,tag,view);
        }
        // The first observation has no baseline. Keep its full sample
        // and refusal counts, but only rank actual local or news tags.
        if(legs)rank(legs);
      }
      function rank(legs){
        const candidates=[];
        function decline(z,why){
          refuse(why);
          for(let i=0;i<z.news;i++)refusedNews(why);
        }
        for(const z of legs.values()){
          const h=z.h,lower=tag=>choose(plan,tag,market(),h.rr,s.w0===day)?.lower??0;
          const tags=z.tags.sort((a,b)=>lower(b)-lower(a));
          const d=proposal('idle',tags[0],h,h,tags,z.view.x);
          d.baseline=z.view.b;
          if(t-(last.get(d.expiry+'/'+d.rr)??-Infinity)<180){decline(z,'cooldown');continue;}
          candidates.push({z,d,spread:(h.ask-h.bid)/h.ask,distance:validSpot?Math.abs(h.strike-s.spot):0});
        }
        candidates.sort((a,b)=>(b.d.forecast?.lower??0)-(a.d.forecast?.lower??0)||
          a.spread-b.spread||a.distance-b.distance);
        // No multiplier for correlated strikes. Pick one per direction,
        // trace all displaced news, and keep opposing explanations paired.
        const winners=[];
        for(const c of candidates){
          if(winners.some(w=>w.d.rr===c.d.rr))decline(c.z,'lowerRank');
          else winners.push(c);
        }
        const conflict=winners.length>1;
        if(conflict)coverage.conflicts++;
        const blocked=conflict?'conflict':winners[0]?.d.forecast?.action==='avoid'?'veto':null;
        // Bound *diagnostic* probes of unchanged refusals. This never
        // suppresses re-evaluation or spends the eligible cooldown.
        const study=blocked&&blocked+'/'+winners.map(w=>w.d.key+'/'+w.d.family).sort().join('/');
        const emitRefusal=study&&t-(lastStudy.get(study)??-Infinity)>=180;
        if(emitRefusal)lastStudy.set(study,t);
        for(const {d,z} of winners){
          if(blocked){
            decline(z,blocked);
            if(!emitRefusal)continue;
          }else{
            d.eligible=true;last.set(d.expiry+'/'+d.rr,t);coverage.external.accepted+=z.news;
          }
          d.conflict=conflict;
          if(d.eligible)(idle??=[]).push(d);
          record(d);
        }
      }
      const main=suite.step(s,f,{signals:idle,terminal,sequenceBreak:gap,heroes,decision});
      rows.push(...main.rows);
      if(branchSignals)for(const book of branchSignals.keys())if(!branches.has(book))addBranch(book);
      const results=terminal?{}:null;
      for(const [book,b] of branches){
        const signals=branchSignals?.get(book);
        if(!terminal&&!b.busy&&!signals)continue;
        const {rows:changes,x}=b.suite.step(s,f,{signals,terminal,sequenceBreak:gap&&b.busy,heroes});
        rows.push(...changes);b.busy=b.stats.some(a=>!a.invalid&&(a.holding||a.pending));
        if(terminal)results[book]=x;
      }
      if(terminal)emit('finish',{accounts:main.x,branches:results,breaks,first,publications:n,coverage});
      return rows;
    }
    return {step,checkpoint,restore};
  }
  root.ApexLearning254=Object.freeze({create,patterns,choose,policy,regime});
})(window);
