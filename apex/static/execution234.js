// Two prospective, paired diagnostics. No portfolio, routing or modification of
// source books. A triggered alternative is evaluated on a later publication.
// Costs and depth come from the same all-in sweep as the detached paper books.
((root)=>{
  'use strict';
  const books=['srPaper','srPaperWeighted','srLevel','srAgree','srTrap',
    'labExpansion','labContinuation','labProtection'];
  const finite=Number.isFinite,positive=x=>finite(x)&&x>0,units=x=>Number.isSafeInteger(x)&&x>0;
  const money=n=>Math.round((n+Number.EPSILON)*100)/100;
  const fresh=(stamp,t,after)=>positive(stamp)&&stamp>after+.00005&&stamp<=t&&t-stamp<=3;
  const receipt=(q,t,after)=>q&&!q.why&&positive(q.price)&&units(q.qty)&&
    fresh(q.quoteAt,t,after)&&fresh(q.depthAt,t,after);
  const same=(p,c)=>p&&p.key===c.key&&p.key==='NIFTY|OPT|'+p.expiry+'|'+p.strike+'|'+p.rr&&
    p.t_in===c.t_in&&(p.confirmation??p.trigger)===c.decision&&p.qty===c.qty&&p.entry===c.entry&&
    p.buyFee===c.buyFee&&p.lot===c.lot&&p.slice===c.slice&&p.buyQuote===c.buyQuote&&p.buyDepth===c.buyDepth;
  const side=p=>p.rr==='CE'?1:-1;
  const wait=1, life=5;
  function future(s){
    const t=s.published_s;
    return positive(s.fut_ltp)&&fresh(s.fut_trade_stamp_s,t,0)&&
      [s.fut_age,s.fut_trade_age_s].every(a=>finite(a)&&a>=0&&a<=3)?s.fut_ltp:null;
  }
  function flow(f,p,t){
    const a=[f?.current,f?.other,f?.candidates?.get?.(p.key)].find(r=>r?.at===t&&r.strike===p.strike&&
      r.side===p.rr&&(r.expiry==null||r.expiry===p.expiry)&&(r.key==null||r.key===p.key));
    const row=Array.isArray(a?.rows)&&a.rows.find(e=>e?.id==='flow');
    return row&&finite(row.value)&&Math.abs(row.value)<=100&&positive(row.quality)&&row.quality<=1?
      money(row.value*row.quality):null;
  }
  function create(settings){
    const api=root.ApexResearch,active=new Map(),cache=new Map();
    let last=0,stream='',ladders,futurePrice;
    // Validate the common print once per publication, including a null
    // result. Each book still enforces its own path and previous timestamp.
    function observedFuture(s){
      if(futurePrice===undefined)futurePrice=future(s);
      return futurePrice;
    }
    // Same input, clock, cash, size and contract only. Reset on every call.
    function quote(s,h,after,qty){
      const leg=h.leg,cash=qty===undefined?h.c.cash:0;
      const id=[leg.key,cash,qty,after].join('/');
      if(!cache.has(id)){
        const q=api.shadowQuote(s,qty===undefined?leg:{...leg,qty},after,cash,qty===undefined);
        cache.set(id,receipt(q,s.published_s,after)&&(qty===undefined||q.qty===qty)?q:null);
      }
      return cache.get(id);
    }
    function costs(entry,qty,buyFee,exit,slice){
      const charge=buyFee+api.fees(qty,qty*exit,false,slice);
      return {fees:money(charge),net:money(qty*(exit-entry)-charge)};
    }
    function original(c){
      return {altQty:c.qty,altEntry:c.entry,altBuyFee:c.buyFee,altIn:c.t_in,
        altBuyQuote:c.buyQuote,altBuyDepth:c.buyDepth,altDecision:c.decision};
    }
    function sale(c,buy,t,signal,q,verified){
      const {fees,net}=verified??costs(buy.altEntry,buy.altQty,buy.altBuyFee,q.price,c.slice);
      return {...buy,altNet:net,altExit:q.price,altFees:fees,altTrigger:signal,altOut:t,
        altSellQuote:q.quoteAt,altSellDepth:q.depthAt};
    }
    function open(s,book,a,events,heroes){
      const p=a.pos,t=s.published_s,decision=p.confirmation??p.trigger;
      if(p.t_in!==t||p.expiry!==s.w0||p.lot!==s.lot_size||p.slice!==s.slice_limit||
          !positive(a.cash)||!positive(decision)||decision>=t||
          p.key!=='NIFTY|OPT|'+p.expiry+'|'+p.strike+'|'+p.rr)return;
      const {key,strike,expiry,rr,t_in,qty,entry,buyFee,lot,slice,buyQuote,buyDepth}=p;
      const code=strike+rr,instrument=heroes.get(code)?.id;
      if(!Number.isSafeInteger(instrument)||instrument<0)return;
      const cash=a.cash,c={book,key,t_in,qty,entry,buyFee,lot,slice,cash,buyQuote,buyDepth,decision,instrument};
      const h={c,code,leg:{key,strike,expiry,rr},peak:null,mark:0,noise:0,checks:0,unavailable:0};
      // Recheck the control receipt against this publication, including maximum
      // fee-funded lots. Never start by adopting a trade already in progress.
      const q=quote(s,h,decision);
      if(!q||q.qty!==qty||q.price!==entry||q.quoteAt!==buyQuote||q.depthAt!==buyDepth||
          qty%lot||money(api.fees(qty,qty*entry,true,slice))!==buyFee||qty*entry+buyFee>cash+.00001)return;
      h.frictions=money(buyFee+api.fees(qty,qty*entry,false,slice)+qty*Math.max(0,entry-q.bid));
      h.cap={topBid:q.bid,cap:(entry+q.bid)/2};
      h.start=observedFuture(s);h.best=0;h.stamp=t;
      active.set(book,h);
      events.push({kind:'pair_open',...c,...h.cap,topAsk:q.ask,walk:money(qty*(entry-q.ask)),friction:h.frictions});
    }
    function allowed(s,h){
      const name=h.c.book,lab=name.startsWith('lab'),hh=s.now.slice(11,16);
      const cutoff=lab?[s.conductor?.buys_until,s.voice?.buys_until].find(
        v=>typeof v==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(v))??
          (s.champion==='conductor'&&s.conductor?.policy==='pair'?'14:45':null):
        name.startsWith('srPaper')?'15:00':settings.flat;
      return cutoff&&hh>=settings.entry&&hh<cutoff&&(s.w0!==s.now.slice(0,10)||hh<settings.zeroEnd)&&
        !(lab&&(s.pos||s.pos_pending||s.conductor?.owner));
    }
    function delayed(s,h,a,events){
      if(h.limit||h.limitMiss)return;
      const c=h.c,t=s.published_s,decision=c.t_in+wait;
      // Fixed delay, then the first sufficiently funded book. Take worse prices
      // as well as better ones. No scan for a favourable low after entry.
      const reason=a.pending?.action==='sell'?'Control already selling':
        !allowed(s,h)?'Source entry window or priority changed':
        t>decision+life?(h.delayed?'Price cap not met before deadline':'No fresh all-in ask before deadline'):'';
      if(reason){
        if(!h.delayed){h.miss=reason;events.push({kind:'execution_miss',...c,reason});}
        h.limitMiss=reason;
        events.push({kind:'limit_miss',...c,...h.cap,reason});return;
      }
      if(t<=decision)return;
      if(h.delayed){
        // The blind trial is already filled. When even the first visible ask
        // is too costly for the cap, avoid another full chain validation.
        // This can only reject. A pass still needs the normal funded sweep.
        ladders??=root.ApexLevels?.source?.(s)?.a?.context?.depth||{};
        const first=ladders[h.leg.strike+'|'+h.leg.rr]?.asks?.[0]?.[0];
        if(!positive(first)||first>h.cap.cap)return;
      }
      const q=quote(s,h,decision);
      if(!q)return;
      const fee=money(api.fees(q.qty,q.qty*q.price,true,c.slice));
      if(q.qty%c.lot||q.qty*q.price+fee>c.cash+.00001)return;
      const fill={altQty:q.qty,altEntry:q.price,altBuyFee:fee,altIn:t,
        altBuyQuote:q.quoteAt,altBuyDepth:q.depthAt,altDecision:decision};
      const costs={topAsk:q.ask,walk:money((q.price-q.ask)*q.qty)};
      if(!h.delayed){
        h.delayed=fill;
        events.push({kind:'execution_fill',...c,...fill,...costs});
      }
      // The second policy fixes a cap halfway from the original all-in ask
      // toward the original best bid. No invented resting fill. Require an
      // observable, immediately marketable ladder for the NEW all-in size.
      // Reject even a good average if one consumed level exceeds the cap.
      if(positive(q.worst)&&q.worst<=h.cap.cap&&q.price<c.entry&&
         q.price+fee/q.qty<c.entry+c.buyFee/c.qty){
        h.limit={...fill,worst:q.worst};
        events.push({kind:'limit_fill',...c,...h.limit,...h.cap,...costs});
      }
    }
    function fillProtection(s,h,events){
      if(!h.signal||h.early)return;
      const q=quote(s,h,h.signal,h.c.qty);
      if(!q)return;
      h.early=sale(h.c,original(h.c),s.published_s,h.signal,q);
      events.push({kind:'exit_fill',...h.c,...h.early});
    }
    function protect(s,f,h,a,events,futures){
      const t=s.published_s,p=a.pos,c=h.c;
      if(h.signal){fillProtection(s,h,events);return;}
      if(a.pending?.action==='sell')return;
      // A later endpoint is observable across a print outage. The first
      // crossing of a path-dependent floor is not. Keep any prior decision.
      const fut=futures?observedFuture(s):null;
      if(fut==null||s.fut_trade_stamp_s<h.stamp&&s.fut_trade_stamp_s>c.t_in){
        h.pathGap=true;h.unavailable++;return;
      }
      if(h.pathGap)return;
      // The book marks net at its entire position's post-fee bid. Ignore
      // repeated evidence. Confirm the quote independently at the trigger.
      if(s.fut_trade_stamp_s<=c.t_in||s.fut_trade_stamp_s<h.stamp||h.start==null){
        h.unavailable++;return;
      }
      h.stamp=s.fut_trade_stamp_s;
      const advance=side(h.leg)*(fut-h.start);
      h.best=Math.max(h.best,advance);
      if(!finite(p.net)||!fresh(p.markAt,t,c.t_in)){h.unavailable++;return;}
      if(p.markAt<=h.mark)return;
      h.mark=p.markAt;h.checks++;
      const net=p.net;
      if(h.peak==null||net>h.peak){h.peak=net;h.peakAt=t;}
      // Require a peak larger than estimated entry spread and round-trip
      // charges. Tighten as futures give back their favourable excursion,
      // tighten further with adverse flow, allow for PREVIOUS quote noise.
      // Coefficients are hypotheses, not estimates of trading performance.
      if(h.peak>h.frictions&&h.best>0&&advance<h.best&&h.stamp>c.t_in){
        const retrace=Math.min(1,(h.best-advance)/h.best),pressure=flow(f,h.leg,t);
        const retain=.35+.35*retrace+.15*Math.max(0,-(pressure??0)/100);
        const floor=money(Math.max(0,h.peak*retain-.25*h.noise));
        if(net<=floor){
          const q=quote(s,h,c.t_in,c.qty);
          if(q&&Math.min(q.quoteAt,q.depthAt)===p.markAt&&
              costs(c.entry,c.qty,c.buyFee,q.price,c.slice).net===net){
            h.signal=t;
            events.push({kind:'exit_signal',...c,peak:h.peak,peakAt:h.peakAt,net,floor,pressure,
              noise:money(h.noise),retrace,retain,bestMove:h.best,move:advance,futAt:h.stamp,
              bid:q.price,quote:q.quoteAt,depth:q.depthAt});
          }else h.unavailable++;
        }
      }
      if(finite(h.last))h.noise=.8*h.noise+.2*Math.abs(net-h.last);
      h.last=net;
    }
    function finish(h,events,r=null,reason='Unresolved control',early=null,late=null){
      active.delete(h.c.book);
      const base=r?{t_out:r.t_out,baseNet:r.net,exit:r.exit,fees:r.fees,sellTrigger:r.sellTrigger,
        sellQuote:r.sellQuote,sellDepth:r.sellDepth}:{t_out:null,baseNet:null};
      const emit=(kind,alt,why,miss=false)=>{
        const state=alt?'matched':miss?'missed':'unknown';
        events.push({kind,...h.c,...base,...(kind==='limit_pair'?h.cap:null),state,reason:why,
          altNet:null,delta:alt?money(alt.altNet-r.net):null,
          ...alt,peak:h.peak,peakAt:h.peakAt??null,checks:h.checks,unavailable:h.unavailable});
      };
      emit('exit_pair',early,!r?reason:h.pathGap?'Interrupted futures path':!early?'No verifiable adaptive comparison':
        h.signal?'Adaptive sale':'Unchanged control sale');
      emit('execution_pair',late,!r?reason:h.miss||(late?'First delayed ask':'Full exit bid unavailable'),!!r&&!!h.miss);
      emit('limit_pair',h.limitSale,!r?reason:h.limitMiss||(h.limitSale?'Spread recapture':'Full exit bid unavailable'),
        !!r&&!!h.limitMiss);
    }
    function close(s,h,r,events){
      const c=h.c,t=s.published_s;
      if(!same(r,c)||r.t_out!==t||!positive(r.exit)||!finite(r.sellTrigger)||r.sellTrigger<c.t_in||
          !fresh(r.sellQuote,t,r.sellTrigger)||!fresh(r.sellDepth,t,r.sellTrigger))
        return finish(h,events,null,'Unmatched control receipt');
      const verified=costs(c.entry,c.qty,c.buyFee,r.exit,c.slice);
      const q=quote(s,h,r.sellTrigger,c.qty);
      if(!q||q.price!==r.exit||q.quoteAt!==r.sellQuote||q.depthAt!==r.sellDepth||
          verified.fees!==r.fees||verified.net!==r.net)return finish(h,events,null,'Control sale failed verification');
      fillProtection(s,h,events);
      // Comparison anchor is the control's actual exit decision and later sale
      // publication. Reprice the whole delayed quantity, even if it has changed.
      let late=null;
      if(h.delayed&&h.delayed.altIn<r.sellTrigger){
        const alt=quote(s,h,r.sellTrigger,h.delayed.altQty);
        if(alt)late=sale(c,h.delayed,t,r.sellTrigger,alt);
      }
      if(!h.delayed&&!h.miss)h.miss='Control sold before delayed purchase';
      if(h.limit&&h.limit.altIn<r.sellTrigger){
        const alt=quote(s,h,r.sellTrigger,h.limit.altQty);
        if(alt)h.limitSale=sale(c,h.limit,t,r.sellTrigger,alt);
      }
      if(!h.limit&&!h.limitMiss)h.limitMiss='Control sold before price cap met';
      // An unchanged control sale uses precisely the receipt verified above.
      const early=h.signal?h.early:h.checks&&!h.pathGap?sale(c,original(c),t,r.sellTrigger,q,verified):null;
      finish(h,events,r,'',early,late);
    }
    function step(s,frame,accounts,terminal=false,futures=true,heroes=null){
      const t=s.published_s,events=[];
      if(!terminal&&finite(t)&&t<=last)return {events,status:'Duplicate or older publication',active:active.size};
      const id=[s.now?.slice(0,10),s.w0,s.reconnects,s.blackout?.gaps_today,s.lot_size,s.slice_limit].join('/');
      const interrupted=terminal||!positive(t)||typeof s.now!=='string'||s.mode!=='live'||s.phase!=='CTS'||s.feed!=='LIVE'||
        s.blackout?.on||s.conductor?.inputs?.paused||!finite(s.health?.lag_s)||Math.abs(s.health.lag_s)>5||
        !units(s.lot_size)||!units(s.slice_limit)||active.size&&last&&(id!==stream||t-last>4.5);
      cache.clear();ladders=null;futurePrice=undefined;last=t;stream=id;
      if(interrupted){
        for(const h of active.values())finish(h,events,null,'Observation ended or interrupted');
      }else for(const book of books){
        const a=accounts?.[book],h=active.get(book);
        if(!h&&!a?.pos)continue;
        if(!a||a.at!==t||a.disabled||a.ended||a.day!==s.now.slice(0,10)){
          if(h)finish(h,events,null,'Source unavailable');
        }else if(!h){
          open(s,book,a,events,heroes??=root.ApexFlows.heroRows(s));
          const opened=active.get(book);
          if(opened&&(!futures||opened.start==null))opened.pathGap=true;
        }
        // No re-entry or sale on a reused strike with a different identifier.
        // A genuine move outside the published band can still use keyed depth.
        else if((heroes??=root.ApexFlows.heroRows(s)).get(h.code)?.id!==h.c.instrument&&
            (heroes.has(h.code)||!units(s.atm)||Math.abs(s.atm-h.leg.strike)<=100))
          finish(h,events,null,'Instrument unverified');
        else if(!a.pos)close(s,h,a.trades?.[0],events);
        else if(!same(a.pos,h.c)||a.cash!==h.c.cash)finish(h,events,null,'Source position changed');
        else{delayed(s,h,a,events);protect(s,frame,h,a,events,futures);}
      }
      ladders=null;
      return {events,active:active.size,status:active.size?'Tracking '+active.size+' paper fills':
        interrupted?'No open comparisons':'Waiting for paper fills'};
    }
    return {step};
  }
  root.ApexExecution234=Object.freeze({create});
})(window);
