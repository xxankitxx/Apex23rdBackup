// Forward observations only. Runs in the detached evidence process, never the engine.
// Three nested comparisons share one market clock and one opportunity identifier.
((root)=>{
  'use strict';
  const num=Number.isFinite,pos=n=>num(n)&&n>0,round=n=>Math.round(n*100)/100;
  const fresh=(age,max=3)=>num(age)&&age>=0&&age<=max;
  const side=p=>p.rr==='CE'?1:-1, key=p=>p.strike+'|'+p.rr;
  const midpoint=b=>{const m=b.length>>1;return b.length%2?b[m]:(b[m]+b[m-1])/2;};
  const ascending=(x,y)=>x-y;
  const validCutoff=value=>typeof value==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(value);
  const peerKeys=['BANKNIFTY|FUT','BANKNIFTY|SPOT','FINNIFTY|SPOT'];
  const modes=['expansion','continuation','protection'];
  function until(s){
    const first=s.conductor?.buys_until,second=s.voice?.buys_until;
    if(validCutoff(first))return first;
    if(validCutoff(second))return second;
    return s.champion==='conductor'&&s.conductor?.policy==='pair'?'14:45':null;
  }
  function context(s){
    const cutoff=until(s),c=s.conductor, v=s.voice, books=(Array.isArray(v?.books)?v.books:[]).slice(0,8)
      .map(b=>({book:b?.book,state:b?.state||'unknown',text:String(b?.text||'').slice(0,160)}));
    // Source text is descriptive. Never attribute a rejection to a silent book.
    const state=s.pos?'holding':s.pos_pending||c?.owner?'pending':s.blackout?.on||c?.inputs?.paused?'paused':
      !c?'unknown':cutoff&&s.now.slice(11,16)>=cutoff?'pair window ended':
      books.length&&books.every(b=>b.state==='done today')?'sources done':
      books.some(b=>b.state==='close to a signal')?'near trigger':books.length?'waiting':'flat · source unknown';
    return {state,books,until:cutoff,reason:String(c?.reason||'').slice(0,160),
      refusals:Number.isSafeInteger(c?.refused_n)?c.refused_n:null};
  }
  function healthy(s){
    return s.mode==='live'&&s.phase==='CTS'&&s.feed==='LIVE'&&!s.blackout?.on&&
      s.conductor&&!s.conductor.inputs?.paused&&num(s.health?.lag_s)&&fresh(Math.abs(s.health.lag_s),5);
  }
  function usable(s){
    return pos(s.fut_ltp)&&pos(s.fut_trade_stamp_s)&&fresh(s.published_s-s.fut_trade_stamp_s)&&
      fresh(s.fut_age)&&fresh(s.fut_trade_age_s);
  }
  function option(s,p,h){
    return h&&fresh(s.greek_age_s,2)&&fresh(h.age_s)&&pos(h.iv)&&pos(h.vega)&&
      num(h.delta)&&side(p)*h.delta>0&&Math.abs(h.delta)<=1&&num(h.gamma)&&h.gamma>=0&&
      num(h.theta)&&h.theta<=0&&pos(h.bid)&&num(h.ask)&&h.ask>=h.bid?h:null;
  }
  function sample(s,heroes,replacement){
    const t=s.published_s, a=root.ApexLevels?.source?.(s)?.a;
    const markets=a?.day===s.now.slice(0,10)&&a.expiry===s.w0&&a.generation===s.reconnects&&
      pos(a.made)&&fresh(t-a.made,3.5)?a.context?.markets:null;
    const peers={};
    let hasPeer=false,hasIV=false;
    for(const k of peerKeys){
      const v=markets?.[k];
      if(pos(v?.[0])&&pos(v[1])&&v[1]<=a.made&&fresh(t-v[1],5)){peers[k]=v[0];hasPeer=true;}
    }
    // A second sample can only replace the first when complete. Without
    // peers it cannot qualify, regardless of the option rows.
    if(replacement&&!hasPeer)return null;
    const iv={};
    // Use the same identity and duplicate checks as the execution ladder.
    // A mismatched expiry or duplicate token must not enter subsequent IV blocks.
    const frame=root.observerInputs;
    const band=frame?.state===s&&frame.heroes===heroes&&frame.heroActive;
    if(fresh(s.greek_age_s,2))for(const h of (band||heroes).values()){
      if(!h||!fresh(h.age_s)||!pos(h.iv))continue;
      iv[key(h)]=h.iv;hasIV=true;
    }
    return {t,f:s.fut_ltp,hi:s.fut_ltp,lo:s.fut_ltp,peers,iv,
      incomplete:!hasPeer||!hasIV};
  }
  function evidence(frame,s,p){
    const a=[frame?.current,frame?.other,frame?.candidates?.get?.(p.key)]
      .find(a=>a?.side===p.rr&&a.at===s.published_s&&a.strike===p.strike);
    const read=id=>{
      const r=a?.rows?.find(r=>r?.id===id);
      return r&&pos(r.quality)&&r.quality<=1&&num(r.value)&&Math.abs(r.value)<=100?round(r.value*r.quality):null;
    };
    return {stocks:read('stocks'),flow:read('flow'),structure:read('structure')};
  }
  function create(settings){
    const api=root.ApexResearch;
    // Only identical queries on this exact publication share a read. Independent
    // cash balances, held sizes and confirmation clocks must never share fills.
    const quotes=new Map(), checks=new Map();
    let heroRows,observation,publication;
    const heroes=s=>heroRows??=root.ApexFlows.heroRows(s);
    const current=(s,replacement=false)=>observation??=sample(s,heroes(s),replacement);
    function quote(s,p,after,cash){
      const id=[p.key,p.qty,after,cash].join('/');
      if(!quotes.has(id))quotes.set(id,api.shadowQuote(s,p,after,cash));
      return quotes.get(id);
    }
    let x,history,events,marks,due,stream,op,frame,regime,minute,active,lastGood,healthyBefore;
    function emit(kind,detail){events.push({day:x.day,at:x.at,v:1,kind,...detail});}
    function reset(day,old){
      x={day,at:0,seen:0,breaks:0,interruptions:0,latest:null,warning:'',ready:false};
      if(old?.day===day){
        x.seen=old.seen;x.breaks=old.breaks;x.latest=old.latest;x.interruptions=old.interruptions+1;
        x.warning='Restart · history warming again, earlier open observations incomplete';
      }
      events=[];marks=[];due=Infinity;history=[];op=frame=stream=minute=null;regime=0;active=healthyBefore=false;lastGood=0;
      if(old?.day===day&&old.ended)x=old;
    }
    function prior(t){
      // Samples are strictly ordered. Find the last observation at or before
      // the cutoff without walking up to 345 seconds for every scenario.
      let left=0,right=history.length;
      while(left<right){
        const mid=(left+right)>>>1;
        if(history[mid].t<=t)left=mid+1;else right=mid;
      }
      const a=history[left-1];
      return a&&t-a.t<=4.5?a:null;
    }
    // Frozen contract and quantity. This is an immediate ask versus a future
    // executable bid, including both charges. It is never booked as a fill.
    function mark(s,interrupt){
      if(!marks.length||!interrupt&&x.at<due)return;
      // Most publications occur between scheduled marks. Only compact the
      // pending array when a mark is due or a stream interruption cancels it.
      let kept=0;
      due=Infinity;
      for(const m of marks){
        const lag=x.at-m.due;
        if(!interrupt&&lag<0){marks[kept++]=m;due=Math.min(due,m.due);continue;}
        const q=!interrupt&&lag<=3&&s.lot_size===m.lot&&s.slice_limit===m.slice&&
          api.shadowQuote(s,m.leg,m.due-.0001,0);
        const net=pos(q?.price)&&q.qty===m.leg.qty&&q.quoteAt>=m.due&&q.depthAt>=m.due?
          round((q.price-m.entry)*q.qty-m.fee-api.fees(q.qty,q.qty*q.price,false,m.slice)):null;
        if(!interrupt&&net===null&&lag<3){marks[kept++]=m;due=Math.min(due,m.due);continue;}
        emit('mark',{signal:m.signal,horizon:m.horizon,net,bid:net===null?null:q.price,
          key:m.leg.key,qty:m.leg.qty,reason:interrupt||(!num(net)?'Fresh full bid missing':'')});
      }
      marks.length=kept;
    }
    function economics(s,p,cash,after=null){
      const h=option(s,p,heroes(s).get(p.strike+p.rr)), t=s.published_s;
      const q=quote(s,p,after,cash);
      if(!pos(q?.price))return {why:q?.why||'No full-size ask'};
      const entry={ask:q.price,qty:q.qty,buyFee:round(api.fees(q.qty,q.qty*q.price,true,s.slice_limit))};
      const b=quote(s,{...p,qty:q.qty},after,cash);
      if(!pos(b?.price)||b.qty!==q.qty||b.price>q.price)return {...entry,why:'No consistent full-size bid'};
      if(!h)return {...entry,why:'Greeks missing, stale or invalid'};
      const k=key(p),d=side(p),moves=[], a=prior(t-30), b60=prior(t-60);
      if(!a||!b60)return {...entry,why:'No recent path'};
      // Up to ten completed, non-overlapping, same-strike blocks, ending
      // before the current impulse. Preserve the covariance of price and IV.
      let end=a;
      for(let i=2;i<=11;i++){
        const start=prior(t-30*i);
        if(!start)break;
        if(pos(end.iv[k])&&pos(start.iv[k]))moves.push([end.f-start.f,end.iv[k]-start.iv[k]]);
        end=start;
      }
      if(moves.length<4)return {...entry,why:'Need four same-contract price and IV changes'};
      // Sort only fresh projection arrays. The paired price/IV moves stay ordered.
      const center=midpoint(moves.map(z=>z[0]).sort(ascending)), cap=midpoint(moves.map(z=>Math.abs(z[0])).sort(ascending));
      const drift=d*Math.min(cap,Math.max(0,d*(s.fut_ltp-a.f)),Math.max(0,d*(s.fut_ltp-b60.f)/2));
      // Stress a minute with one capped 30s impulse plus sqrt(2) innovations.
      // This is a scenario range. No probability or fitted confidence is implied.
      const value=(dx,iv)=>{
        const px=Math.max(0,b.price+api.move(h,dx,1,Math.max(-h.iv,iv)));
        return (px-q.price)*q.qty-entry.buyFee-api.fees(q.qty,px*q.qty,false,s.slice_limit);
      };
      const pnl=moves.map(([df,iv])=>value(drift+Math.SQRT2*(df-center),Math.SQRT2*iv)).sort(ascending);
      if(!pnl.every(num))return {...entry,why:'Invalid premium estimate'};
      const mid=round(midpoint(pnl)), neutral=round(value(drift,0));
      const range={...entry,bid:b.price,blocks:moves.length,drift:round(drift),low:round(pnl[0]),mid,
        high:round(pnl.at(-1)),stableIV:neutral,delta:h.delta,gamma:h.gamma,theta:h.theta,vega:h.vega,iv:h.iv};
      return {...range,why:mid<=0?'Median scenario fails costs':neutral<=0?'Requires IV expansion to cover costs':''};
    }
    function assess(s,p,cash,after){
      const identity=[p.key,cash,after].join('/');
      if(checks.has(identity))return checks.get(identity);
      const econ=economics(s,p,cash,after), d=side(p),t=s.published_s;
      const a=prior(t-30),b=prior(t-60),c=prior(t-180),now=current(s);
      const m=a?Object.keys(now.peers).find(k=>pos(a.peers[k])):null;
      const peer=m?round(d*(now.peers[m]-a.peers[m])):null;
      const factors=evidence(frame,s,p);
      const recent=a?round(d*(s.fut_ltp-a.f)):null,previous=a&&b?round(d*(a.f-b.f)):null;
      const long=c?round(d*(s.fut_ltp-c.f)):null;
      const reason=!(long>0&&previous>0&&recent>0)?'Recovery or reversal, no sustained trend':
        factors.stocks===null||peer===null?'Missing stock or sister-index confirmation':
        !(factors.stocks>0&&peer>0)?'Stock basket and sister index do not agree':
        factors.flow===null?'Fresh flow unavailable':factors.flow<=0?'Queue does not support continuation':
        factors.structure!==null&&factors.structure<0?'Opposing structure':'';
      const decision={econ,confirm:{...factors,recent,previous,long,peer,market:m||null,reason}};
      checks.set(identity,decision);
      return decision;
    }
    function flush(){
      if(minute){emit('interval',minute);minute=null;}
    }
    function advance(s,f,terminal){
      quotes.clear();checks.clear();heroRows=observation=null;
      publication=s;
      const t=s.published_s;
      if(!x||t<=x.at||x.disabled||x.ended)return;
      const gen=`${s.w0??''}/${s.reconnects??''}/${s.blackout?.gaps_today??''}`;
      const ok=!terminal&&healthy(s);
      const good=ok&&usable(s)&&(gen!==stream||!x.lastStamp||s.fut_trade_stamp_s>=x.lastStamp);
      const gap=x.at&&(t-x.at>4.5||stream!==gen||healthyBefore!==ok||lastGood&&t-lastGood>4.5);
      frame=f;op=null;x.at=t;x.seen++;stream=gen;active=good;healthyBefore=ok;
      const live=context(s),state=terminal?'closed':live.state;
      const signature=live.books.map(b=>b.state).join('/');
      if(!minute||gap||minute.state!==state||minute.minute!==Math.floor(t/60)||
          minute.last.refusals!==live.refusals||minute.signature!==signature){
        flush();minute={minute:Math.floor(t/60),state,first:t,count:0,valid:0,ready:0,gapBefore:!!gap,
          signature};
      }
      minute.count++;minute.last=live;minute.lastAt=t;x.live=live;
      if(!ok||gap){
        if(gap&&!terminal)x.interruptions++;
        history=[];regime=0;x.ready=false;lastGood=0;x.lastStamp=null;
      }
      mark(s,terminal?'Session ended':gap||!ok?'Observation interrupted':'');
      x.pendingMarks=marks.length;
      if(terminal){flush();x.ended=true;emit('end',{seen:x.seen,breaks:x.breaks});return;}
      x.awaitingPrice=!good;
      if(!good)return;
      minute.valid++;
      lastGood=t;x.lastStamp=s.fut_trade_stamp_s;
      const old=prior(t-60),warm=prior(t-180),prev=history.at(-1);
      const price=s.fut_ltp;
      // Sample the slower IV path once per second but include every verified
      // publication in the range. Never compare the new print to itself.
      let hi=old?.hi,lo=old?.lo;
      if(warm&&old)for(let i=history.length-1;i>=0&&history[i].t>old.t;i--){
        hi=Math.max(hi,history[i].hi);lo=Math.min(lo,history[i].lo);
      }
      if(prev&&Math.floor(prev.t)===Math.floor(t)){
        prev.hi=Math.max(prev.hi,price);prev.lo=Math.min(prev.lo,price);
        // An empty first packet must not erase an entire second of history.
        // Only replace it with a complete, coherent sample at the later
        // publication time. Keep all actual highs/lows, never backdate IV.
        if(prev.incomplete){
          const next=current(s,true);
          if(next&&!next.incomplete){
            next.hi=prev.hi;next.lo=prev.lo;history[history.length-1]=next;
          }
        }
      }else history.push(current(s));
      while(history.length&&t-history[0].t>345)history.shift();
      x.ready=!!warm;
      if(!old||!warm)return;
      minute.ready++;
      const d=price>hi?1:price<lo?-1:0;
      // One event per excursion. A return through the broken level re-arms it.
      if(regime&&(price-x.boundary)*regime<=0)regime=0;
      if(!d||d===regime)return;
      // The futures excursion is real, but no option opportunity can be
      // identified yet. A later fresh breakout must still be able to arm.
      if(!Number.isSafeInteger(s.atm)||s.atm<=0||s.atm%50||
         typeof s.w0!=='string'||!/^\d{4}-\d\d-\d\d$/.test(s.w0)||s.w0<x.day)return;
      regime=d;x.boundary=d>0?hi:lo;
      const p={signal:t,at:t,strike:s.atm,expiry:s.w0,rr:d>0?'CE':'PE',fut:s.fut_ltp,boundary:x.boundary};
      p.key='NIFTY|OPT|'+s.w0+'|'+p.strike+'|'+p.rr;
      const result=assess(s,p,settings.start,null);
      op={...p,...result,lot:s.lot_size,slice:s.slice_limit};x.latest=op;x.breaks++;
      emit('break',{candidate:op,live});
      if(pos(result.econ.ask)){
        due=Math.min(due,t+60);
        for(const horizon of [60,180])marks.push({signal:t,horizon,due:t+horizon,
          leg:{...p,qty:result.econ.qty},entry:result.econ.ask,fee:result.econ.buyFee,
          lot:s.lot_size,slice:s.slice_limit});
      }
      x.pendingMarks=marks.length;
    }
    function guard(s,p){
      return x?.at!==s.published_s||x.disabled||!active||!x.ready?'Observer warming or interrupted':
        s.pos||s.pos_pending||s.conductor?.owner?'Live account occupied':
        p&&side(p)*(s.fut_ltp-p.boundary)<=0?'Break reversed':'';
    }
    function strategy(name){
      if(!modes.includes(name))throw Error('Unknown paper comparison');
      function check(s,p,cash,after){
        const result=assess(s,p,cash,after);
        return {...result,why:result.econ.why||(name==='expansion'?'':result.confirm.reason)};
      }
      function protect(s,p,net){
        if(name!=='protection'||!active||x.disabled||x.at!==s.published_s||!x.ready||!(p.peak>0))return '';
        const a=prior(x.at-15);
        if(!a||a.t<p.t_in)return '';
        const fade=side(p)*(a.f-s.fut_ltp);
        const {flow,stocks}=evidence(frame,s,p);
        const arrow=side(p)*(s.fut_ltp-p.fut);
        // Independent evidence of deterioration. No cliff at a fixed return.
        const weak=fade>0&&(arrow<=0||num(flow)&&flow<0||num(stocks)&&stocks<0);
        const retained=weak ? .65 : .35;
        p.protection={floor:round(p.peak*retained),weak,fade:round(fade),flow,stocks,at:x.at};
        return weak&&net<=p.protection.floor?'Fading move · protect net peak':
          fade>0&&net<=p.protection.floor?'Futures reversed · net giveback':'';
      }
      return {name,guard,check,protect,until,quote,candidate:()=>op};
    }
    function fail(){if(x){x.disabled=true;x.warning='Experiment unavailable · evidence incomplete';}events=[];}
    // Read-only, after all books have consumed this exact publication.
    // Do not build a map just to answer this optional diagnostic.
    const publishedRows=s=>s===publication&&x?.at===s.published_s&&!x.disabled?heroRows:null;
    return {reset,advance,strategy,fail,publishedRows,snapshot:()=>x,events:()=>events,logged:()=>{events=[];}};
  }
  root.ApexPremiumLab=Object.freeze({create,modes});
})(window);
