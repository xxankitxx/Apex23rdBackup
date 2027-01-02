// Detached publication observer only. Never reads engine tick streams, submits
// orders, changes the lead's cash or alters which signals it may take.
((root)=>{
  'use strict';
  const num=Number.isFinite, positive=n=>num(n)&&n>0;
  const units=n=>Number.isSafeInteger(n)&&n>0;
  const money=n=>Math.round((n+Number.EPSILON)*100)/100;
  const fresh=n=>num(n)&&n>=0&&n<=3;
  const clock=n=>typeof n==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(n);
  const keyOf=p=>['NIFTY','OPT',p.expiry,p.strike,p.rr].join('|');
  const noSignals=[];
  const suite={A0:{},B:{adaptive:true},C:{entries:true},D:{entries:true,adaptive:true}};

  // A signal is a private copy. Once admitted, its scalar contract
  // fields cannot change. Recheck the live terms on every publication.
  // Non-string expiries keep the full check (key coercion can change).
  const terms=(a,s)=>a.lot===s.lot_size&&a.slice===s.slice_limit&&a.expiry===s.w0;
  const shape=(a,s)=>terms(a,s)&&
    units(a.lot)&&units(a.slice)&&units(a.strike)&&a.strike%50===0&&['CE','PE'].includes(a.rr)&&
    Number.isSafeInteger(a.instrument)&&a.instrument>=0&&a.key===keyOf(a)&&typeof a.family==='string'&&
    a.family.length>0&&positive(a.sourceAt)&&a.sourceAt<=a.signal;
  const unchanged=(a,s)=>typeof a.expiry==='string'?terms(a,s):shape(a,s);

  // The detached observer creates a new, snapshot-local input context for
  // each publication. Simultaneously funded suites can ask for the very
  // same sweep. Retain only its scalar venue response and validation,
  // never a fill, ladder or decision. Recheck every changed term.
  const venueByFrame=new WeakMap();
  function venue(api,s,leg,after,cash,heroes){
    const frame=root.observerInputs;
    if(frame?.state!==s||frame.heroes!==heroes)return {q:api.shadowQuote(s,leg,after,cash)};
    const prior=venueByFrame.get(frame);
    if(prior&&prior.api===api&&prior.s===s&&prior.t===s.published_s&&prior.heroes===heroes&&
        prior.key===leg.key&&prior.id===leg.id&&prior.qty===leg.qty&&prior.after===after&&
        prior.cash===cash&&prior.lot===s.lot_size&&prior.slice===s.slice_limit)return prior;
    const q=api.shadowQuote(s,leg,after,cash);
    const request={api,s,t:s.published_s,heroes,key:leg.key,id:leg.id,qty:leg.qty,after,cash,
      lot:s.lot_size,slice:s.slice_limit,q,limit:null,fee:null,inputs:null};
    if(positive(q?.price)&&!q.why)venueByFrame.set(frame,request);
    return request;
  }

  // Give every account its own price and size pairs. Index the published
  // arrays directly, keeping the original iterator checks for malformed rows.
  function copyLevel(row){
    if(Array.isArray(row))return [row[0],row[1]];
    const [px,n]=row;
    return [px,n];
  }

  // The public account API can be called with the same frame twice.
  // Retain primitive inputs only. Neither the source ladder nor a previous
  // account's mutable journal rows are a safe comparison reference.
  function sameInputs(request,ladder,n,limit,q,api){
    const values=request.inputs;
    if(!values||values.length!==2*n||request.price!==q.price||request.units!==q.qty||
       request.sweep!==api.sweep||request.affordable!==api.affordable||request.fees!==api.fees)return false;
    for(let i=0;i<n;i++){
      const row=ladder[i];
      if(!Array.isArray(row)||!positive(row[0])||!units(row[1])||row[0]!==values[2*i]||
          (i?row[1]:Math.min(row[1],limit))!==values[2*i+1])return false;
    }
    return true;
  }

  // The same venue proxy and cost schedule as the existing prospective books.
  // Require a reproducible full ladder for the journal. A standalone bid, even
  // when usable as a mark elsewhere, never substitutes for missing depth here.
  function quote(api,s,a,after,cash,heroes,held){
    const qty=held?.qty,buy=qty===undefined,k=held?.code??a.strike+a.rr,h=heroes.get(k);
    if((buy||heroes.has(k))&&h?.id!==a.instrument)return null;
    const leg={key:a.key,strike:a.strike,rr:a.rr,expiry:a.expiry,id:a.instrument,qty};
    const request=venue(api,s,leg,after,cash,heroes),q=request.q;
    if(!positive(q?.price)||q.why||!units(q.qty)||q.qty%a.lot||(!buy&&qty!==q.qty)||
      ![q.depthAt,q.quoteAt].every(v=>v>after+.00005&&fresh(s.published_s-v)))return null;
    const d=root.ApexLevels.source(s)?.a?.context?.depth?.[held?.depthKey??a.strike+'|'+a.rr];
    if(!d||d.stamp!==q.depthAt||d.received<q.quoteAt-.00005)return null;
    const ladder=buy?d.asks:d.bids;
    if(!Array.isArray(ladder)||!ladder.length)return null;
    const limit=buy?h.aqty:!h?Infinity:Math.min(h.bqty,
      fresh(h.depth_age_s)&&Math.abs(h.depth_bid-h.bid)<=.011&&units(h.depth_bqty)?h.depth_bqty:Infinity);
    // Compare the capped book before allocating its journal copy. Most
    // repeated held bids are neither a new peak nor a retained sample.
    const n=Math.min(5,ladder.length);
    if(request.fee!=null&&request.limit===limit&&sameInputs(request,ladder,n,limit,q,api))
      return {qty:q.qty,price:q.price,fee:request.fee,depthAt:q.depthAt,quoteAt:q.quoteAt,inputs:request.inputs};
    const levels=new Array(n);
    for(let i=0;i<levels.length;i++)if(i in ladder)levels[i]=copyLevel(ladder[i]);
    if(levels[0])levels[0][1]=Math.min(levels[0][1],limit);
    if(api.sweep(levels,q.qty,buy)!==q.price)return null;
    if(buy){
      if(api.affordable(cash,a.lot,a.slice,levels)!==q.qty)return null;
      const more=q.qty+a.lot,avg=api.sweep(levels,more,true);
      // Match affordable() and the audit reader. Round only the booked fee,
      // never the decision whether another full lot would fit.
      if(positive(avg)&&more*avg+api.fees(more,more*avg,true,a.slice)<=cash+1e-8)return null;
    }
    const fee=money(api.fees(q.qty,q.qty*q.price,buy,a.slice));
    if(request.api){
      const values=new Array(2*levels.length);
      for(let i=0;i<levels.length;i++){
        values[2*i]=levels[i]?.[0];values[2*i+1]=levels[i]?.[1];
      }
      request.limit=limit;request.fee=fee;request.inputs=values;
      request.price=q.price;request.units=q.qty;
      request.sweep=api.sweep;request.affordable=api.affordable;request.fees=api.fees;
    }
    return {qty:q.qty,price:q.price,fee,depthAt:q.depthAt,quoteAt:q.quoteAt,levels};
  }

  // Keep verified extrema for the entire purchase. A missing futures
  // clock pauses that leg only. Never infer a price within a blind gap.
  function future(h,s,healthy){
    const t=s.published_s,stamp=s.fut_trade_stamp_s,v=h.path;
    v.fresh=false;
    if(!healthy||!positive(s.fut_ltp)||!positive(stamp)||stamp<h.stamp||!fresh(s.fut_age)||
       !fresh(s.fut_trade_age_s)||!fresh(t-stamp)||Math.abs(t-stamp-s.fut_trade_age_s)>.00051){
      h.pause=t;return false;
    }
    const received=t-s.fut_age;
    if(h.pause&&Math.min(stamp,received)<=h.pause)return false;
    if(v.start&&stamp===h.stamp&&s.fut_ltp!==v.price)return false;
    h.stamp=stamp;v.price=s.fut_ltp;
    if(!v.start){
      v.start={at:t,stamp,received,price:s.fut_ltp};
      v.bestPoint=v.start;
    }
    v.move=(h.a.rr==='CE'?1:-1)*(s.fut_ltp-v.start.price);
    if(v.move>v.best){
      v.best=v.move;
      v.bestPoint={at:t,stamp,received,price:s.fut_ltp};
    }
    v.received=received;v.fresh=true;
    return true;
  }
  function factor(r){
    return num(r.value)&&Math.abs(r.value)<=100&&positive(r.quality)&&r.quality<=1?
      money(r.value*r.quality):null;
  }
  function evidence(frame,a,t){
    const f=[frame?.current,frame?.other,frame?.candidates?.get?.(a.key)].find(r=>
      r?.at===t&&r.strike===a.strike&&r.side===a.rr&&r.quoteId===a.instrument&&
      !r.holdReason&&(r.key==null||a.key===r.key)&&(r.expiry==null||a.expiry===r.expiry));
    if(!f)return null;
    // A missing factor and an invalid first match both score null. Keep
    // them distinct until the scan ends so a duplicate cannot replace it.
    let anchor,structure,stocks,flow;
    if(Array.isArray(f.rows))for(const r of f.rows){
      const id=r?.id;
      if(id==='anchor'&&anchor===undefined)anchor=factor(r);
      if(id==='structure'&&structure===undefined)structure=factor(r);
      if(id==='stocks'&&stocks===undefined)stocks=factor(r);
      if(id==='flow'&&flow===undefined)flow=factor(r);
      if(anchor!==undefined&&structure!==undefined&&stocks!==undefined&&flow!==undefined)break;
    }
    return {score:num(f.score)&&Math.abs(f.score)<=100?f.score:null,
      anchor:anchor??null,structure:structure??null,stocks:stocks??null,flow:flow??null};
  }
  // Measure absolute rupee change per second on verified marks at least
  // one second apart. A split publication cannot count as another second.
  // Retain the preceding interval as a witness, never smooth the shock
  // that could cause the current decision into its own allowance.
  function sampleNoise(v,t,net,q,keep){
    const a=v.sample;
    if(a&&t-a.at<1)return;
    q=keep(q);
    if(a){
      const dt=t-a.at;
      const keep=.8**dt;
      v.interval={from:a.at,to:t,prior:v.noise,fromMark:a.mark,toMark:q};
      v.noise=keep*v.noise+(1-keep)*Math.abs(net-a.net)/dt;
    }
    v.sample={at:t,net,mark:q};
  }

  // Fixed research rules. A full executable bid can lose its gain even
  // while futures are flat, unavailable or still advancing. After three
  // seconds without a new best, the base floor needs no futures input.
  // No order can settle on the quote that triggered it.
  function protect(h,s,now,q,net,keep){
    const v=h.path,t=s.published_s;
    if(v.sample&&t-v.sample.at>3){v.interval=null;v.sample=null;v.noise=0;}
    const prev= fresh(t-v.previousAt)?v.previous:null;
    const retracing=v.fresh&&v.best>0&&v.move<v.best;
    let out=null;
    if(h.peak>h.friction&&net<h.peak&&(retracing||t-h.peakAt>=3)){
      const retrace=retracing?Math.min(1,(v.best-v.move)/v.best):0;
      const negative=x=>num(x)?Math.max(0,-x/100):0;
      const turn=k=>num(prev?.[k])&&num(now?.[k])?Math.max(0,(prev[k]-now[k])/200):0;
      const pressure=Math.max(negative(now?.score),negative(now?.flow),negative(now?.structure),
        negative(now?.stocks),negative(now?.anchor),turn('stocks'),turn('structure'),turn('anchor'),turn('score'));
      const retain=.35+.35*retrace+.15*pressure;
      const floor=money(Math.max(0,h.peak*retain-.25*v.noise));
      if(net<=floor)out={segment:h.fill,peak:h.peak,peakAt:h.peakAt,net,floor,
        leg:retracing?'retrace':'premium',move:retracing?v.move:null,best:retracing?v.best:null,
        base:retracing?v.start:null,extreme:retracing?v.bestPoint:null,
        current:retracing?{at:t,stamp:h.stamp,received:v.received,price:v.price}:null,
        retrace,noise:v.noise,interval:v.interval,retain,pressure,now,prev,
        prevAt:prev?v.previousAt:null,friction:h.friction,mark:keep(q),peakMark:h.peakMark};
    }
    sampleNoise(v,t,net,out?out.mark:q,keep);
    v.previous=now;v.previousAt=t;
    return out;
  }

  function create(settings,plan,{variants=suite}={}){
    const api=root.ApexResearch;
    const {start,stop,target,hold,entry,flat,zeroEnd,zeroFlat}=settings;
    if(!api?.shadowQuote||![start,stop,target,hold].every(positive)||
      ![entry,flat,zeroEnd,zeroFlat].every(clock)||!(entry<zeroEnd&&zeroEnd<zeroFlat&&zeroFlat<=flat))
      throw Error('Invalid funded account settings');
    const x={version:1,day:null,at:0,ended:false,partial:false,gaps:0,missingSource:0,unseenSales:[],books:{}};
    const accounts=Object.entries(variants).map(([book,opts])=>{
      const stats=x.books[book]={start,cash:start,net:0,fees:0,trades:0,won:0,lost:0,flat:0,runners:0,
        drawdown:0,missed:0,displaced:0,invalid:false,holding:false,pending:false,
        status:'Waiting for a signal',missingBids:0,missingScores:0,futuresPauses:0,
        interruptions:0,delayedSales:0,malformed:0};
      return {book,opts,stats,high:start,order:null,held:null};
    });
    const pairSuite=accounts.some(c=>c.opts.includePair!==false);
    const seen=new Set();
    // The source often repeats the same position, then its receipt, for
    // many publications. Reuse only the text identifier. Every receipt
    // still passes the time, duplication and coverage checks below.
    let lastKey,lastTime,lastId;
    function pairId(p){
      const key=p.key,t=p.t_in;
      if(typeof key!=='string'||!num(t))return 'pair:'+key+':'+t;
      if(key!==lastKey||t!==lastTime){
        lastKey=key;lastTime=t;lastId='pair:'+key+':'+t;
      }
      return lastId;
    }
    let stream=null;
    function step(s,frame,{signals=noSignals,terminal=false,sequenceBreak=false,heroes,decision}={}){
      const rows=[],t=s.published_s,day=s.now?.slice(0,10),hh=s.now?.slice(11,16),last=x.at;
      if(x.ended||!positive(t)||!day||!clock(hh)||!terminal&&t===last)return {rows,x};
      if(!x.day){x.day=day;x.partial=pairSuite&&hh>=entry;}
      if(day!==x.day||t<last){x.partial=true;sequenceBreak=true;terminal=true;}
      x.at=Math.max(t,last);
      const generation=s.reconnects+'/'+s.blackout?.gaps_today;
      // A custom non-pair suite can sleep between independent proposals.
      const observing=pairSuite||accounts.some(c=>!c.stats.invalid&&(c.order||c.held));
      const gap=sequenceBreak||observing&&!!last&&(t-last>4.5||generation!==stream);
      if(gap&&!terminal)x.gaps++;
      stream=generation;
      const healthy=s.mode==='live'&&s.feed==='LIVE'&&s.phase!=='CLOSED'&&s.phase!=='PRE'&&
        !s.blackout?.on&&!s.conductor?.inputs?.paused&&num(s.health?.lag_s)&&Math.abs(s.health.lag_s)<=5&&
        s.champion==='conductor'&&s.conductor?.policy==='pair'&&!s.conductor?.fault;
      // Only new signals and outstanding purchases use the entry window.
      // Compute it once on demand, including a closed window, on this step.
      let hours;
      function inHours(){
        if(hours!==undefined)return hours;
        const until=[s.conductor?.buys_until,s.voice?.buys_until].find(clock)||'14:45';
        return hours=hh>=entry&&hh<until&&(s.w0!==day||hh<zeroEnd);
      }
      const p=pairSuite?s.pos:null,busy=!!(p||s.pos_pending||s.conductor?.owner||s.conductor?.src);
      const pair=p?pairId(p):null,sourceNew=pair&&!seen.has(pair);
      if(sourceNew)seen.add(pair);
      let sales,tracking;
      if(pairSuite&&Array.isArray(s.trades))for(const r of s.trades){
        if(!r?.key||!positive(r.t_in)||!positive(r.t_out)||r.t_in>r.t_out||r.t_out>t)continue;
        const id=pairId(r);
        // All receipts count toward coverage, including a new unseen sale
        // while flat. Only a live pair or a new offer can consume the index.
        tracking??=!!sourceNew||accounts.some(c=>!c.stats.invalid&&
          (c.order?.origin==='pair'||c.held?.a.origin==='pair'));
        if(tracking){
          sales??=new Map();
          if(sales.has(id))sales.set(id,null);else sales.set(id,r);
        }
        if(!seen.has(id)){
          x.missingSource++;seen.add(id);
          x.unseenSales.push({key:r.key,sourceAt:r.t_in,sale:r.t_out,previous:last,at:t});
        }
      }
      const signal=(u,origin)=>({id:origin==='pair'?pair:'extra:'+u.id,origin,
        sourceAt:origin==='pair'?u.t_in:u.signal,signal:t,key:u.key,rr:u.rr,strike:u.strike,expiry:u.expiry,
        instrument:origin==='pair'?u.id:u.instrument,family:origin==='pair'?u.src:u.family,
        lot:s.lot_size,slice:s.slice_limit});
      let extras;
      for(const u of signals){
        if(!u?.eligible||u.signal!==t||u.id==null||seen.has('extra:'+u.id))continue;
        const a=signal(u,'extra');seen.add(a.id);(extras??=[]).push([a,u]);
      }
      const lookup=()=>heroes??=root.ApexFlows.heroRows(s);
      // Reuse the last identical price inquiry only within this one
      // publication. Account state and decisions remain independent. Size,
      // clock and instrument all participate; buys also require equal cash.
      let prior;
      function price(a,after,cash,held){
        const qty=held?.qty;
        if(prior&&prior.key===a.key&&prior.instrument===a.instrument&&prior.after===after&&
            prior.qty===qty&&(qty!==undefined||prior.cash===cash)){
          prior.shared=true;
          return prior.q;
        }
        const q=quote(api,s,a,after,cash,lookup(),held);
        prior={key:a.key,instrument:a.instrument,after,cash,qty,q,shared:false};
        return q;
      }
      // Read duplicate quotes in place. Only a retained mark or a journal
      // row needs its own ladder. Within that account preserve the identity
      // of a mark used simultaneously as peak, trigger or noise sample.
      function keep(q){
        const levels=fillLevels(q);
        return levels===q.levels?q:{qty:q.qty,price:q.price,fee:q.fee,depthAt:q.depthAt,quoteAt:q.quoteAt,levels};
      }
      // A fill already writes the scalar quote fields directly. Only the
      // ladder needs a private copy unless it belongs to this account's peak.
      function fillLevels(q){
        if(q.inputs){
          const values=q.inputs,levels=new Array(values.length/2);
          for(let i=0;i<levels.length;i++)levels[i]=[values[2*i],values[2*i+1]];
          return levels;
        }
        return prior.shared&&prior.q===q?q.levels.map(copyLevel):q.levels;
      }
      let pairOffer,validated;
      const sold=a=>a.origin==='pair'&&(a.id===pair&&p.pending||sales?.get(a.id));
      function interrupt(h,b){
        if(h.interruptedAt===t)return;
        h.interruptedAt=t;h.interruptions++;b.interruptions++;
        if(h.path){
          h.path.fresh=false;h.path.previous=null;
          h.path.sample=null;h.path.interval=null;h.path.noise=0;
          // Only evidence after the last observed point may resume the
          // futures leg. Preserve the lifetime option peak and reference.
          h.pause=Math.max(h.pause,last);
        }
      }
      // Build one private journal row in wire order. Large fills in particular
      // can append their fields directly without a second detail object.
      function record(kind,c,a){
        return {kind,book:c.book,id:a.id,origin:a.origin,sourceAt:a.sourceAt,
          signal:a.signal,key:a.key,rr:a.rr,strike:a.strike,expiry:a.expiry,instrument:a.instrument,
          family:a.family,lot:a.lot,slice:a.slice,at:x.at,cash:c.stats.cash};
      }
      function note(kind,c,a,reason){
        const row=record(kind,c,a);
        row.reason=reason;rows.push(row);
      }
      function fill(kind,c,a,q){
        const row=record(kind,c,a);
        row.qty=q.qty;row.price=q.price;row.fee=q.fee;
        row.depthAt=q.depthAt;row.quoteAt=q.quoteAt;row.levels=fillLevels(q);
        return row;
      }
      function observe(c){
        const {opts,stats:b}=c;
        const fault=reason=>{
          b.invalid=true;b.status=reason;note('account_fault',c,c.held?.a||c.order,reason);
        };
        const miss=reason=>{
          note('account_miss',c,c.order,reason);c.order=null;b.pending=false;b.missed++;b.status=reason;
        };
        const displace=(a,reason)=>{
          note('account_displaced',c,a,reason);b.displaced++;
          if(!c.held&&!c.order)b.status=reason;
        };
        if(terminal){
          if(c.order)miss('Session ended');
          if(c.held)fault('Unresolved holding at session close');
          else b.status='Session ended';
          return;
        }
        const pairBook=opts.includePair!==false;
        const extra=extras&&opts.entries&&(!pairBook||!busy)?extras.find(([,u])=>!opts.accept||opts.accept(u)):null;
        const offer=pairBook&&sourceNew?(pairOffer??=signal(p,'pair')):extra?.[0];
        // Settle only a previously posted order. A source purchase made
        // while this account still owns a position is displaced, even if
        // that position happens to sell in this same publication.
        if(c.held)return observeHeld();
        function observeHeld(){
          const h=c.held,a=h.a;
          if(offer)displace(offer,'Already occupied');
          if(gap||!healthy)interrupt(h,b);
          if(!unchanged(a,s))return fault('Contract or execution terms changed');
          if(a.origin==='pair'&&!h.trigger&&a.id!==pair&&!sales?.get(a.id))
            return fault('Source vanished without a sale receipt');
          const trigger=(reason,evidence=null)=>{
            h.trigger=t;h.reason=reason;b.pending=true;b.status=reason+' · awaiting full bid';
            const row=record('account_trigger',c,a);
            row.trigger=t;row.reason=reason;row.evidence=evidence;rows.push(row);
          };
          // An unexecutable order still occupies this account. Once the
          // three-second window is exceeded, value the first real later
          // whole-size bid and tag the affected trade for separate review.
          const delayed=h.trigger&&t-h.trigger>3;
          let due,source;
          if(!h.trigger){
            if(sold(a)){
              due='Source exit';
              source={sourceExit:sales?.get(a.id)?.exit_trigger_t??p?.pending?.since??null,
                receipt:sales?.get(a.id)?.t_out??null};
            }
            if(a.origin==='extra'){
              if(hh>=(a.expiry===day?zeroFlat:flat))due='Session close';
              else if(t-h.fill>=hold)due='Time limit';
            }
            if(opts.adaptive&&!due&&!future(h,s,healthy))b.futuresPauses++;
          }
          const by=lookup();
          if(by.has(h.code)&&by.get(h.code)?.id!==a.instrument)
            return fault('Contract identity changed');
          let q=healthy&&price(a,h.trigger||h.fill,b.cash,h);
          if(!q||q.depthAt<h.depth-.0001||q.quoteAt<h.receipt-.0001){
            b.missingBids++;
            if(due)return trigger(due,source);
            if(!h.trigger)b.status='Holding · full bid unavailable';
            if(delayed)b.status='Sale delayed · still waiting for a verified full bid';
            return;
          }
          if(q.depthAt<=h.depth+.0001&&q.quoteAt<=h.receipt+.0001){
            if(due)trigger(due,source);
            return;
          }
          h.depth=Math.max(q.depthAt,h.depth);h.receipt=Math.max(q.quoteAt,h.receipt);
          const net=money(q.qty*q.price-q.fee-h.debit);
          if(h.peak===null||net>h.peak){h.peak=net;h.peakAt=t;h.peakMark=q=keep(q);}
          if(due)return trigger(due,source);
          if(h.trigger){
            const runner=h.peak>=.2*h.debit,cashAfter=money(b.cash+net);
            const row=fill('account_sell',c,a,q);
            row.trigger=h.trigger;row.reason=h.reason;row.net=net;row.cashAfter=cashAfter;row.runner=runner;
            row.interruptedAt=h.interruptedAt;row.interruptions=h.interruptions;row.delayed=!!delayed;
            row.peakNet=h.peak;row.peakAt=h.peakAt;row.peakMark=h.peakMark;
            row.entry=h.price;row.fill=h.fill;row.entryFee=h.fee;rows.push(row);
            if(delayed)b.delayedSales++;
            b.fees=money(b.fees+q.fee);b.cash=cashAfter;b.net=money(b.cash-start);
            c.high=Math.max(b.cash,c.high);b.drawdown=Math.max(b.drawdown,money(c.high-b.cash));
            b.trades++;b[net>0?'won':net<0?'lost':'flat']++;if(runner)b.runners++;
            c.held=null;b.pending=false;b.holding=false;b.status='Sold · '+h.reason;
            return;
          }
          b.status='Holding · full bid observed';
          if(a.origin==='extra'){
            if(net<=-h.debit*stop/100)return trigger('Stop',{net,mark:keep(q)});
            if(net>=h.debit*target/100)return trigger('Target',{net,mark:keep(q)});
          }
          if(opts.adaptive){
            const now=evidence(frame,a,t);
            if(!now)b.missingScores++;
            const proof=protect(h,s,now,q,net,keep);
            if(proof)trigger('Protect profit',proof);
          }
          return;
        }
        if(c.order){
          const a=c.order;
          if(a.origin==='extra'&&pairBook&&busy)miss('Pair priority');
          else if(sold(a)||a.origin==='pair'&&pair!==a.id)miss('Source already sold');
          else if(gap||!healthy||!inHours()||!unchanged(a,s))miss('Signal interrupted');
          else if(t-a.signal>5)miss('No full ask');
          else{
            if(offer)displace(offer,'Order pending');
            const q=price(a,a.signal,b.cash);
            if(!q){if(t-a.signal>=5)miss('No full ask');return;}
            const debit=money(q.qty*q.price+q.fee);
            if(!positive(debit)||debit>b.cash)return miss('Unfunded purchase');
            // Only the validated strike and side are fixed. Always read the
            // current hero, token, venue quote and ladder on new publications.
            const code=a.strike+a.rr,bid=lookup().get(code).bid;
            // Equal funded orders have the same hypothetical exit charge.
            if(prior.fees!==api.fees||prior.slice!==a.slice){
              prior.exitCharge=api.fees(q.qty,q.qty*q.price,false,a.slice);
              prior.fees=api.fees;prior.slice=a.slice;
            }
            const friction=money(q.fee+prior.exitCharge+q.qty*Math.max(0,q.price-bid));
            const h=c.held={a,code,depthKey:a.strike+'|'+a.rr,fill:t,qty:q.qty,price:q.price,fee:q.fee,debit,friction,stamp:0,
              path:null,pause:0,peak:null,receipt:q.quoteAt,depth:q.depthAt,interruptedAt:null,interruptions:0};
            if(opts.adaptive){
              h.path={start:null,best:0,noise:0,interval:null,sample:null,previous:null,previousAt:0};
              if(!future(h,s,healthy))b.futuresPauses++;
            }
            const row=fill('account_buy',c,a,q);
            row.debit=debit;row.bid=bid;row.friction=friction;rows.push(row);c.order=null;
            b.fees=money(b.fees+q.fee);b.holding=true;b.pending=false;b.status='Holding · awaiting later bids';
            return;
          }
        }
        if(!offer)return;
        if(offer.origin==='pair'&&opts.entries&&decision?.allow===false&&
           (decision.key==null||decision.key===offer.key)&&(decision.sourceAt==null||decision.sourceAt===offer.sourceAt))
          return displace(offer,decision.reason||'Entry declined');
        c.order=offer;b.pending=true;b.status='Awaiting full ask';
        note('account_signal',c,offer,offer.origin==='pair'?'Source purchase':'Ranked opportunity');
        if(!(offer===validated?unchanged(offer,s):shape(offer,s))||!healthy||!inHours()||t-offer.sourceAt>5)
          return miss('Source unavailable or delayed');
        validated=offer;
        if(sold(offer))miss('Source already sold');
      }
      // Clocks, gaps and source receipts above apply even to an empty
      // account. Its first transition needs an offer or a session close.
      for(const c of accounts)try{
        if(!c.stats.invalid&&(terminal||sourceNew||extras||c.held||c.order))observe(c);
      }
      catch{
        // No invented cash or synthetic exit. An exceptional publication
        // affects this holding or order only. The journal still has to
        // reconcile every ordered transition at review time.
        c.stats.malformed++;
        c.stats.status='Invalid account input · observation withheld';
        if(c.held)interrupt(c.held,c.stats);
        if(c.order){
          rows.push({kind:'account_miss',book:c.book,...c.order,at:x.at,cash:c.stats.cash,reason:'Signal interrupted'});
          c.order=null;c.stats.pending=false;c.stats.missed++;
        }
      }
      if(terminal)x.ended=true;
      return {rows,x};
    }
    // Only closed cash and order identities are durable. Never carry a live
    // quote or reconstruct a fill across an observer outage. Extra IDs are
    // monotone in the parent journal, so only pair IDs need deduplication.
    function checkpoint(){
      const books={};
      for(const c of accounts){
        const values={};
        for(const [key,value] of Object.entries(c.stats)){
          if(key!=='status'&&(value||key==='cash'))values[key]=value;
        }
        books[c.book]=[values,c.high,c.order||c.held?.a||null];
      }
      return {x:{...x,books},seen:pairSuite?[...seen].filter(id=>id.startsWith('pair:')):[]};
    }
    function restore(saved,t){
      const rows=[],state=saved.x;
      if(state.version!==x.version||state.ended||state.at>=t||
         Object.keys(state.books).length!==accounts.length)throw Error('Wrong research checkpoint');
      Object.assign(x,state,{books:x.books});
      for(const id of saved.seen)seen.add(id);
      for(const c of accounts){
        const [values,high,order]=state.books[c.book];
        const b=Object.assign(c.stats,values);
        c.high=high;
        if(!order||b.invalid)continue;
        // Cash held in an interrupted position cannot be spent again.
        // An unfilled order can be cancelled without changing cash.
        if(b.holding){b.invalid=true;b.status='Interrupted holding · outcome unknown';}
        else{b.pending=false;b.missed++;b.status='Signal interrupted';}
        rows.push({...order,at:t,book:c.book,cash:b.cash,reason:b.status,
          outcome:'unknown',kind:b.holding?'account_fault':'account_miss'});
      }
      return rows;
    }
    return {step,x,checkpoint,restore};
  }
  root.ApexAccounts254=Object.freeze({create});
})(window);
