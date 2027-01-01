// Prospective evidence only. No engine hooks and no portfolio made from overlapping probes.
((root)=>{
  'use strict';
  const num=Number.isFinite,positive=x=>num(x)&&x>0,units=x=>Number.isSafeInteger(x)&&x>0;
  const round=x=>Math.round((x+Number.EPSILON)*100)/100;
  function median(values){
    const v=values.slice().sort((a,b)=>a-b),i=v.length>>1;
    return v.length%2?v[i]:(v[i-1]+v[i])/2;
  }
  const isFresh=(t,u)=>num(u)&&u<=t&&t-u<=3;
  const valid=(s,h)=>h&&positive(h.iv)&&positive(h.bid)&&h.ask>=h.bid&&num(h.ask)&&
    num(h.age_s)&&h.age_s>=0&&h.age_s<=3&&num(s.greek_age_s)&&s.greek_age_s>=0&&s.greek_age_s<=2;
  // One point per second, at its real publication time. Hold only near-ATM
  // singles, never retain the entire chain or the engine state.
  function remember(s,rows){
    const book={};
    for(const [k,h] of rows){
      if(valid(s,h))book[k]=[h.bid,h.iv];
    }
    return {t:s.published_s,f:s.fut_ltp,book};
  }
  function prior(history,t){
    let lo=0,hi=history.length;
    while(lo<hi){
      const mid=(lo+hi)>>>1;
      if(history[mid].t<=t)lo=mid+1;else hi=mid;
    }
    const a=history[lo-1];
    return a&&t-a.t<=4.5?a:null;
  }
  function forecast(s,history,leg,buy,bid,fee,heroes){
    const api=root.ApexResearch,t=s.published_s,code=leg.strike+leg.rr,d=leg.rr==='CE'?1:-1;
    const h=(heroes??root.ApexFlows.heroRows(s)).get(code), n=buy.qty;
    if(!positive(bid?.price)||bid.qty!==n||bid.price>buy.price)return {why:'No full bid at entry'};
    const net=price=>round((price-buy.price)*n-fee-api.fees(n,price*n,false,s.slice_limit));
    const flat=net(bid.price);
    if(!valid(s,h)||!(h.delta*d>0&&Math.abs(h.delta)<=1&&num(h.gamma)&&h.gamma>=0&&positive(h.vega)&&
        num(h.theta)&&h.theta<=0))return {flat,why:'Same-contract Greeks unavailable'};
    // Fees are affine in sale value for a fixed quantity and slice count.
    const fixed=api.fees(n,0,false,s.slice_limit), rate=api.fees(n,1,false,s.slice_limit)-fixed;
    const even=(buy.price*n+fee+fixed)/(n*(1-rate));
    const need=api.required(h,even-bid.price,1,0);
    const basics={flat,bid:bid.price,even:Math.ceil(even*100)/100,need};
    // Disjoint 60s changes ending before the latest 30s impulse. Always
    // keep observed futures and IV changes together. No invented IV history.
    const recent=prior(history,t-30), priorMinute=prior(history,t-60), blocks=[];
    let end=recent;
    for(let i=0;i<10&&end;i++){
      const start=prior(history,end.t-60);
      const a=start?.book[code],b=end.book[code];
      if(a&&b)blocks.push([end.f-start.f,b[1]-a[1],b[0]-a[0]]);
      end=start;
    }
    if(blocks.length<4||!priorMinute)return {...basics,blocks:blocks.length,why:'Collecting same-strike minutes'};
    const cap=median(blocks.map(b=>Math.abs(b[0]))),center=median(blocks.map(b=>b[0]));
    const speed=(s.fut_ltp-recent.f)+(s.fut_ltp-priorMinute.f)/2;
    const drift=Math.max(-cap,Math.min(cap,speed));
    const scenarios=blocks.map(([move,vol,change])=>{
      // Reprice the current option for a capped shift in trend. Half the
      // same-strike model residual corrects for past local approximation error.
      const iv=Math.max(-h.iv,vol);
      const predicted=api.move(h,move-center+drift,1,iv);
      const residual=change-api.move(h,move,1,iv);
      return net(Math.max(0,bid.price+predicted+residual*.5));
    });
    if(!scenarios.every(num))return {...basics,why:'Invalid local repricing'};
    const expected=round(median(scenarios)), stable=net(Math.max(0,bid.price+api.move(h,drift,1,0)));
    return {...basics,why:'',blocks:blocks.length,drift:round(drift),expected,stable,
      low:Math.min(...scenarios),high:Math.max(...scenarios),positive:expected>0&&stable>0,
      inputs:{blocks,fut:s.fut_ltp,f30:recent.f,f60:priorMinute.f,
        delta:h.delta,gamma:h.gamma,theta:h.theta,vega:h.vega,iv:h.iv}};
  }
  function eligible(s,settings){
    const hh=s.now.slice(11,16), until=[s.conductor?.buys_until,s.voice?.buys_until].find(x=>
      typeof x==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(x))||
      (s.champion==='conductor'&&s.conductor?.policy==='pair'?'14:45':null);
    return !s.pos&&!s.pos_pending&&!s.conductor.owner&&!!until&&hh>=settings.entry&&hh<until&&
      (s.w0!==s.now.slice(0,10)||hh<settings.zeroEnd);
  }
  function create(settings){
    const api=root.ApexResearch;
    let detector,execution,history,open,nextDue,latest,gen,lastStamp;
    function clear(){
      detector=root.ApexDiscovery234.create(settings);
      execution=root.ApexExecution234.create(settings);
      history=[];open=[];nextDue=Infinity;latest=new Map();gen=null;lastStamp=0;
    }
    clear();
    const x={v:1,at:0,publications:0,interruptions:0,pauses:0,opportunities:0,duplicates:0,quoted:0,missed:0,
      missing:0,marked:0,positive:0,projected:0,entryPairs:0,exitPairs:0,limitPairs:0};
    function step(s,frame,accounts,terminal,breakout,sequenceBreak=false,heroes=null){
      const t=s.published_s,day=s.now.slice(0,10),rows=[];
      if(!(t>x.at)||x.ended)return {rows,x};
      const stream=[day,s.w0,s.reconnects,s.blackout?.gaps_today,s.lot_size,s.slice_limit].join('|');
      const changed=gen!==null&&(gen!==stream||t-x.at>4.5||sequenceBreak);
      const ok=s.mode==='live'&&s.phase==='CTS'&&s.feed==='LIVE'&&!s.blackout?.on&&s.conductor&&
        !s.conductor.inputs?.paused&&num(s.health?.lag_s)&&Math.abs(s.health.lag_s)<=5&&
        units(s.lot_size)&&units(s.slice_limit);
      // A late or misdated futures print pauses new signals and the forecast history. It says nothing
      // about the option's own bid, so results already waiting are still read: their quote and depth
      // are checked for age by themselves (docs/249 section 4, 1 Jan 2027).
      const futures=positive(s.fut_ltp)&&isFresh(t,s.fut_trade_stamp_s)&&
        [s.fut_age,s.fut_trade_age_s].every(v=>num(v)&&v>=0&&v<=3)&&
        (changed||s.fut_trade_stamp_s>=lastStamp);
      x.at=t;x.day=day;x.publications++;
      function pair(ev){
        if(ev.kind==='execution_pair'&&ev.state==='matched')x.entryPairs++;
        if(ev.kind==='limit_pair'&&ev.state==='matched')x.limitPairs++;
        if(ev.kind==='exit_pair'&&ev.state==='matched')x.exitPairs++;
        rows.push(ev);
      }
      function miss(u,why){
        if(!u.buy){x.missed++;rows.push({kind:'miss',id:u.id,why});if(x.last?.id===u.id)x.last.miss=why;}
        else for(const h of u.horizons){x.missing++;rows.push({kind:'outcome',id:u.id,h,net:null,why});}
      }
      if(terminal||!ok||changed){
        const reason=terminal?'Closed':changed?'Continuity break':'Market data unavailable';
        if(gen!==null){
          for(const u of open)miss(u,reason);
          for(const ev of execution.step(s,frame,accounts,true).events)pair(ev);
          if(!terminal){x.interruptions++;rows.push({kind:'reset',why:reason});}
          clear();
        }
        x.status=reason;x.oi='';x.active=0;
        if(terminal){x.ended=true;return {rows,x};}
        if(!ok)return {rows,x};
      }
      gen=stream;
      if(futures)lastStamp=s.fut_trade_stamp_s;else x.pauses++;
      if(futures&&(!history.length||Math.floor(history.at(-1).t)!==Math.floor(t))){
        heroes??=root.ApexFlows.heroRows(s);
        history.push(remember(s,heroes));
        if(history.length>690)history.shift();
      }
      const d=futures?detector.step(s,frame,heroes):{candidates:[],status:'Waiting for a fresh futures price'}, comparisons=execution.step(s,frame,accounts,false);
      for(const ev of comparisons.events)pair(ev);
      const allowed=eligible(s,settings);
      x.active=comparisons.active;
      x.status=allowed?d.status:s.pos||s.pos_pending||s.conductor.owner?'Pair has priority':'Outside pair buying hours';
      // An observation can overlap other observations. It is never a cash ledger.
      if(t>=nextDue||s.pos||s.pos_pending||s.conductor.owner){
        let kept=0;
        nextDue=Infinity;
        for(const u of open){
          if(!u.buy){
            if(!allowed||t-u.signal>5){miss(u,!allowed?'Pair unavailable':'No later full ask');continue;}
            const q=futures&&api.shadowQuote(s,u.leg,u.signal,settings.start);
            if(positive(q?.price)){
              u.buy=q;u.t=t;u.horizons=[60,180];u.fee=round(api.fees(q.qty,q.qty*q.price,true,s.slice_limit));
              const bid=api.shadowQuote(s,{...u.leg,qty:q.qty},u.signal,0);
              const model=forecast(s,history,u.leg,q,bid,u.fee,heroes);
              rows.push({kind:'entry',id:u.id,key:u.leg.key,price:q.price,qty:q.qty,quoteAt:q.quoteAt,depthAt:q.depthAt,fee:u.fee,model});
              if(num(model.expected))x.projected++;
              x.quoted++;
              const {inputs,...summary}=model;
              if(x.last?.id===u.id)x.last={...x.last,entry:q.price,qty:q.qty,model:summary};
            }
          }
          if(u.buy){
            if(s.pos||s.pos_pending||s.conductor.owner)u.overlap=true;
            while(u.horizons.length&&t>=u.t+u.horizons[0]){
              const h=u.horizons[0],due=u.t+h;
              const q=t-due<=3&&api.shadowQuote(s,{...u.leg,qty:u.buy.qty},due,0);
              if(!positive(q?.price)&&t-due<3)break;
              u.horizons.shift();
              if(positive(q?.price)&&q.qty===u.buy.qty){
                const net=round((q.price-u.buy.price)*q.qty-u.fee-api.fees(q.qty,q.qty*q.price,false,s.slice_limit));
                rows.push({kind:'outcome',id:u.id,h,net,price:q.price,quoteAt:q.quoteAt,depthAt:q.depthAt,
                  overlap:!!u.overlap,qty:q.qty,key:u.leg.key});
                if(h===60){x.marked++;if(net>0)x.positive++;}
              }else {x.missing++;rows.push({kind:'outcome',id:u.id,h,net:null,why:'No later full bid'});}
            }
            if(!u.horizons.length)continue;
          }
          open[kept++]=u;nextDue=Math.min(nextDue,u.buy?u.t+u.horizons[0]:t);
        }
        open.length=kept;
      }
      if(allowed&&futures){
        const leg=d.candidates[0];
        const br=breakout?.signal===t?breakout:null;
        if(leg&&br&&leg.rr!==br.rr){
          x.status='Conflicting range and breakout evidence';
          rows.push({kind:'conflict'});
        }else if(leg||br){
          const signal=leg||{rr:br.rr,strike:br.strike,kind:'breakout',why:br.econ.why||br.confirm.reason||'Both breakout tests passed'};
          const contract={rr:signal.rr,strike:signal.strike,expiry:s.w0};
          contract.key=['NIFTY','OPT',s.w0,signal.strike,signal.rr].join('|');
          // One opportunity per contract in a minute, including overlaps of
          // the new patterns and the existing breakout. Count suppressed repeats.
          const prev=latest.get(contract.key);
          if(prev&&t-prev<60)x.duplicates++;
          else if(open.length>=32){
            rows.push({kind:'capacity'});x.interruptions++;
          }else{
            for(const [k,at] of latest)if(t-at>=60)latest.delete(k);
            latest.set(contract.key,t);
            const id=String(t)+'/'+contract.key;
            rows.push({kind:'signal',id,key:contract.key,pattern:signal.kind,source:signal,withBreak:!!br,
              signal:t,fut:s.fut_ltp,lot:s.lot_size,slice:s.slice_limit,cash:settings.start});
            open.push({id,leg:contract,signal:t});
            x.opportunities++;nextDue=t;
            x.last={id,signal:t,pattern:signal.kind,...contract,why:signal.why};
          }
        }
      }
      x.oi=d.oi||'';return {rows,x};
    }
    return {step};
  }
  root.ApexForward234=Object.freeze({create,forecast});
})(window);
