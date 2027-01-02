/* LIVE evidence 03, 04, 06. Read-only, sampled from the existing state stream.
 * No tick listeners, polling, storage, or decisions. Window lengths and scales
 * describe evidence, not probabilities. Never use the position's return.
 */
(() => {
  'use strict';
  const finite = Number.isFinite;
  const positive = x => finite(x) && x > 0;
  const units = x => Number.isSafeInteger(x) && x > 0;
  const fresh = (x, limit = 3) => finite(x) && x >= 0 && x <= limit;
  const sign = (x, d = 1) => (x > 0 ? '+' : '') + x.toFixed(d);
  const missing = (reason, detail = reason, items = []) => ({value: null, quality: 0, reason, detail, items});
  const reading = (v, quality, reason, detail, items) =>
    ({value: Math.max(-100,Math.min(100,v)) || 0, quality:Math.min(1,quality), reason, detail, items});
  // D229: frozen earlier-day definitions stay comparable to their published scores.
  const strictEvidence=s=>typeof s?.now!=='string' || s.now.slice(0,10)>='2026-12-29';
  const completeExit=exit=>exit?.verdict==='top'||exit?.verdict==='sweep';
  const step = 50; // NIFTY strike spacing in config.STRIKE_STEP
  const strikeOK=k=>units(k)&&k%step===0;
  const rowID=x=>Number.isSafeInteger(x)&&x>=0;
  const quote = r => !!r && fresh(r.age_s) && positive(r.bid) && finite(r.ask) && r.ask >= r.bid;
  const depth = r => quote(r) && fresh(r.depth_age_s) &&
    finite(r.imb_q) && Math.abs(r.imb_q)<=1 && finite(r.imb_o) && Math.abs(r.imb_o)<=1 &&
    units(r.sbo) && units(r.sso);

  // Keep only the first and last references per second and one set per chain
  // publication. Several sides and strikes can be queried in the same frame.
  const frames = new Map(), noPolls = [];
  let chains = noPolls;
  let session, stream, last, latestChain, heroIndex;
  // Counts breaks in the websocket stream. A quote taken on one side of a
  // break is never compared with a quote from the other side.
  let epoch=0;
  // Tracked price levels for the hero band (idea 3). Display only.
  const ladder={prev:new Map(),events:new Map()};
  // docs/183 C-01. Two recoveries.
  //  reset()      new day, mode or expiry, or a clock that ran backwards.
  //               Nothing earlier is compatible. Everything goes.
  //  interrupt()  reconnect, counted gap, blackout, stale feed, paused guard,
  //               unresolved position or over five seconds of silence. The
  //               market went on unseen. Everything read off the websocket
  //               goes: the per-second frames (10-second queue baseline,
  //               60-second wing IV endpoint, 15-second seller checkpoints)
  //               and the tracked ladders. The REST chain polls stay. Each
  //               carries its own receipt stamp and expiry, and chain() tests
  //               its age again on every later publication. The premium
  //               frozen with a poll keeps its epoch, so two polls on either
  //               side of the break compare OI only, at the proxy weight.
  function interrupt() {
    epoch++;
    heroIndex=null;
    ladder.prev=new Map();ladder.events.clear();
    frames.clear();
  }
  function reset() {
    interrupt();
    session = stream = last = latestChain = null;
    chains=noPolls;
  }

  // Idea 4. The quotes published with one REST receipt. A poll first seen
  // over five seconds late has no matched premium, never a later one.
  function snapshot(s, t) {
    const seen=heroRows(s), rows=new Map();
    const exclude=s.pos?.mark_stale?s.pos.strike+s.pos.rr:null;
    for(const [leg,r] of usableRows(s,seen))
      if(leg!==exclude&&quote(r)) rows.set(leg,{id:r.id,bid:r.bid,ask:r.ask,age_s:r.age_s,iv:r.iv,vega:r.vega,ttq:r.ttq});
    const forward=fresh(s.fut_age) && positive(s.fut_bid) && positive(s.fut_ask) && s.fut_ask>=s.fut_bid &&
      s.fut_ask-s.fut_bid<=30 ? (s.fut_bid+s.fut_ask)/2 : null;
    return {t,rows,forward,greeks:fresh(s.greek_age_s,2),epoch};
  }

  // Switch in insight-model.js. The broker sometimes sends the same open interest again under a new time.
  const repeatRule=()=>window.ApexSwitches?.REPEATED_OI_POLL_REPAIR===true;
  function chain(s, t) {
    const age = s.pressure?.chain_age;
    const skew = s.pressure?.pair_skew_s;
    if (!fresh(age, 135) || (skew != null && (!fresh(skew, 5) || age+skew>135)) || s.pressure.chain_rejected || s.chain_expiry !== s.w0 ||
        !Array.isArray(s.chain) || !s.chain.length) {
      chains=noPolls;
      return;
    }
    acceptChain(s,t,age,skew);
  }
  // Keep the large poll and scoring routines lazy on feeds without a chain.
  function acceptChain(s,t,age,skew) {
    // REST receipt age increases between polls. A new ATM can change the set
    // of published strikes without a new poll. Never treat that as a change.
    const stamp = s.chain_stamp_s ?? (s.mode==='live' ? null : t-age);
    if (!positive(stamp) || stamp > t || t-stamp+(skew??0)>135 || Math.abs(t-stamp-age)>2) { chains=noPolls; return; }
    const prior = chains[0];
    // A kept poll is re-validated here: same expiry, or it is dropped.
    if (prior && prior.expiry !== s.w0) { chains=noPolls; latestChain=null; return; }
    if (latestChain && stamp < latestChain) { chains=noPolls; latestChain=null; return; }
    latestChain=stamp;
    if (prior && stamp === prior.stamp) {
      // A repeated publication cannot make the older leg any younger.
      if(Math.max(age,t-stamp)+(prior.skew??0)>135)chains=noPolls;
      return;
    }
    if (prior && stamp === prior.echo) return;                    // set only with the repair on
    if (prior && stamp>prior.stamp && stamp-prior.stamp<1) {chains=noPolls;return;}
    if (prior && !repeatRule() && stamp - prior.stamp > 200) chains=noPolls;
    const pairs = new Map();
    for (const row of s.chain) {
      if (!Array.isArray(row)) continue;
      const [k, c, p] = row;
      if (positive(k)) pairs.set(k, !pairs.has(k) && units(c) && units(p) ? [c, p] : null);
    }
    // The broker can answer a new poll with the old numbers (24 Dec 2026, 10:53 to 11:11). A whole
    // chain that repeats to the unit is the same observation. Repair on: it keeps its first stamp and grows old.
    // Repair off: it scores as before, and `same` carries the true time of the figures so the page can say it.
    let same=null;
    if (prior) {
      let legs=0, moved=false;
      for (const [k,v] of pairs) {
        const old=prior.pairs.get(k);
        if (!v || !old) continue;
        legs+=2;
        if (v[0]!==old[0] || v[1]!==old[1]) { moved=true; break; }
      }
      const again=!moved && legs>=20;
      if (repeatRule()) {
        if (again) { prior.echo=stamp; return; }
        if (stamp - prior.stamp > 200) chains=noPolls;
      } else if (again) same=prior.same??prior.stamp;
    }
    const ref=positive(s.spot)?s.spot:positive(s.fut)?s.fut:s.atm;
    if(!positive(ref)){ chains=noPolls; return; }
    const index=ref/step, floor=Math.floor(index);
    const center=(index-floor===.5 && floor%2===0 ? floor : Math.round(index))*step;
    // Replace the list only on a new poll. Older prepared views retain
    // their exact window without copying up to 48 references every tick.
    const poll={stamp, same, pairs, center, ref, skew, seen:t, expiry:s.w0, mark:t-stamp<=5?snapshot(s,t):null};
    chains=[poll,...chains];
    if (chains.length > 48) chains.pop();
  }

  // Reconcile the row number, key and declared strike before either the
  // score or the separate full-size estimate can use a premium.
  // Outside the ATM band the independent observer already reads the held
  // book. Keep the source explicit. Never borrow a neighbouring strike's
  // rates, Greeks or depth, or insert this row in the trading universe.
  function heldEndpoint(s) {
    const p=s.pos, t=s.published_s;
    if(!p || s.mode!=='live'||s.feed!=='LIVE'||s.blackout?.on||s.conductor?.inputs?.paused||
      p.unresolved||p.adjustment||p.stale||p.mark_stale||!rowID(p.id)||!units(p.qty)||
      !strikeOK(s.atm)||!strikeOK(p.strike)||Math.abs(p.strike-s.atm)<=2*step||
      !['CE','PE'].includes(p.rr)||!positive(p.t_in)||p.t_in>t||!rowID(s.reconnects)||
      p.key!=='NIFTY|OPT|'+s.w0+'|'+p.strike+'|'+p.rr||p.expiry!=null&&p.expiry!==s.w0||
      !Array.isArray(s.heroes)||s.heroes.some(r=>r?.id===p.id||r?.key===p.key||r?.strike===p.strike&&r.rr===p.rr))return null;
    let a;
    try { a=window.ApexLevels?.source?.(s)?.a; }catch { return null; }
    const name=p.strike+'|'+p.rr,d=a?.context?.depth?.[name],q=a?.context?.terms?.[s.w0]?.[name];
    if(!a||a.day!==s.now.slice(0,10)||a.expiry!==s.w0||a.generation!==s.reconnects||
       !fresh(t-a.made)||!d||d.rowId!==p.id||!Array.isArray(q)||q[2]!==d.received||
       !fresh(t-d.received)||!fresh(t-d.stamp)||d.stamp>a.made||d.received>a.made||
       d.stamp<p.t_in||d.received<p.t_in||!positive(q[0])||!positive(q[1])||q[1]<q[0]||!units(d.volume))return null;
    function totals(rows,dir,px){
      if(!Array.isArray(rows)||!rows.length||rows.length>5||Math.abs(rows[0]?.[0]-px)>.011)return null;
      let size=0,orders=0,last=null;
      for(const row of rows){
        if(!Array.isArray(row)||!positive(row[0])||!units(row[1])||!rowID(row[2])||
           last!==null&&dir*(row[0]-last)<=0)return null;
        last=row[0]; size+=row[1]; orders+=row[2];
      }
      return units(size)&&units(orders)?[size,orders]:null;
    }
    const b=totals(d.bids,-1,q[0]), c=totals(d.asks,1,q[1]);
    if(!b||!c||d.bids[0][0]>d.asks[0][0])return null;
    const imbalance=i=>Math.round(100*(b[i]-c[i])/(b[i]+c[i]))/100;
    return {id:p.id,key:p.key,rr:p.rr,strike:p.strike,expiry:s.w0,observerHeld:true,
      age_s:t-d.received,depth_age_s:t-d.stamp,bid:q[0],ask:q[1],ttq:d.volume,
      bqty:d.bids[0][1],aqty:d.asks[0][1],depth_bid:d.bids[0][0],depth_bqty:d.bids[0][1],
      sb:b[0],ss:c[0],sbo:b[1],sso:c[1],imb_q:imbalance(0),imb_o:imbalance(1)};
  }
  function usableRows(s,rows) {
    const frame=window.observerInputs;
    return rows.size>11 && frame?.state===s && frame.heroes===rows && frame.heroActive || rows;
  }
  // The observer usually publishes the same ordered contracts.
  // Remember only their validated identities, never a quote or the returned
  // maps. Any difference, even at a distant strike, needs full alias checks.
  function indexedRows(s,inputs,frame) {
    const list=heroIndex.list;
    if(heroIndex.expiry!==s.w0 || list.length!==inputs.length)return null;
    // Build privately while checking each identity. A mismatch anywhere
    // discards both maps and falls through to the full alias checks.
    const rows=new Map(),active=list.length>11?new Map():null,validATM=strikeOK(s.atm);
    for(let i=0;i<list.length;i++){
      const r=inputs[i],ref=list[i];
      if(!r || r.id!==ref.id || r.strike!==ref.strike || r.rr!==ref.rr ||
         r.key!==ref.key || r.expiry!==ref.expiry)return null;
      const inBand=validATM && Math.abs(ref.strike-s.atm)<=2*step;
      rows.set(ref.leg,inBand?r:null);
      if(active && inBand)active.set(ref.leg,r);
    }
    frame.heroes=rows;
    frame.heroActive=active;
    frame.uniqueHeroes=inputs;
    return rows;
  }
  function heroRows(s) {
    // Only the synchronous observer owns this frame. Keep explicit nulls
    // for rejected contracts and never put held-only substitutions in it.
    const frame=window.observerInputs;
    if(frame && frame.state===s && frame.heroes)return frame.heroes;
    const inputs=Array.isArray(s.heroes)?s.heroes:[];
    const observing=frame?.state===s && inputs.length>0;
    if(observing && heroIndex){
      const rows=indexedRows(s,inputs,frame);
      if(rows)return rows;
    }
    const rows = new Map(), ids=new Map();
    const prefix='NIFTY|OPT|'+s.w0+'|', validATM=strikeOK(s.atm);
    // Keep the full rejection map, including out-of-band aliases. Only ten
    // strike/side pairs can have a quote, so remember their insertion order.
    const candidates=observing && inputs.length>11 ? [] : null;
    let list=observing && inputs.length<=150 && typeof s.w0==='string' ? [] : null;
    for (const r of inputs) {
      if (!r) {list=null;continue;}
      const id = r.strike + r.rr;
      const expected=r.key==null ? null : prefix+r.strike+'|'+r.rr;
      if(typeof r.key==='string' && r.key!==expected && r.key.startsWith(prefix)){
        const named=r.key.slice(prefix.length);
        if(/^\d+\|(CE|PE)$/.test(named)) rows.set(named.replace('|',''),null);
      }
      if(r.id!=null){
        // The concatenated identity above can never be undefined. Keep the
        // first mapping even on a conflict, including out-of-band tokens.
        const prior=ids.get(r.id);
        if(prior!==undefined && prior!==id){
          list=null;
          rows.set(prior,null); rows.set(id,null); continue;
        }
        if(prior===undefined)ids.set(r.id,id);
      }
      if(!strikeOK(r.strike)||(r.rr!=='CE'&&r.rr!=='PE')){list=null;continue;}
      const rejected=rows.has(id) || r.id!=null && !rowID(r.id) ||
        r.expiry!=null && r.expiry!==s.w0 || r.key!=null && r.key!==expected;
      if(rejected)list=null;
      else if(list)list.push({leg:id,strike:r.strike,rr:r.rr,id:r.id,key:r.key,expiry:r.expiry});
      const value=rejected || !validATM || Math.abs(r.strike-s.atm)>2*step ? null : r;
      rows.set(id,value);
      if(candidates && value!==null)candidates.push(id);
    }
    if(frame && frame.state===s){
      heroIndex=list ? {expiry:s.w0,list} : null;
      // A complete list proves uniqueness across the entire publication,
      // including contracts outside the flow band. Bind that proof to this
      // immutable array only. Missing or conflicting rows need a raw scan.
      frame.uniqueHeroes=list ? inputs : null;
      frame.heroes=rows;
      frame.heroActive=null;
      if(candidates && rows.size>11){
        // Read back after all aliases have been seen. A late duplicate can
        // revoke any of the earlier candidates, even at the last strike.
        const active=new Map();
        for(const id of candidates){
          const r=rows.get(id);
          if(r!==null)active.set(id,r);
        }
        frame.heroActive=active;
      }
    }
    return rows;
  }
  function observe(s) {
    const t = s.published_s, key = [s.mode, s.now?.slice(0,10), s.w0].join('|');
    const link = [s.reconnects, s.blackout?.gaps_today].join('|');
    if (key !== session || t < last) reset();
    else if (link !== stream || t - last > 5) interrupt();
    session = key;
    stream = link;
    last = t;
    let rows=heroRows(s);
    const held=heldEndpoint(s);
    if((held||s.pos?.mark_stale)&&window.observerInputs?.heroes===rows)rows=new Map(rows);
    if(held&&!rows.has(held.strike+held.rr))rows.set(held.strike+held.rr,held);
    // A stale mark belongs to the held contract. Exclude that endpoint
    // without erasing independent chain and wing histories on every update.
    if(s.pos?.mark_stale) rows.delete(s.pos.strike+s.pos.rr);
    const f = s.fut_book;
    // Reject the same wide futures spreads as FUT_MID_MAX_SPREAD.
    const forward=fresh(s.fut_age) && positive(s.fut_bid) && positive(s.fut_ask) && s.fut_ask>=s.fut_bid && s.fut_ask-s.fut_bid<=30 ?
      (s.fut_bid+s.fut_ask)/2 : null;
    const now = {t, rows, atm:s.atm, forward, greekAge:s.greek_age_s, fut:f && s.fut_ask-s.fut_bid <= 30 && {bid:s.fut_bid, ask:s.fut_ask, age_s:s.fut_age,
      ttq:f.ttq, depth_age_s:s.fut_depth_age_s, imb_o:f.imb_o, imb_q:f.imb_q, sbo:f.sbo, sso:f.sso,
      cls_b:f.bid_cls, cls_s:f.ask_cls, cls_bo:f.bid_ord_cls, cls_so:f.ask_ord_cls}};
    // At most five strikes x two rights plus a separate held endpoint.
    // Keep every rejection on the current publication. Older observations
    // only provide matched endpoints, so retaining rejected keys for 65 s
    // would grow the history with no usable quote. Keep valid rows in order.
    let endpoints=usableRows(s,rows);
    if(endpoints.size>11){
      endpoints=new Map();
      for(const [k,r] of rows)if(r!==null)endpoints.set(k,r);
    }
    const kept=endpoints===rows ? now : {...now,rows:endpoints};
    // Rows belong to immutable websocket messages, never to a polling timer.
    const sec = Math.floor(t);
    const slot=frames.get(sec);
    if(!slot) frames.set(sec,{first:kept,last:kept});
    else if(t>slot.last.t) slot.last=kept;
    while (frames.keys().next().value < sec - 65) frames.delete(frames.keys().next().value);
    chain(s, t);
    return {now,endpoints};
  }

  function before(now, seconds) {
    const target = now.t - seconds, sec = Math.floor(target);
    // Require an observed endpoint within a second. No forward fill over holes.
    for (let i = sec; i >= sec-1; --i) {
      const slot=frames.get(i);
      const row=slot?.last.t<=target?slot.last:slot?.first;
      if(row && row.t<=target && target-row.t<=1.01) return row;
    }
    return null;
  }

  // Idea 3. Queue size and order count describe one event. A change earns
  // directional credit only when the midpoint and executable bid both follow.
  const sameInstrument=(r,b)=>r.id==null && b.id==null || r.id!=null && r.id===b.id;
  const synced=r=>depth(r) && positive(r.depth_bid) && Math.abs(r.depth_bid-r.bid)<=.011;
  // Engine evidence already carried by the published rows (apex/engine/flow.py):
  // agg_b / agg_s are buyer and seller initiated volume per second, averaged
  // with a ten-second half-life. cls_* are the engine's rate classes. A row
  // without them (older stream, futures) is "not published", never zero.
  const prints=r=>finite(r.agg_b) && finite(r.agg_s) && r.agg_b>=0 && r.agg_s>=0 ? {buy:r.agg_b,sell:r.agg_s} : null;
  // One ten-second observation, classified before it can earn points.
  //   unknown      no matched endpoints, or volume without usable evidence
  //   quiet        no trade in the window. A valid zero, distinct from unknown
  //   build / withdrawal   displayed size changed by half or more, no trade
  //   aggression   price followed the queue change and the engine's signed
  //                rate agrees. That rate is an average with a ten-second
  //                half-life (apex/engine/flow.py), not the volume of this
  //                window, so it may include older prints.
  //   unverified   price followed, signed prints not published (the old rule).
  //                Always the case for the futures: fut_book carries classes
  //                and no signed rates.
  //   withdrawal   price followed but the engine classes that side PULLED
  //   absorption   one-sided prints of half the opposing top size, price held
  // Only aggression and unverified carry a non-zero response.
  function judge(r, old, future=false) {
    const ready=future?depth:synced;
    if (!ready(r) || !ready(old) || !sameInstrument(r,old)) return {x:null,kind:'unknown',why:'No matched endpoints'};
    return matchedChange(r,old);
  }
  function matchedChange(r,old) {
    // A disappearing wall alone does not show a trade. A volume increase
    // is necessary, but still cannot attribute a fill to a particular order.
    if(!units(r.ttq) || !units(old.ttq) || r.ttq<old.ttq) return {x:null,kind:'unknown',why:'Traded quantity unavailable'};
    const dv=r.ttq-old.ttq, sg=prints(r);
    const force = .6 * (r.imb_q - old.imb_q) + .4 * (r.imb_o - old.imb_o);
    const db = r.bid - old.bid, mid = (db + r.ask - old.ask) / 2;
    const size=units(r.sb)&&units(old.sb)&&units(r.ss)&&units(old.ss);
    // docs/183 H-06. How much of the averaged rate must predate this window.
    // A print of v units adds at most v x ln2/10 to the average and then
    // decays, so the window's own volume explains at most dv x ln2/10 of it.
    // One unit allows for the two rounded rates. This is a floor on the older
    // share. No ceiling can be given from the published fields.
    const total=sg?sg.buy+sg.sell:0;
    const older=total>0?Math.max(0,1-(dv*Math.LN2/10+1)/total):null;
    // Every classification owns this result. Fill it once, without
    // copying all the endpoint diagnostics at each return.
    const out={x:0,dv,older,buy:sg?sg.buy:null,sell:sg?sg.sell:null,dBid:size?r.sb-old.sb:null,dAsk:size?r.ss-old.ss:null,
      cls:typeof r.cls_b==='string'&&typeof r.cls_s==='string' ? r.cls_b+' / '+r.cls_s : null,kind:'unknown'};
    if(!dv){
      const b=size?out.dBid/old.sb:0, a=size?out.dAsk/old.ss:0, big=Math.abs(b)>=Math.abs(a)?b:a;
      out.kind=Math.abs(big)<.5?'quiet':big<0?'withdrawal':'build';
      return out;
    }
    const net=sg?sg.buy-sg.sell:null;
    if (force * db > 0 && force * mid > 0) {
      // The side whose shrinking lifts the imbalance left without being traded.
      const left=force>0 ? r.cls_s==='PULLED' || r.cls_so==='PULLED' : r.cls_b==='PULLED' || r.cls_bo==='PULLED';
      // docs/194 idea 3. The same 25% test on this window's own sizes: a queue that shrank
      // four times more than everything traded was cancelled, whatever the averaged rate says.
      const drop=size ? -(force>0?out.dAsk:out.dBid) : 0;
      if(left || window.ApexSwitches?.CANCELLED_QUEUE_RULE===true && drop>0 && dv<.25*drop){
        out.kind='withdrawal';return out;
      }
      const scale = Math.max(.05, (old.ask - old.bid + r.ask - r.bid) / 2);
      const x=100 * Math.tanh(2 * force) * Math.tanh(Math.min(Math.abs(db), Math.abs(mid)) / scale);
      if(!sg || net*force>0){out.x=x;out.kind=sg?'aggression':'unverified';}
      return out;
    }
    if(sg && net && Math.abs(net)>=.5*(sg.buy+sg.sell)){
      const held=net>0 ? r.ask<=old.ask : r.bid>=old.bid, wall=net>0 ? old.aqty : old.bqty;
      if(held && units(wall) && dv>=.5*wall){out.kind='absorption';out.against=net>0?'ask':'bid';}
    }
    return out;
  }
  const response=(r, old, future)=>judge(r, old, future).x;

  const num=x=>String(Math.round(x)).replace(/\B(?=(\d{3})+(?!\d))/g,',');
  const rupee=x=>'₹'+x.toFixed(2);
  const sideWord=['bid','ask'];
  const kindWord=k=>k==='unverified'?'unverified (old rule)':k;
  // Idea 3 drill-down (docs 181 section 7): full-quantity exit, the class of
  // each ten-second change and the tracked price levels. Built only from
  // values already computed for this publication. Nothing here feeds value,
  // quality or the size test for the grade.
  // Every candidate needs its own sale estimate, including non-displayed
  // strikes. Keep their path independent of the full queue tables.
  function queueExit(name, qty, now, s, r, fill, bidQty) {
    const R=window.ApexResearch;
    let exit=null;
    try { if(R?.exitView && s) exit=R.exitView(s,r,qty,now.book?.depth?.[name],now.book?.made,fill??undefined); }
    catch { exit=null; }
    // Without the research module only the engine's validated top bid is known.
    if(!exit && units(qty) && units(bidQty) && r){
      const n=Math.min(qty,bidQty);
      exit={qty,verdict:n===qty?'top':'unknown',sweep:null,unfilled:n===qty?0:null,walk:n===qty?0:null,
        top:{units:n,avg:r.bid,price:r.bid,gross:n*r.bid,fees:null,net:null,shown:bidQty,left:qty-n},
        why:'Five-level ladder not visible for this contract',source:'Engine top bid'};
    }
    return exit;
  }
  function queueFacts(leg, name, qty, now, s, r, full, bySweep, valid, own, credit, exit) {
    const track=now.tracks.get(name)||null;
    const top=exit?.top||null, sw=exit?.sweep||null, badges=[], tables=[];
    if(!units(qty)) badges.push({text:'Full exit: no quantity to compare',tone:'quiet'});
    else if(!top) badges.push({text:('Full exit: '+(exit?.why||'no matching fresh bid')).slice(0,72),tone:'need'});
    else if(exit.verdict==='top') badges.push({text:`Full exit: top bid ${rupee(top.price)} takes all ${num(qty)}`,tone:'plus'});
    else if(exit.verdict==='sweep') badges.push({text:`Full exit: sweep ${rupee(sw.avg)} avg over ${sw.levels} levels`,tone:'need'});
    else if(exit.verdict==='short') badges.push({text:`Full exit: ${sw.shown} visible levels take ${num(sw.units)} of ${num(qty)}`,tone:'minus'});
    else badges.push({text:'Full exit: deeper levels not visible',tone:'need'});
    if(top && exit.verdict!=='top') badges.push({text:`Top bid covers ${num(top.units)} of ${num(qty)}`,tone:'need'});
    // docs/187 item 8: from SWEEP_FROM the size test is the sale the account
    // really makes, a sweep of the visible bids. Earlier days keep the top bid.
    const sized=!!(valid && units(qty) && top);
    if(!bySweep) badges.push({text:'Size test for the grade: top bid only · '+(full?'met':'not met'),tone:full?'plus':'need'});
    else {
      badges.push({text:'Size test for the grade: '+(!sized?'bid unverified':
        exit.verdict==='sweep'?'sweep of visible bids · met':
        exit.verdict==='top'?'top bid covers all':'bid verified · full exit '+(exit.verdict==='short'?'short':'unknown')),tone:sized && completeExit(exit)?'plus':'need'});
      if(sized && exit.verdict!=='top' && exit.verdict!=='sweep') badges.push({text:(exit.verdict==='short'?'Depth short · ':'Depth not read · ')+
        (sw?`visible bids take ${num(sw.units)} of ${num(qty)}`:`only the top bid is visible, ${num(top.units)} of ${num(qty)}`),tone:'need'});
    }
    const strong=track?.strongest||null;
    if(strong) badges.push({text:(`Strongest: ${sideWord[strong.side]} ${strong.cls}`+
      (strong.rel!=null?` ${strong.rel.toFixed(1)}× depth`:'')+` · ${Math.round(strong.age)}s ago · ${strong.confidence}`).slice(0,72),tone:'quiet'});
    else badges.push(track ? {text:'No large price-level change in 15s',tone:'quiet'} :
      {text:'Price levels: five-level ladder not visible',tone:'need'});
    if(own){
      const tail={quiet:' · no trades · a valid zero',unverified:' · signed prints not published',
        aggression:own.x>0?' · buy prints lead':' · sell prints lead',absorption:' · price held at the '+own.against,
        withdrawal:' · no points',build:' · no trades · no points',unknown:' · '+(own.why||'traded, no one-sided evidence')}[own.kind]||'';
      badges.push({text:('10s queue: '+kindWord(own.kind)+tail).slice(0,72),tone:credit>0?'plus':credit<0?'minus':'quiet'});
      if(own.buy!=null) badges.push({text:`Signed prints: buy ${num(own.buy)}/s · sell ${num(own.sell)}/s`,tone:'quiet'});
      // Shown whenever a signed rate was read: it is not this window's volume.
      if(own.buy!=null && own.buy+own.sell>0) badges.push({text:'Averaged rate, may include older prints · '+
        (own.older>0?'at least '+Math.floor(100*own.older)+'% older':'older share not bounded'),tone:'need'});
      else if(!own.why) badges.push({text:'Signed prints: not published for this row',tone:'need'});
      if(own.cls) badges.push({text:('Engine class bid / ask: '+own.cls).slice(0,72),tone:'quiet'});
    }
    if(units(qty) && top){
      const rows=[['Top bid only',top.units,top.price,top.gross,top.fees,top.net,top.left]];
      rows.push(sw ? [`Sweep · ${sw.levels} of ${sw.shown} visible levels`,sw.units,sw.avg,sw.gross,sw.fees,sw.net,sw.left] :
        ['Sweep · five levels',null,null,null,null,null,exit.why||'Ladder not visible']);
      if(sw && exit.walk!=null) rows.push(['Given up against the top bid price',null,null,exit.walk,null,null,null]);
      tables.push({title:`Full-quantity exit · ${leg} · ${num(qty)} units`,
        note:bySweep?'Sale estimate at displayed bids with modelled charges. The grade tests a sweep of these bids. Prices beyond five levels are not visible.':
          'Sale estimate at displayed bids with modelled charges. The grade still tests the top bid only. Prices beyond five levels are not visible.',
        head:['Basis','Units filled','Avg ₹','Gross ₹','Charges ₹','Net ₹','Left unfilled'],rows});
    }
    if(now.baseline){
      const line=(label,e,x)=>[label,e?kindWord(e.kind):'unknown',e?.dBid??null,e?.dAsk??null,e?.dv??null,
        e?.buy??null,e?.sell??null,e?.cls??null,x??null];
      const rows=[line(leg,own,credit)];
      if(positive(now.atm)) for(const rr of ['CE','PE']) for(const n of [0,1,2,-1]) {
        const key=(now.atm+(rr==='CE'?-step:step)*n)+rr;
        if(key!==leg) rows.push(line(key,now.kinds.get(key),now.changes.get(key)));
      }
      rows.push(line('Futures',now.futureKind,now.futureChange));
      tables.push({title:'Queue change classes · last 10 seconds',
        note:'Points only for aggression (the engine’s signed rate agrees) or unverified (old rule: price followed the queue and no signed rate is published, always so for the futures). Buy/s and sell/s are averages with a ten-second half-life and may include prints from before this window. A common call and put move at one strike is removed from Response.',
        head:['Contract','Class','Δ bid size','Δ ask size','Volume','Buy/s','Sell/s','Engine bid / ask','Response'],rows});
    }
    if(track?.pulses.length) tables.push({title:`Tracked price levels · ${leg} · last 15 seconds`,
      note:'Each displayed price is followed through repricing. Classes are inferred from size and contract volume. No fill is attributed to an order.',
      head:['Side @ price','Class','Δ size','× local depth','Volume','Explained','Age s','Now','Confidence'],
      rows:track.pulses.slice(0,8).map(p=>[sideWord[p.side]+' @ '+p.mark.toFixed(2)+(p.from!=null?' from '+p.from.toFixed(2):''),
        p.cls,p.size,p.rel,p.volume,p.explained,p.age,p.state+(p.now?' '+p.now:''),p.confidence])});
    const record={qty:units(qty)?qty:null,exit_verdict:exit?exit.verdict:null,exit_source:exit?.source??null,
      size_test_top_only:!!full,size_test:bySweep?'sweep':'top',size_test_met:bySweep?sized&&(!strictEvidence(s)||completeExit(exit)):!!full,
      depth_short:bySweep?sized && exit.verdict==='short':null,depth_unknown:bySweep?sized && exit.verdict==='unknown':null,top_bid:top?top.price:null,top_shown:top?top.shown:null,top_units:top?top.units:null,
      top_gross:top?top.gross:null,top_fees:top?top.fees:null,top_net:top?top.net:null,
      sweep_avg:sw?sw.avg:null,sweep_units:sw?sw.units:null,sweep_levels:sw?sw.levels:null,
      sweep_gross:sw?sw.gross:null,sweep_fees:sw?sw.fees:null,sweep_net:sw?sw.net:null,
      unfilled:exit?.unfilled??null,walk_cost:exit?.walk??null,
      own_class:own?own.kind:null,own_response:finite(credit)&&!(strictEvidence(s)&&r?.observerHeld)?+credit.toFixed(2):null,own_volume:own?.dv??null,
      buy_rate:own?.buy??null,sell_rate:own?.sell??null,engine_cls:own?.cls??null,
      rate_older_min_pct:own&&finite(own.older)?Math.floor(100*own.older):null,
      fut_class:now.baseline?now.futureKind?.kind??null:null,
      level_events:track?track.pulses.length:null,strong_class:strong?strong.cls:null,
      strong_side:strong?sideWord[strong.side]:null,strong_price:strong?strong.mark:null,
      strong_rel:strong?strong.rel:null,strong_age_s:strong?strong.age:null,
      strong_conf:strong?strong.confidence:null,strong_state:strong?strong.state:null};
    return {badges:badges.slice(0,10),tables,record};
  }

  const sweepDay=s=>typeof s?.now==='string' && typeof evaluate.SWEEP_FROM==='string' &&
    s.now.slice(0,10)>=evaluate.SWEEP_FROM;
  // The eight endpoints and their displayed names are identical across
  // strikes in one publication. Keep the unrounded response, original order,
  // and missing endpoints. The target is excluded separately for each call.
  function peerBand(now){
    const band=[];
    if(positive(now.atm))for(const rr of ['CE','PE'])for(const n of [0,1,2,-1]){
      const key=(now.atm+(rr==='CE'?-step:step)*n)+rr;
      const x=now.changes.get(key)??null;
      band.push({key,rr,x,kind:now.kinds.get(key)?.kind,same:null,opposite:null});
    }
    return band;
  }
  // An explicit rejection still displays "unknown" after a baseline exists.
  // Absence is different. Avoid building a classification for every rejected
  // strike when only the selected one can use that diagnostic.
  const rejectedKind=Object.freeze({x:null,kind:'unknown',why:'No matched endpoints'});
  function orderFlow(side, k, qty, now, fill, s, slim, omitFacts) {
    const old = now.baseline;
    const leg = k + side;
    const r = now.rows.get(leg), b = old?.rows.get(leg);
    const own = now.changes.get(leg)??null;
    const kind=old && r===null ? rejectedKind : now.kinds.get(leg);
    const future = now.futureChange;
    const freshBook=quote(r) && fresh(r.depth_age_s);
    const preFill=fill!=null && freshBook &&
      now.t-Math.max(r.age_s,r.depth_age_s)<fill;
    const valid = !preFill && freshBook && units(r.bqty) &&
      positive(r.depth_bid) && Math.abs(r.depth_bid-r.bid)<=.011 && units(r.depth_bqty);
    const bidQty = valid ? Math.min(r.bqty,r.depth_bqty) : null;
    const full = valid && units(qty) && bidQty >= qty;
    const ready = valid && own !== null;
    // docs/187 item 8. An all-in sale sweeps several bids (apex/engine/truefill.py),
    // so from SWEEP_FROM the size test asks for a valid fresh bid with its depth
    // and a full quantity, not for a top bid that takes everything alone.
    // Earlier session dates keep the top-bid test, so their records replay unchanged.
    const bySweep = sweepDay(s);
    const name=k+'|'+side, exit=queueExit(name,qty,now,s,r,fill,bidQty);
    const facts=slim ? (omitFacts?undefined:{badges:[],tables:[],record:{}}) :
      queueFacts(leg,name,qty,now,s,r,full,bySweep,valid,kind,own,exit);
    const verified = bySweep && !!(valid && units(qty) && exit?.top);
    const strict = strictEvidence(s);
    const sized = bySweep ? verified && (!strict || completeExit(exit)) : full;
    const depthShort = verified && exit.verdict==='short', depthUnknown = verified && exit.verdict==='unknown';
    // Reserve the reading fields in journal order. A missing response
    // keeps its own diagnostics without copying the metadata to a new row.
    const meta = {value:null,quality:0,reason:null,detail:null,items:null,strike:k, ready, essential: !!(sized && ready),
      bid:valid ? r.bid : null, bidQty, fullBid:full ? r.bid : null,
      sizeBasis:bySweep?'sweep':'top', depthShort, depthUnknown};
    if(valid && r.observerHeld)meta.heldQuote={id:r.id,key:r.key,bid:r.bid,ask:r.ask,age_s:r.age_s,depth_age_s:r.depth_age_s};
    // Keep only the validated current endpoint and an observed baseline clock.
    // A prior row that exists but fails matching is never a cold tab.
    if(sized && (!old || ready) && synced(r) && units(r.ttq) && units(r.aqty) &&
       Number.isSafeInteger(r.id) && r.id>=0){
      meta.flowProof={v:1,baseline:old?old.t:null,
        current:[r.id,r.bid,r.ask,r.bqty,r.aqty,r.depth_bid,r.depth_bqty,r.ttq,
          r.sbo,r.sso,r.age_s,r.depth_age_s,r.imb_o,r.imb_q]};
    }
    const size = preFill ? 'Waiting for a post-fill quote and depth.' :
      !valid ? 'No matching fresh bid and depth size.' : !units(qty) ? 'No full quantity to compare.' :
      (full ? 'Top bid covers ' : 'Top bid covers only ') + Math.min(qty,bidQty) + ' of ' + qty +
      ' units at ₹' + r.bid.toFixed(2) + (full ? ' before fees.' : bySweep ?
        (depthShort ? '. Depth short: the visible bids do not take the rest.' : depthUnknown ? '. The lower bids were not read at this moment.' : '. The rest sells into the lower visible bids.') :
        '. The top-bid test excludes deeper prices.');
    const items = meta.items=[size];
    // Reported beside the size test. Never a substitute for it.
    meta.facts=facts;meta.exitVerdict=exit?exit.verdict:null;
    meta.sweepAvg=exit?.sweep && !exit.sweep.left ? exit.sweep.avg : null;
    if(exit?.sweep && exit.verdict==='sweep') items.push('Five-level sweep · the visible bids take all '+qty+' units at ₹'+exit.sweep.avg.toFixed(2)+' average.'+(bySweep?' The size test uses this sweep.':' Shown for comparison. The size test uses the top bid.'));
    else if(exit?.sweep && exit.verdict==='short') items.push('Five-level sweep · '+exit.sweep.shown+' visible levels take '+exit.sweep.units+' of '+qty+' units. Deeper prices are not visible.');
    if (!r) items.push(leg+' is missing or ambiguous in the current hero quotes. An observer sale estimate cannot replace queue history.');
    else if(!valid)items.push('Target quote age '+(fresh(r.age_s)?r.age_s+'s':'unavailable or stale')+
      ', depth age '+(fresh(r.depth_age_s)?r.depth_age_s+'s':'unavailable or stale')+'.');
    if(old&&!b)items.push('No matching earlier strike for '+leg+'.');
    let bidChange;
    if (own !== null) {
      bidChange=sign(r.bid - b.bid, 2);
      items.push(leg + ' · ' + r.sbo + ' bid / ' + r.sso + ' ask orders · bid ' + bidChange +
        ' · order count change ' + sign(r.sbo - b.sbo, 0) + ' / ' + sign(r.sso - b.sso, 0));
    }
    // Retain visible peer evidence, but only the target can unlock the score.
    // docs/186 F2: wording only. The earlier frame kept strikes within two steps of its own ATM.
    const moved=own===null && r && !b && old && positive(old.atm) && positive(now.atm) && old.atm!==now.atm &&
      Math.abs(k-old.atm)>2*step;
    const unavailable=moved ? 'ATM moved; queue history for ' + leg + ' restarts for 10 s.' :
      'Need matching fresh prices and order counts for ' + leg + ' now and about 10 seconds earlier.';
    if (!old){meta.reason='Building queue history';meta.detail=unavailable;return meta;}
    // No joined queue in this publication. The size, freshness and held
    // diagnostics above still belong to this exact leg. Do not construct
    // and then discard eight peer labels for each candidate. A measured
    // zero (including a quiet book) is an answer and takes the normal path.
    const heldOnly=strict && r?.observerHeld;
    if(heldOnly) items.push('Held quote outside the engine band. Size and history only. Its 40% of flow is unanswered.');
    if(!now.changes.size && future===null){meta.reason='Depth unavailable';meta.detail=unavailable;return meta;}
    // The selected book owns 40%. Its own queue cannot reappear in the
    // 35% peer panel, even when it is also ATM or a reference contract.
    let pos=0,neg=0,q=0,signed=0,plain=0;
    // `kind` says which rule let this leg speak. Tallied for the record only.
    const add=(x,w,kind)=>{
      if(x===null)return;
      pos+=w*Math.max(x,0);neg+=w*Math.max(-x,0);q+=w;
      if(meta.facts){
        if(kind==='unverified') plain+=w*Math.abs(x); else signed+=w*Math.abs(x);
      }
    };
    // The observer can verify the held bid and continuity, never its signed flow.
    if(!heldOnly)add(own,.40,kind?.kind);
    const peers=now.peerBand??=peerBand(now);
    let slots=peers.length;
    for(const peer of peers)if(peer.key===leg)slots--;
    let count=0;
    // An unselected strike with no own response and no excluded peer starts
    // at zero and adds the same votes in the same order on this side. Reuse
    // only those totals, never a returned array or a target's diagnostics.
    const allPeers=slots===peers.length;
    const common=now.peerInfo[side]??={labels:null,totals:null,future:null};
    const peersOnly=allPeers && own===null && !meta.facts;
    let labels=allPeers ? common.labels : null;
    const names=labels==null?[]:null;
    if(peersOnly && common.totals){
      ({pos,neg,q,count}=common.totals);
    }else for(const peer of peers) {
      if(peer.key===leg)continue;
      const same=peer.rr===side;
      // A held reading only uses one direction, excluding its own queue.
      // On flat frames each displayed label is still formatted at most once.
      if(names){
        if(peer.x===null)names.push(peer.same??=peer.key+' missing');
        else if(same)names.push(peer.same??=peer.key+' '+sign(peer.x,0));
        else names.push(peer.opposite??=peer.key+' '+sign(-peer.x,0));
      }
      if(peer.x===null)continue;
      add(same?peer.x:-peer.x,.35/slots,peer.kind);count++;
    }
    if(peersOnly && !common.totals)common.totals={pos,neg,q,count};
    const adjustedFuture=future==null?null:future*(side==='CE'?1:-1);
    add(adjustedFuture,.25,now.futureKind?.kind);
    if(!q){meta.reason='Depth unavailable';meta.detail=unavailable;return meta;}
    const v=(pos-neg)/q;
    // docs/183 H-06. Which rule the response came through, by gross weight.
    if(meta.facts){
      const gross=signed+plain, viaPlain=gross?Math.round(100*plain/gross):null;
      meta.facts.record.resp_signed_pct=gross?100-viaPlain:null;
      meta.facts.record.resp_unverified_pct=viaPlain;
      if(gross && meta.facts.badges.length<10)meta.facts.badges.push({
        text:'Response through: signed-rate legs '+(100-viaPlain)+'% · unverified (old rule) '+viaPlain+'%',
        tone:viaPlain?'need':'quiet'});
    }
    if(adjustedFuture) items.push('Futures · '+kindWord(now.futureKind.kind)+'. The feed carries queue classes for the futures and no signed rate, so its 25% rests on price following the queue alone.');
    if(kind) items.push('Class of the '+leg+' change · '+kindWord(kind.kind)+(kind.kind==='quiet'?' · no trade in the window, a valid zero':
      kind.kind==='unverified'?' · signed prints not published':kind.buy!=null?' · engine rates buy '+kind.buy+'/s, sell '+kind.sell+'/s, averaged with a ten-second half-life, may include older prints':'')+'.');
    if(names){
      labels=names.join(' · ');
      if(allPeers)common.labels=labels;
    }
    const futureText=common.future??=adjustedFuture===null?'missing':sign(adjustedFuture,0);
    items.push(`Direction-adjusted queue response · ${leg} ${heldOnly?'quote only':own===null?'missing':sign(own,0)} · futures ${futureText}.`,
      labels,'Target 40%, other premiums 35%, futures 25%. Measures change, so sustained imbalances can read zero. Volume cannot identify a particular fill or buyer.');
    const face=heldOnly?'Held quote only · peer and futures flow':own===null ? 'Waiting for queue history' : {aggression:own>0?'Buyers lifting the ask':own<0?'Sellers hitting the bid':'Call and put moved together',
      unverified:'Price followed, trades unproven',withdrawal:'Orders cancelled, not traded',build:'New orders, nothing traded',
      quiet:'No trades in ten seconds',absorption:kind?.against==='ask'?'Buying absorbed at the ask':'Selling absorbed at the bid'}[kind?.kind]||'No clear buyer or seller';
    const why = Math.round(v) > 0 ? 'Supportive queues' : Math.round(v) < 0 ? 'Opposing queues' : 'No net confirmation';
    const scope=`${count}/${slots} other premiums`;
    const target=own===null ? unavailable : `${leg} bid ${bidChange} over ${Math.round(now.t-old.t)}s.`;
    const detail=`${target} ${scope} matched. Futures ${adjustedFuture==null?'unavailable':'matched'}. ${size}`;
    meta.value=Math.max(-100,Math.min(100,v)) || 0;meta.quality=Math.min(1,q);
    meta.reason=why;meta.detail=detail;meta.face=face;meta.scope=scope;meta.overlap=.30*Math.min(pos,neg);
    return meta;
  }

  // Idea 4. Compare fixed pairs from independent REST snapshots. Aggregating
  // signed deltas before normalisation offsets migration within the band.
  // Net PE build relative to CE is an explicitly labelled positioning proxy.
  function net(position, base, k) {
    let n = 0, dc = 0, dp = 0, calls = 0, puts = 0, biggest = 0, label = '';
    let grossCE=0,grossPE=0;
    for (let i = -10; i <= 10; ++i) {
      const strike = k + i * step;
      const a = position.pairs.get(strike), b = base.pairs.get(strike);
      if (!a || !b) {
        if (!i) return null;
        continue;
      }
      n++;
      calls += b[0]; puts += b[1];
      dc += a[0] - b[0]; dp += a[1] - b[1];
      grossCE+=Math.abs(a[0]-b[0]);grossPE+=Math.abs(a[1]-b[1]);
      for (let j=0; j<2; ++j) {
        const change = a[j] - b[j];
        if (Math.abs(change) > Math.abs(biggest)) { biggest = change; label = strike + (j ? 'PE' : 'CE'); }
      }
    }
    return n >= 3 ? {n, dc, dp, calls, puts, biggest, label,
      offsetCE:(grossCE-Math.abs(dc))/2,offsetPE:(grossPE-Math.abs(dp))/2} : null;
  }

  // Residual IV change at one contract. A sign counts only when the smile
  // moving with the futures and the smile fixed by strike agree beyond the
  // spread allowance. Otherwise the futures move alone could set the sign.
  function ivResponse(a, b, old, strike, rr, shift) {
    if(!a || !b || ![a.iv,b.iv,a.vega,b.vega].every(positive) || !finite(shift)) return null;
    const moved=drift(old,strike,rr,shift);
    if(moved===null) return null;
    const noise=.5*((a.ask-a.bid)/a.vega+(b.ask-b.bid)/b.vega)+.01;
    const fixed=a.iv-b.iv, residual=fixed-moved;
    return {residual,fixed,noise,sign:residual>noise&&fixed>noise?1:residual<-noise&&fixed<-noise?-1:0};
  }

  // One class per contract and poll interval. The premium and IV are those
  // frozen with each receipt. The class is a reading "consistent with" the
  // two changes. It never identifies a writer, a buyer or a motive.
  // docs/183 H-04. Net first, then the weights. For each right:
  //   raw net   = sum of the matched changes
  //   weighted  = sum of weight x change, weight 1, 1/2 or 0 per contract
  //   counted   = weighted, limited to the raw net: zero when the raw net is
  //               zero or points the other way, never larger than the raw net
  //   residual  = weighted - counted. It can only arise where offsetting
  //               strikes carry unequal weights. Shown, never scored.
  // Each row keeps weight x change x (counted / weighted), so the Counted
  // column adds up to the scored change. A change under 0.1% of its own
  // starting OI is too small to class. Under D229 only corroborated changes
  // score. The earlier half-weight proxy is kept only for older sessions.
  const oiClass={'1,1':'Long build-up','1,-1':'Short build-up','-1,1':'Short covering','-1,-1':'Long unwinding'};
  function qualify(current, prior, k, strict) {
    if(current.audit?.from===prior.stamp && current.audit.strict===strict && current.audit.center===k) return current.audit;
    const m1=current.mark, m0=prior.mark;
    // Premiums frozen on either side of a stream break are not compared.
    const broken=!!(m1&&m0&&m1.epoch!==m0.epoch), paired=!!(m1&&m0)&&!broken;
    const shift=paired&&positive(m1.forward)&&positive(m0.forward)?m1.forward-m0.forward:null;
    const rows=[], count={confirmed:0,proxy:0,aside:0,seen:0,small:0};
    const tally=()=>({base:0,up:0,down:0,weighted:0,full:0,half:0,none:0});
    const side={CE:tally(),PE:tally()};
    let calls=0, puts=0;
    for(let i=-10;i<=10;++i){
      const strike=k+i*step, a=current.pairs.get(strike), b=prior.pairs.get(strike);
      if(!a||!b) continue;
      calls+=b[0]; puts+=b[1];
      for(const [j,rr] of [[0,'CE'],[1,'PE']]){
        const d=a[j]-b[j], leg=strike+rr;
        const x=paired?m1.rows.get(leg):null, y=paired?m0.rows.get(leg):null;
        const seen=!!(x&&y&&sameInstrument(x,y));
        // `dir` is the direction that may be classed. Zero for no change and
        // for a change too small to class.
        const small=d!==0&&Math.abs(d)<.001*b[j];
        const dir=small?0:Math.sign(d);
        const row={leg,strike,rr,d,base:b[j],dir,small,seen,mid:null,through:null,prem:null,iv:null,ivSign:null,
          volume:null,cls:'',w:strict?0:.5,counted:0,checks:null,cover:null};
        if(seen){
          row.mid=((x.bid+x.ask)-(y.bid+y.ask))/2;
          const noise=(x.ask-x.bid+y.ask-y.bid)/4+.05;
          row.prem=row.mid>noise?1:row.mid<-noise?-1:0;
          row.through=x.bid>y.ask?'ask':x.ask<y.bid?'bid':null;
          const iv=m1.greeks&&m0.greeks?ivResponse(x,y,m0,strike,rr,shift):null;
          if(iv){row.iv=iv.residual;row.ivSign=iv.sign;}
          if(units(x.ttq)&&units(y.ttq)&&x.ttq>=y.ttq) row.volume=x.ttq-y.ttq;
        }
        // The premium qualifies the assumed sign. It never adds a vote of its
        // own: full weight when premium and residual IV both moved as writing
        // or covering would move them, none when both moved the other way.
        const own=seen&&row.prem&&row.ivSign===row.prem?row.prem:0;
        if(dir&&own) row.w=own*dir<0?1:0;
        row.cls=!d?'No OI change':small?(d>0?'OI up':'OI down')+' · under 0.1% · too small to class':
          !seen?(dir>0?'OI up':'OI down')+' · no premium here':
          !row.prem?(dir>0?'OI up':'OI down')+' · premium flat':oiClass[dir+','+row.prem];
        if(dir<0&&seen){
          const c=[true,row.through==='ask',row.ivSign===null?null:row.ivSign>0,
            shift===null?null:shift*(rr==='CE'?1:-1)>=step/10];
          row.checks=c.filter(v=>v===true).length;
          row.cover=row.prem<0?'premium down':row.ivSign<0?'IV residual down':
            row.checks>=3&&row.prem>0?'plausible':'weak';
        }
        if(d){count[row.w===1?'confirmed':row.w?'proxy':'aside']++;count.seen+=Number(seen);count.small+=Number(small);}
        const x1=side[rr];
        x1.base+=b[j];
        if(d>0) x1.up+=d; else x1.down-=d;
        x1.weighted+=row.w*d;
        x1[row.w===1?'full':row.w?'half':'none']+=Math.abs(d);
        rows.push(row);
      }
    }
    const sum={};
    for(const rr of ['CE','PE']){
      const x=side[rr];
      x.gross=x.up+x.down;x.net=x.up-x.down;x.offset=Math.min(x.up,x.down);
      x.counted=x.net*x.weighted>0?Math.sign(x.net)*Math.min(Math.abs(x.net),Math.abs(x.weighted)):0;
      x.residual=x.weighted-x.counted;
      x.keep=x.weighted?x.counted/x.weighted:0;
      sum[rr]=x.counted;
    }
    for(const row of rows) row.counted=row.w*row.d*side[row.rr].keep||0;
    const lean=calls&&puts?Math.sign(sum.PE/puts-sum.CE/calls):0;
    // These rankings use only the frozen legs of this exact poll pair.
    // The held contract, age and directional wording are still set per reading.
    const drops=rows.filter(r=>r.cover);
    const best=drops.filter(r=>r.cover==='plausible'||r.cover==='weak').sort((x,y)=>y.checks-x.checks||x.d-y.d)[0];
    const conflicts=drops.filter(r=>r.cover!=='plausible'&&r.cover!=='weak').sort((x,y)=>x.d-y.d);
    const aside=rows.filter(r=>r.w===0&&r.dir>0&&r.prem===1&&r.ivSign===1).sort((x,y)=>y.d-x.d)[0];
    return current.audit={from:prior.stamp,strict,center:k,rows,sum,side,count,shift,paired,broken,lean,best,conflicts,aside,
      previous:prior.audit?prior.audit.lean:null,marks:[m1?m1.t:null,m0?m0.t:null]};
  }

  function oiFacts(badges, record, ...tables) {
    return {badges, tables:tables.filter(Boolean), record};
  }

  function openInterest(s, side, polls) {
    if (s.pressure?.pair_skew_s > 5) return {...missing('Chain out of sync','Call and put receipts were over five seconds apart.'),
      facts:oiFacts([{text:'Call and put polls '+(+s.pressure.pair_skew_s).toFixed(1)+'s apart · limit 5s',tone:'need'}],
        {oi_polls:0,oi_skew_s:+s.pressure.pair_skew_s})};
    if (!polls[0]) return {...missing('Chain unavailable','Need a fresh, accepted chain for the same expiry.'),
      facts:oiFacts([{text:'No accepted poll within 135s · no OI reading',tone:'need'}],
        {oi_polls:0,oi_age_s:finite(s.pressure?.chain_age)?s.pressure.chain_age:null})};
    return polledInterest(s,side,polls);
  }
  function polledInterest(s,side,polls) {
    // Freeze the band at receipt. A later spot move cannot re-score an old poll.
    const [current, prior] = polls;
    const k=current.center;
    const skew=current.skew;
    const elapsed=Math.max(s.pressure.chain_age,s.published_s-current.stamp);
    const age = Math.round(elapsed), receipt = 'Chain received ' + age + 's ago' +
      (Number.isFinite(skew) ? ' · call and put receipts ' + skew.toFixed(2) + 's apart' : ' · leg timing unknown');
    // Freeze this context at receipt too. It must not add another OI vote.
    if (!current.levels) {
      const above=[],below=[];
      for (const [strike,v] of current.pairs) {
        if (!v || strike===current.ref || Math.abs(strike-k)>10*step || (strike-k)%step) continue;
        const before=prior?.pairs.get(strike);
        (strike>current.ref?above:below).push({strike,ce:v[0],pe:v[1],sum:v[0]+v[1],
          delta:before?v[0]+v[1]-before[0]-before[1]:null});
      }
      const top=a=>a.sort((x,y)=>y.sum-x.sum || Math.abs(x.strike-current.ref)-Math.abs(y.strike-current.ref)).slice(0,3);
      current.levels={above:top(above),below:top(below),ref:current.ref,expiry:s.w0};
    }
    const levels={...current.levels,age};
    if (repeatRule() && elapsed>=180) return {...missing('OI not updated','The broker has repeated the same open interest for '+age+'s.'),levels,
      facts:oiFacts([{text:'Same OI repeated for '+age+'s · no OI reading',tone:'need'}],{oi_polls:polls.length,oi_age_s:age})};
    if (!prior) return {...missing('One chain only', receipt + '. Waiting for another independent observation.'),levels,
      facts:oiFacts([{text:'One poll only · '+age+'s old · waiting for the next',tone:'need'}],{oi_polls:1,oi_age_s:age})};
    // Every accepted REST receipt creates a new object. Its strike map,
    // centre and predecessor list never change, even on an echoed stamp.
    // Cache numbers and text only, without linking to older poll objects.
    if(current.netChange===undefined)current.netChange=net(current,prior,k);
    const change=current.netChange;
    const duration = Math.round(current.stamp - prior.stamp);
    const priorAge = Math.round(elapsed + current.stamp - prior.stamp);
    const timing={text:'Polls '+duration+'s apart · latest '+age+'s old'+(elapsed>90?' · fading':''),tone:elapsed>90?'need':'quiet'};
    if (!change) return {...missing('Too few matched strikes', 'Need both sides at ' + k + ' and two nearby strikes across both updates.'),levels,
      facts:oiFacts([timing,{text:'Too few strikes in both polls around '+k,tone:'need'}],
        {oi_polls:polls.length,oi_age_s:age,oi_prior_age_s:priorAge,oi_interval_s:duration})};
    const {n, dc, dp, calls, puts, biggest, label} = change;
    // Net within each side FIRST to remove same-side strike migration.
    // Separate call and put contributions share a single saturating scale.
    const direction=side==='CE'?1:-1;
    const strict=strictEvidence(s), audit=qualify(current,prior,k,strict);
    const score=(c,p)=>{
      const gross=Math.abs(c)+Math.abs(p);
      return {c,p,scale:gross?100*Math.tanh(10*gross)/gross:0};
    };
    // The old rule, kept for the record only: every change at full weight.
    const proxy=score(-direction*dc/calls,direction*dp/puts);
    const used=score(-direction*audit.sum.CE/calls,direction*audit.sum.PE/puts);
    const {c:ce,p:pe,scale}=used;
    const v=(ce+pe)*scale;
    // A confirmed minority cannot claim full coverage of all changed contracts.
    const moved=audit.side.CE.gross+audit.side.PE.gross;
    const corroboration=moved?(audit.side.CE.full+audit.side.PE.full)/moved:1;
    const q=n/21*Math.min(1,(180-elapsed)/90)*(strict?corroboration:1);
    const scope=n+'/21 strikes';
    const items = [receipt+' · '+s.w0+' expiry · '+scope+' matched around '+k+'.',
      `Call change ${sign(100*dc/calls,2)}%, put change ${sign(100*dp/puts,2)}% of their own starting OI.`,
      label ? 'Largest change · ' + label + ' ' + sign(biggest,0) + '.' : 'No change at matched strikes.'];
    const sides=audit.side, left=['CE','PE'].filter(rr=>Math.abs(sides[rr].residual)>1e-9);
    if(change.offsetCE || change.offsetPE)
      items.push('Offsetting changes across matched strikes · CE '+change.offsetCE+' / PE '+change.offsetPE+
        '. Same-side changes are netted first, so these amounts cancel: the counted change is never larger than the raw net and is zero when the raw net is zero. Ownership and migration are unknown.');
    for(const rr of left)
      items.push(rr+' · raw net '+sign(sides[rr].net,0)+' · after weights '+sign(sides[rr].weighted,0)+' · counted '+sign(sides[rr].counted,0)+
        '. The residual of '+sign(sides[rr].residual,0)+' exists only because offsetting strikes are confirmed unequally. It is shown and not scored.');
    if(current.windowText===undefined){
      const windows = [];
      for (const minutes of [3, 5, 15, 30, 60]) {
        const baseline = polls.find(r => Math.abs(current.stamp - r.stamp - minutes * 60) <= 45);
        const diff = baseline && net(current, baseline, k);
        if (diff) windows.push(Math.round((current.stamp - baseline.stamp) / 60) + 'm ' + sign(diff.dc,0) + ' / ' + sign(diff.dp,0));
      }
      current.windowText=windows.join(' · ');
    }
    if (current.windowText) items.push('Other windows · CE / PE · display only, no points · ' + current.windowText);
    const {count}=audit;
    items.push(`Counted · ${count.confirmed} changes in full, ${count.proxy} at half weight, ${count.aside} set aside. `+
      `The unqualified positioning proxy would read ${sign((proxy.c+proxy.p)*proxy.scale,1)}. ${q?'This reading is '+sign(v,1)+'.':'No corroborated reading.'}`);
    if(strict) items.push('Only changes of at least 0.1% with both premium and residual IV corroboration count. The matched-strike and freshness budget is scaled by the corroborated share of changed OI. Calls and puts are polled separately. OI cannot identify a writer or roll.');
    else items.push('Positioning proxy only. Relative put additions or call reductions favour calls in this model. A change counts in full only where that contract’s own premium and residual IV both moved the way writing or covering would move them, at half weight where that is unknown or the change is under 0.1% of its own OI, and not at all where both moved the other way. The weighted total of a side is then limited to that side’s raw net change. Calls and puts are polled separately. OI cannot identify a writer or a roll.');
    const overlap=ce*pe<0?12*q*Math.min(Math.abs(ce),Math.abs(pe))*scale/100:0;
    // One table row per contract. Strikes without a premium are summed by
    // right, so the Counted column adds up to the scored change exactly.
    const held=s.pos?s.pos.strike+s.pos.rr:null;
    if(!audit.table || audit.held!==held){
      audit.held=held;
      const cells=r=>[r.leg+(r.leg===held?' · held':''),sign(r.d,0),sign(100*r.d/r.base,2)+'%',
        r.seen?sign(r.mid,2)+(r.through?' · through prior '+r.through:''):null,
        r.iv===null?null:sign(r.iv,2)+(r.ivSign?'':' · within noise'),r.volume,r.cls,
        r.checks===null?null:r.checks+'/4'+(r.cover==='plausible'||r.cover==='weak'?'':' · conflict'),
        !r.d?null:r.w===1?'×1 confirmed':r.w?'×½ proxy':'×0 set aside',r.d?r.counted:null];
      const rows=[],rest={CE:[0,0,0,0],PE:[0,0,0,0]};
      for(const r of audit.rows){
        if(r.seen||r.leg===held||(r.leg===label&&r.dir)) rows.push(cells(r));
        else{const x=rest[r.rr];x[0]++;x[1]+=r.d;x[2]+=r.base;x[3]+=r.counted;}
      }
      for(const rr of ['CE','PE']) if(rest[rr][0])
        rows.push(['Other '+rest[rr][0]+' strikes · '+rr,sign(rest[rr][1],0),sign(100*rest[rr][1]/rest[rr][2],2)+'%',
          null,null,null,'OI only · no premium in the feed',null,strict?'×0 set aside':'×½ proxy',rest[rr][3]]);
      audit.recon={title:'How the OI score is built · net first, then the weights',
        note:'Gross moved − 2 × offsetting = raw net, ignoring sign. After weights − residual = counted. Counted is never larger than the raw net and is zero when the raw net is zero or points the other way. A residual arises only where offsetting strikes are confirmed unequally. '+
          'Score for a call = 100 × tanh(10 × (|call %| + |put %|)) × (put % − call %) ÷ (|call %| + |put %|) on the counted % of starting OI. A put reads the negative.',
        head:['Side','Starting OI','Gross moved','Offsetting','Raw net','After weights','Residual · not scored','Counted','Counted %'],
        rows:['CE','PE'].map(rr=>{const x=sides[rr];
          return [rr,x.base,x.gross,x.offset,x.net,x.weighted,x.residual,x.counted,100*x.counted/x.base];})};
      audit.table={title:'OI change with premium response · one class per contract · polls '+duration+'s apart',
        note:'Classes are readings consistent with the two changes, never facts about a writer. Premium, IV and volume exist only for ATM ±2 strikes, frozen when each poll arrived. '+
          (audit.paired?'Futures '+(audit.shift===null?'move unknown':sign(audit.shift)+' pts')+' between the polls.':
            audit.broken?'The feed was interrupted between the polls, so no premium is matched across the break.':'A poll was first seen over 5s late, so no premium is matched.')+
          ' Each OI change is counted once, here. Counted ΔOI is weight × ΔOI after the side’s raw-net limit, and adds up to the scored change.',
        head:['Contract','ΔOI','ΔOI %','Premium Δ ₹','IV residual','Volume','Consistent with','Covering checks','Counted','Counted ΔOI'],rows};
    }
    const name=rr=>rr==='CE'?'call':'put', tone=good=>good?'plus':'minus';
    const {best,conflicts,aside}=audit;
    const badges=[timing];
    // The receipt is new, the figures are not: say their true age (docs/194 part 9). The points are not touched.
    const sameS=current.same==null?0:Math.round(s.published_s-current.same), figures=sameS||age;
    const since=n=>n<120?n+' s':Math.round(n/60)+' min';
    if(sameS) badges.unshift({text:'Broker repeated the same figures · they are '+since(sameS)+' old',tone:'need'});
    const oi={calls:dc,puts:dp,ageS:figures,sameS,confirmed:count.confirmed>0,
      line:(sameS?'Same figures for '+since(sameS):
        (!dc&&!dp?'No change in open interest':dp===dc?'Both sides moved alike':dc>0||dp>0?(dp>dc?'Puts':'Calls')+' added more':(dc<dp?'Calls':'Puts')+' closed more')+
        ' · '+since(figures)+' ago')+(count.confirmed||!dc&&!dp?'':' · unconfirmed')};
    if(best) badges.push({text:(best.cover==='plausible'?'Short covering signs at ':'Weak covering signs at ')+best.leg+' ('+best.checks+' of 4 checks)',
      tone:best.cover==='plausible'?tone(best.rr===side):'quiet'});
    for(const r of conflicts.slice(0,2)) badges.push({text:'Conflict: '+r.leg+' OI down, '+r.cover,tone:'need'});
    if(aside) badges.push({text:aside.leg+' OI up with premium and IV up · not read as writing',tone:'quiet'});
    const changed=count.confirmed+count.proxy+count.aside;
    const share=x=>moved?+(100*(sides.CE[x]+sides.PE[x])/moved).toFixed(1):null;
    // Chain availability (the strike count) is one thing. How much of the
    // change the contract's own premium and IV corroborate is another.
    badges.push(!changed?{text:'No OI change at the matched strikes',tone:'quiet'}:
      {text:'Corroborated '+count.confirmed+' of '+changed+' changed legs · '+Math.round(share('full'))+'% of changed OI'+(count.proxy===changed?' · all proxy':count.aside===changed?' · all set aside':''),
        tone:count.confirmed?'quiet':'need'});
    for(const rr of left) badges.push({text:(rr+' residual '+sign(sides[rr].residual,0)+' from unequal confirmation · not scored').slice(0,72),tone:'need'});
    badges.push({text:'Counted '+count.confirmed+' in full · '+count.proxy+' half (proxy) · '+count.aside+' set aside',tone:'quiet'});
    if(audit.broken) badges.push({text:'Feed break between these polls · premium not matched across it',tone:'need'});
    else if(!audit.paired) badges.push({text:'No premium matched to these polls · positioning proxy only',tone:'need'});
    else if(audit.shift!==null) badges.push({text:'Futures '+sign(audit.shift)+' pts between polls',tone:'quiet'});
    if(audit.previous!==null && audit.lean) badges.push(audit.previous===audit.lean?
      {text:'Same lean as the previous poll interval',tone:'quiet'}:{text:'Lean differs from the previous poll interval',tone:'need'});
    const record={oi_polls:polls.length,oi_age_s:age,oi_prior_age_s:priorAge,oi_interval_s:duration,
      oi_skew_s:Number.isFinite(skew)?skew:null,oi_strikes:n,oi_dc:dc,oi_dp:dp,
      oi_fut_move:audit.shift,oi_value:strict&&!q?null:+v.toFixed(2),oi_proxy_value:+((proxy.c+proxy.p)*proxy.scale).toFixed(2),
      oi_confirmed:count.confirmed,oi_half:count.proxy,oi_set_aside:count.aside,oi_premium_seen:count.seen,
      oi_cover_leg:best?best.leg:null,oi_cover_checks:best?best.checks:null,oi_conflicts:conflicts.length,
      oi_lean_ce:audit.lean,oi_prev_lean_ce:audit.previous,
      oi_offset_ce:sides.CE.offset,oi_offset_pe:sides.PE.offset,
      oi_weighted_ce:sides.CE.weighted,oi_weighted_pe:sides.PE.weighted,
      oi_counted_ce:sides.CE.counted,oi_counted_pe:sides.PE.counted,
      oi_residual_ce:sides.CE.residual,oi_residual_pe:sides.PE.residual,
      oi_changed:changed,oi_small:count.small,
      oi_corrob_pct:share('full'),oi_proxy_pct:share('half'),oi_aside_pct:share('none'),
      oi_marks:audit.paired?'paired':audit.broken?'break':'late'};
    const details={scope,face:oi.line,overlap,levels,
      facts:{...oiFacts(badges.slice(0,10),sameS?{...record,oi_same_s:sameS}:record,audit.table,audit.recon),oi}};
    if(!q && strict) return {...missing('OI change unconfirmed','No changed leg qualifies. OI remains visible as context only.',items),...details};
    return {...reading(v,q,Math.round(v) === 0 ? 'Balanced change' : v > 0 ? 'Supportive OI change' : 'Opposing OI change',
      `Across ${scope} over ${duration}s, call OI ${sign(dc,0)} and put OI ${sign(dp,0)}. ${receipt}.`+
        (sameS?' The broker has sent the same figures again: they are '+since(sameS)+' old.':''),items),...details};
  }

  // Idea 6. Test a short strangle against an iron condor on the same expiry.
  // Compare the two wings after stripping the common ATM IV move. The input
  // is change in the SHAPE of the IV surface, never queue, price trend or OI.
  // IV is published in percentage points, vega in rupees per point.
  // Remove the effect of translating the prior local IV smile with the forward.
  // Quadratic interpolation from adjacent same-right observations. Never carry
  // a local estimate farther than one strike. No claim of a fitted vol surface.
  function drift(old, strike, rr, shift) {
    if(!shift) return 0;
    const iv=i=>{
      const r=old.rows.get((strike+i*step)+rr);
      return quote(r) && positive(r.iv) && positive(r.vega) ? r.iv : null;
    };
    const center=iv(0), x=-shift/step;
    if(center===null || Math.abs(x)>1) return null;
    for(const [i,j] of [[-1,1],[-1,-2],[1,2]]){
      const a=iv(i), b=iv(j);
      if(a===null||b===null) continue;
      return (a-center)*x*(x-j)/(i*(i-j))+(b-center)*x*(x-i)/(j*(j-i));
    }
    return null;
  }

  // Idea 6 context. Hypothetical short structures marked on the observed
  // quotes of the last minute. Display only, no points. No seller, position
  // or motive is observed, and none is claimed.
  // Ten fixed positions, from ATM - 2 strikes to ATM + 2, call then put.
  // Compile only the offsets and quantities. Quotes belong to one reading.
  const legSlot=(n,j)=>2*(n+2)+j;
  const templates=[
    ['Short call',[[0,'CE',-1]]],['Short put',[[0,'PE',-1]]],
    ['Straddle',[[0,'CE',-1],[0,'PE',-1]]],
    ['Strangle',[[-1,'PE',-1],[1,'CE',-1]]],
    ['Call credit spread',[[0,'CE',-1],[1,'CE',1]]],
    ['Put credit spread',[[0,'PE',-1],[-1,'PE',1]]],
    ['Iron condor',[[-2,'PE',1],[-1,'PE',-1],[1,'CE',-1],[2,'CE',1]]],
    ['Iron butterfly',[[-1,'PE',1],[0,'PE',-1],[0,'CE',-1],[1,'CE',1]]],
    ['Call ratio 1×2',[[0,'CE',1],[1,'CE',-2]]],
    ['Put ratio 1×2',[[0,'PE',1],[-1,'PE',-2]]],
    ['Asymmetric short strangle',[[0,'PE',-1],[2,'CE',-1]]],
    ['Delta-hedged straddle',[[0,'CE',-1],[0,'PE',-1]]]
  ].map(([name,list])=>[name,list.map(([n,rr,q])=>[legSlot(n,rr==='CE'?0:1),q])]);
  // Exchange wall clock (IST) of a publication second, for dated intervals.
  const clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
  // docs/183 H-05. Two statements, never merged.
  //  Chain stress across strikes   which short legs turned dearer along the
  //                                futures move, and in what order. Any strikes.
  //  Covering consistent with the evidence at ONE contract   the same strike
  //                                must itself show the quote through the earlier
  //                                ask, residual IV up, an OI fall dated after
  //                                its stress was first seen, and stress at
  //                                both of the last two 15-second checkpoints.
  // Neither earns points. Neither observes a seller. The chain is polled no
  // faster than every 90 seconds (config.CHAIN_POLL_S) and this window is 60
  // seconds, so on the live feed the OI fall is normally "may predate the
  // stress" and the second statement is withheld. That is the honest reading
  // of what a 90-second poll can date.
  // Only the tone of a badge or two depends on the side, so the story is told once per
  // publication. Each side gets its own badge list and record: pressure() adds to both.
  function story(now, old, path, polls, side, told) {
    told.facts??=tell(now,old,path,polls,told.wings?.ivs);
    const {facts,hit}=told.facts, tone=hit===side?'plus':'minus';
    return {badges:facts.badges.map(b=>b.tone==='side'?{text:b.text,tone}:b),record:{...facts.record},tables:facts.tables};
  }
  function tell(now, old, path, polls, ivs) {
    const k=now.atm, span=Math.round(now.t-old.t);
    const move=positive(now.forward)&&positive(old.forward)?now.forward-old.forward:null;
    // Empty string: a known move too small to test. null: no futures midpoint.
    const hit=move===null?null:move>=step/10?'CE':move<=-step/10?'PE':'';
    const [current,prior]=Array.isArray(polls)?polls:[];
    // A poll change belongs to this minute only if the newer poll arrived in it.
    const polled=!!(current&&prior&&current.stamp>old.t&&current.stamp<=now.t);
    const slots=new Array(10);
    for(let n=-2;n<=2;n++) for(let j=0;j<2;j++){
      const rr=j===0?'CE':'PE';
      const strike=k+n*step, leg=strike+rr, a=now.rows.get(leg), b=old.rows.get(leg);
      if(!quote(a)||!quote(b)||!sameInstrument(a,b)) continue;
      const noise=(a.ask-a.bid+b.ask-b.bid)/2+.05, ask=a.ask-b.ask, stressed=ask>noise;
      // The first stressed checkpoint counts only if every earlier one was seen.
      // The last checkpoint is the matched quote above. Even after an
      // earlier onset or a gap, the 15s checkpoint still determines held.
      let onset=null, known=true, held=null;
      for(let i=0;i<3;i++){
        const f=path[i],r=f&&f.t>=old.t&&f.t<=now.t?f.rows.get(leg):null;
        if(!quote(r)||!sameInstrument(r,b)){known=false;continue;}
        const stress=r.ask-b.ask>(r.ask-r.bid+b.ask-b.bid)/2+.05;
        if(known && onset===null && stress)onset=i;
        if(i===2)held=stress&&stressed;
      }
      if(known && onset===null && stressed)onset=3;
      const x=polled?current.pairs.get(strike):null, y=polled?prior.pairs.get(strike):null;
      const oi=x&&y?x[j]-y[j]:null;
      // The OI change happened somewhere between the two receipts. It is dated
      // after this leg's stress only when the older receipt is no earlier than
      // the checkpoint where the stress was first seen. An unseen start, or an
      // older receipt before it, leaves the timing ambiguous.
      const timing=oi===null?null:onset!==null&&prior.stamp>=(onset===3?now:path[onset]).t?'after':'ambiguous';
      const iv=ivs?.get(leg)??null;
      const lifted=a.bid>b.ask;
      const row={leg,strike,rr,ask,bid:a.bid-b.bid,noise,stressed,lifted,iv,onset,held,oi,timing,here:0,
        volume:units(a.ttq)&&units(b.ttq)&&a.ttq>=b.ttq?a.ttq-b.ttq:null,delta:b.delta};
      slots[legSlot(n,j)]=row;
    }
    // The order a futures move reaches short legs: calls from the lowest
    // strike up on a rise, puts from the highest strike down on a fall.
    // Visit stressed legs in that order once. Keep the original first-best
    // tie break, names and conflict order. Later gaps cannot revoke the
    // order established at the last stressed leg.
    let order=null, hot=0, best=null, down=false, sameLeg=false;
    let ivOpposed=false, oiOpposed=false;
    const opposed=[], names=[], lifted=[], rising=[], dated=[], persistent=[];
    if(hit){
      let gap=false, skipped=false, unknown=false, reversed=false, previous=null;
      for(let n=-2;n<=2;n++){
        const x=slots[hit==='CE'?legSlot(n,0):legSlot(-n,1)];
        if(!x){gap=true;continue;}
        if(!x.stressed){skipped=true;continue;}
        hot++;
        if(x.onset===null)unknown=true;
        else if(previous!==null && x.onset<previous)reversed=true;
        previous=x.onset;
        if(hot>=2)order=gap?null:skipped?false:unknown?null:!reversed;
        names.push(x.leg);
        if(x.lifted){lifted.push(x.leg);x.here++;}
        if(x.iv?.sign>0){rising.push(x.leg);x.here++;}
        if(x.oi<0){
          down=true;
          if(x.timing==='after'){dated.push(x.leg);x.here++;}
          if(x.lifted && x.iv?.sign>0 && x.held===true)sameLeg=true;
        }
        if(x.held===true){persistent.push(x.leg);x.here++;}
        if(x.oi>0){oiOpposed=true;opposed.push(x.leg+' OI up');}
        if(x.iv?.sign<0){ivOpposed=true;opposed.push(x.leg+' IV residual down');}
        if(!best||x.here>best.here)best=x;
      }
    }
    // The earlier rule, kept for the record only: each check could be met by
    // a different strike. Unknown checks never count as passes.
    const anyPassed=Number(!!hit)+Number(hot>0)+Number(order===true)+Number(lifted.length>0)+
      Number(rising.length>0&&!ivOpposed)+Number(down&&!oiOpposed)+Number(persistent.length>0);
    const moveText=move===null?null:sign(move);
    const list=legs=>legs.join(', ')||'None';
    const datedDrop=!best||best.oi===null?null:best.oi<0?(best.timing==='after'?true:null):false;
    const checks=[
      ['a futures midpoint move of 5+ points',hit===null?null:!!hit,move===null?'No futures midpoint':'Futures mid '+moveText],
      ['a dearer short leg on that side',hit?hot>0:null,hit?list(names):'Not tested'],
      ['stress in strike order',order,order===null?'Not known':order?'In order':'Out of order'],
      ['quote through the earlier ask',best?.lifted??null,list(lifted)],
      ['residual IV up',best?.iv?best.iv.sign>0:null,list(rising)],
      ['OI down after its stress was seen',datedDrop,list(dated)],
      ['stress at the last two 15s checkpoints',best?.held??null,list(persistent)]];
    const passed=checks.filter(c=>c[1]===true).length;
    const words=passed===checks.length&&!opposed.length;
    // Split: the earlier rule passes, yet no one stressed contract shows the
    // quote move, the IV rise, an OI fall and the persistence together.
    const split=anyPassed===checks.length&&!sameLeg;
    let stressed=0, marked=0;
    const rows=templates.map(([name,list])=>{
      for(const [i] of list)if(!slots[i])return [name,null,'Missing leg',null,null];
      let pnl=0, risk=0, net=0;
      for(const [i,q] of list){
        const x=slots[i];
        pnl+=q*(q<0?x.ask:x.bid);risk+=Math.abs(q)*x.noise;net+=q*x.delta;
      }
      if(name==='Delta-hedged straddle'){
        if(!finite(net)||move===null) return [name,null,'Needs delta and futures',null,null];
        pnl-=move*net;
      }
      marked++;
      if(pnl>=-risk) return [name,sign(pnl,2),pnl>risk?'Eased':'Within spread',null,null];
      stressed++;
      const against=[];
      let onPath=false;
      for(const [i,q] of list){
        if(q>0) continue;
        const x=slots[i];
        if(x.stressed){
          onPath=onPath||x.rr===hit;
          if(hit!==null&&x.rr!==hit) against.push(x.leg+(hit?' dearer against the futures move':' dearer without a futures move'));
          if(x.oi>0) against.push(x.leg+' OI up');
          if(x.iv&&x.iv.sign<0) against.push(x.leg+' IV residual down');
        }else if(x.rr===hit) against.push(x.leg+' not dearer');
      }
      return [name,sign(pnl,2),'Stressed',against.join(', ')||'None seen',
        !onPath?null:order===null?'Not known':order?'Yes':'No'];
    });
    const label=['45s ago','30s ago','15s ago','now'];
    const between=polled?clock(prior.stamp)+'–'+clock(current.stamp):null;
    // The slots already follow strike then right. Skip missing observations
    // without building a second map of the same ten contracts.
    const detail=slots.filter(Boolean).map(x=>[x.leg,sign(x.ask,2),x.lifted?'Yes':'No',
      !x.iv?null:sign(x.iv.residual,2)+(x.iv.sign?'':' · within noise'),x.oi===null?null:sign(x.oi,0),
      !x.stressed?'Not stressed':x.onset===null?'Stressed · start not seen':label[x.onset],
      x.held===null?null:x.held?'Yes':'No',
      x.oi===null?null:between+(!x.stressed||!x.oi?'':x.timing==='after'?' · after stress seen':' · may predate the stress'),
      x.volume,x.stressed&&x.rr===hit?x.here+'/4':null]);
    const who=hit==='CE'?'call':'put', tone='side';   // story() turns it into plus or minus
    const badges=[move===null?{text:'No futures midpoint · seller templates cannot be placed',tone:'need'}:
      hit?{text:'Futures mid '+moveText+' pts in '+span+'s · short '+who+' templates in the path',tone}:
      {text:'Futures mid '+moveText+' pts in '+span+'s · under 5, no squeeze test',tone:'quiet'},
      {text:stressed+' of '+marked+' seller templates stressed · templates, not positions',tone:'quiet'}];
    if(hit){
      if(hot) badges.push({text:'Chain stress across strikes: '+hot+' '+who+(hot>1?'s':'')+' dearer · '+
        (order===null?'order not known':order?'in order':'out of order'),tone:order?'quiet':'need'});
      badges.push(words?{text:'Covering consistent with the evidence at '+best.leg+' · 7 of 7',tone}:
        passed===checks.length?{text:'Covering not shown · opposing evidence at another strike',tone:'need'}:
        {text:'Covering not shown'+(best?' · '+best.leg+' has ':' · ')+passed+' of 7 checks',tone:'need'});
      if(split) badges.push({text:'Evidence split across strikes · no one contract has it all',tone:'need'});
      if(best&&best.oi<0) badges.push(best.timing==='after'?
        {text:'OI fell '+between+' · after the stress was seen',tone:'quiet'}:
        {text:'OI fell '+between+' · may predate the stress',tone:'need'});
      const failed=[...checks.filter(c=>c[1]===false).map(c=>'no '+c[0]),...opposed];
      const blank=checks.filter(c=>c[1]===null).map(c=>c[0]);
      if(failed.length) badges.push({text:('Against: '+failed.join(', ')).slice(0,72),tone:'need'});
      if(blank.length) badges.push({text:('Not known: '+blank.join(', ')).slice(0,72),tone:'quiet'});
    }
    const record={sell_fut_move:move,sell_span_s:span,sell_side:hit===null?null:hit||'none',
      sell_templates_stressed:stressed,sell_templates_marked:marked,sell_checks:passed,sell_checks_of:checks.length,
      sell_order:order===null?null:Number(order),sell_possible_covering:Number(words),sell_stressed_legs:hot,
      sell_poll_in_window:Number(polled),
      sell_cover_leg:best?best.leg:null,sell_checks_any:anyPassed,sell_split:Number(split),sell_opposed:opposed.length,
      sell_oi_from:polled?prior.stamp:null,sell_oi_to:polled?current.stamp:null,
      sell_oi_timing:best?best.timing:null};
    const state=v=>v===null?'Not known':v?'Yes':'No';
    return {hit,facts:{badges,record,tables:[
      {title:'Hypothetical seller structures at '+k+' · observed close-out change over '+span+'s',
        note:'Templates, not observed positions. A short leg is closed at the ask and a long leg at the bid, at both ends. Stressed means a loss larger than the spreads of its legs. The covering statement needs all seven checks, the last four at one contract.',
        head:['Structure','₹ per unit','State','Contradicting legs','Strike order ok?'],rows},
      {title:'Short-leg evidence by contract · '+span+'s',
        note:'OI is the latest poll change and appears only when the newer poll arrived inside this window. Both poll times are shown. A fall counts for the covering statement only when the older poll is no earlier than the checkpoint where that leg’s stress was first seen. '+
          'A bid above the earlier ask is a quote move, not a trade. Volume is the contract’s traded quantity in the window and cannot be tied to that move. Stress is sampled at 15s checkpoints. Movement between them is unseen. OI is scored in the open-interest row, never here.'+
          (polled&&current.stamp-prior.stamp>now.t-old.t?' These two polls are '+Math.round(current.stamp-prior.stamp)+'s apart, longer than this '+span+'s window, so the fall cannot be dated inside it.':''),
        head:['Contract','Ask Δ ₹','Quote through earlier ask','IV residual','OI Δ','Stress first seen','At last two 15s checkpoints','OI polls','Volume','Own checks'],rows:detail},
      {title:'Seven checks · chain stress across strikes, then one contract'+(best?' · '+best.leg:''),
        note:'The first three describe the chain. The last four must all hold at the one contract named. Direction is the futures midpoint. There is no independent spot confirmation. No points.',
        head:['Check','Seen at',best?'At '+best.leg:'At one contract'],
        rows:checks.map((c,i)=>[c[0],c[2],i<3?state(c[1]):state(c[1])+(i===5&&best&&best.oi<0&&best.timing!=='after'?' · timing ambiguous':'')])}]}};
  }

  // One 60-second IV observation per contract for both directions and the
  // seller table. The moving and fixed smiles share the same quote precision.
  // Keep individual responses even when the ATM pair cannot be scored.
  function measureWings(now, old) {
    const k=now.atm, shift=now.forward-old.forward, ivs=new Map();
    const pair=strike=>{
      let count=0, precision=0, move=0, fixed=0, vega=0, noise=0;
      for(const rr of ['CE','PE']){
        const leg=strike+rr, a=now.rows.get(leg), b=old.rows.get(leg);
        if(!quote(a)||!quote(b)||!sameInstrument(a,b))continue;
        const x=ivResponse(a,b,old,strike,rr,shift);
        if(!x)continue;
        ivs.set(leg,x);
        const w=1/(x.noise*x.noise);
        move+=w*x.residual;fixed+=w*x.fixed;vega+=w*b.vega;noise+=w*x.noise;precision+=w;count++;
      }
      return precision>0?{move:move/precision,fixed:fixed/precision,vega:vega/precision,noise:noise/precision,q:count/2}:null;
    };
    const center=pair(k);
    const pairs=[step,2*step].map(distance=>({distance,upper:pair(k+distance),lower:pair(k-distance)}));
    if(!center)return {ivs};
    const run=(field,lines)=>{
      let scored=0;
      const cost=x=>x && ({v:x.vega*(x[field]-center[field]),risk:x.vega*(x.noise+center.noise),q:x.q});
      const excess=(x,wing)=>{
        const v=x.v-(wing?.v??0);
        return Math.sign(v)*Math.max(0,Math.abs(v)-x.risk-(wing?.risk??0));
      };
      let pos=0,neg=0,q=0;
      const bands=[];
      for(const {distance,upper,lower} of pairs){
        const high=cost(upper), low=cost(lower);
        if(!high || !low){lines?.push(`±${distance} · unmatched wing. No points allocated.`);continue;}
        // A one-sided wing is observable but earns no credit. Count the ATM pair once.
        if(!scored) scored=2*center.q;
        scored+=2*(high.q+low.q);
        const weight=.5*center.q*Math.min(high.q,low.q);
        const h=excess(high),l=excess(low);
        const total=Math.abs(h)+Math.abs(l);
        const unit=total?weight*Math.tanh(total/Math.max(.10,high.risk+low.risk))/total:0;
        pos+=unit*(Math.max(0,h)+Math.max(0,-l));
        neg+=unit*(Math.max(0,-h)+Math.max(0,l));q+=weight;
        if(!lines)continue;
        bands.push({high,low});
        lines.push(`±${distance} short strangle · higher / lower strike residual ₹${h.toFixed(2)} / ₹${l.toFixed(2)} beyond spread uncertainty.`);
      }
      if(bands.length===2){
        const [inner,outer]=bands;
        const hedge=excess(inner.high,outer.high)-excess(inner.low,outer.low);
        lines.push(`Iron condor · difference between the two hypothetical credit spreads ₹${sign(hedge,2)}. Same legs, no additional points.`);
      }
      return {scored,pos,neg,q};
    };
    const lines=[],moving=run('move',lines);
    return {ivs,center,moving,lines,fixed:moving.q?run('fixed'):null};
  }

  function pressure(now, side, old, path, polls, told, slim) {
    const k=now.atm;
    if(!old || !positive(k))
      return {...missing('Need matched wings','Waiting for one minute of matched volatility observations.'),
        facts:{badges:[{text:'Need 60s of matched quotes',tone:'need'}],tables:[],record:{}}};
    const reference=positive(old.forward)&&positive(now.forward)&&Math.abs(now.forward-old.forward)<=step;
    const greeks=fresh(old.greekAge,2)&&fresh(now.greekAge,2);
    if(reference&&greeks)told.wings??=measureWings(now,old);
    const facts=slim ? {badges:[],tables:[],record:{}} : story(now,old,path,polls,side,told);
    if(!reference)
      return {...missing('IV reference unavailable','Need two fresh futures midpoints within one strike of each other.'),facts};
    if(!greeks)
      return {...missing('Stale option model','Both observations need Greeks updated within two seconds.'),facts};
    return wingPressure(now,old,side,k,facts,told.wings);
  }
  function wingPressure(now,old,side,k,facts,wings) {
    const {center,ivs,moving,fixed,lines}=wings;
    if(!center) return {...missing('ATM IV unavailable','Waiting for valid quotes, IV and vega at the current ATM strike at both observations.'),facts};
    const {scored,q}=moving,contracts=ivs.size;
    const items=[`ATM ${k} · local smile adjusted for a ${sign(now.forward-old.forward)} point futures move. Common IV change removed ${sign(center.move,2)} points.`,
      ...lines];
    if(!q) return {...missing('No matched strike pair','Need at least one symmetric pair of strikes with fresh prices, IV and vega.',items),facts};
    // The smile may travel with the futures or stay on the strike. One
    // snapshot cannot tell which. Credit only what both readings agree on.
    // A put swaps the positive and negative totals. Subtract in that order
    // before rounding, preserving exact ties and each side's half-point rule.
    const directed=x=>100*(side==='CE'?x.pos-x.neg:x.neg-x.pos)/x.q;
    const movingValue=directed(moving),fixedValue=directed(fixed);
    const agreed=movingValue*fixedValue>0;
    const useMoving=!agreed||Math.abs(movingValue)<=Math.abs(fixedValue);
    const value=agreed?(useMoving?movingValue:fixedValue):0;
    const {pos,neg}=useMoving?moving:fixed;
    const either=Math.round(movingValue)||Math.round(fixedValue);
    if(movingValue!==fixedValue)
      items.push(`Smile moving with the futures reads ${sign(movingValue,1)}. Smile fixed on the strike reads ${sign(fixedValue,1)}. `+
        (agreed?'The smaller is used.':either?'They disagree, so no direction is credited.':'Neither shows a wing difference.'));
    const scope=scored+'/10 IV legs';
    if(contracts>scored)items.push(contracts+'/10 IV legs observed. '+(contracts-scored)+' excluded without a matching opposite wing.');
    items.push('One-minute diagnostic across the current ATM wings. Hypothetical seller losses and observed OI do not add IV points.');
    const readingSide=Math.abs(value)<.5?'balanced':(value>0)===(side==='CE')?'stronger at higher strikes':'stronger at lower strikes';
    items.push('Each distance owns half the budget. Calls and puts at a strike share a single IV estimate. Actual seller holdings, hedges and covering are unknown.');
    if(!agreed && either)
      facts.badges.push({text:'Wing IV direction withheld · it depends on the smile rule',tone:'need'});
    // A small tilt mark for the page. `split`: the two ways of reading the wings disagree, so no side is credited.
    const way=!agreed&&either?'split':Math.abs(value)<.5?'level':value>0?'for':'against';
    facts.tilt={way,line:{split:'Wings unclear · two methods disagree',level:'Wings level · no side',for:'Wings lean your way',against:'Wings lean against'}[way]};
    Object.assign(facts.record,{sell_value:+value.toFixed(2),sell_value_moving:+movingValue.toFixed(2),
      sell_value_fixed:+fixedValue.toFixed(2),sell_iv_legs:scored});
    return {...reading(value,q,'Relative volatility pressure',
      `Across ${scope}, relative IV pressure over ${Math.round(now.t-old.t)}s is ${readingSide}. This estimates relative wing repricing. Seller positions are unknown.`,items),
      scope,overlap:8*Math.min(pos,neg),facts};
  }

  function unavailable(reason) {
    return {flow:{...missing(reason),ready:false,essential:false,fullBid:null,bid:null,bidQty:null,strike:null},
      position:missing(reason),sellers:missing(reason)};
  }
  function prepare(s) {
    // An unreadable publication, a wrong day or a spent expiry is incompatible
    // with everything held. A blackout, pause, stale or lagging feed is an
    // interruption: the dated chain polls stay, every continuity window goes.
    if (!s || !positive(s.published_s) || typeof s.now !== 'string' ||
        !/^\d{4}-\d\d-\d\d$/.test(s.w0) || s.w0 < s.now.slice(0,10)) {
      reset();
      return ()=>unavailable('Fresh market snapshot unavailable');
    }
    if (s.blackout?.on || s.conductor?.inputs?.paused || s.pos?.unresolved ||
        s.health?.lag_s > 5 || (s.mode === 'live' && (s.feed !== 'LIVE' ||
        s.health && (!finite(s.health.lag_s)||s.health.lag_s< -5)))) {
      interrupt();
      return ()=>unavailable('Fresh market snapshot unavailable');
    }
    const {now,endpoints}=observe(s), shared=new Map();
    // Fix both comparison windows and the poll list at publication time.
    // A later call to prepare cannot change an already prepared reading.
    const prior=before(now,10), wings=before(now,60), polls=chains;
    // Seller checkpoints are used only when the minute endpoint exists.
    const path=wings ? [before(now,45),before(now,30),before(now,15)] : null;
    // Per publication only. Never retain a linked chain of frame objects.
    const futureKind=judge(now.fut,prior?.fut,true);
    const batch={...now,baseline:prior,changes:new Map(),kinds:new Map(),futureChange:futureKind.x,futureKind,
      book:null,tracks:new Map(),peerInfo:{CE:null,PE:null}};
    if(prior)for(const [key,r] of endpoints){
      // All input identities, including conflicting IDs well outside the
      // band, were checked in heroRows. A rejected row never earns a vote.
      if(r===null)continue;
      const kind=judge(r,prior.rows.get(key));
      // A carried ladder has no engine-signed prints. Keep the quote for
      // the size/continuity check without awarding it an aggression vote.
      if(r?.observerHeld && kind.kind==='unverified')kind.x=0;
      // Keep diagnostic classes even for missing data. Only observed
      // responses (including valid zeroes) enter the vote map.
      batch.kinds.set(key,kind);
      if(kind.x!==null)batch.changes.set(key,kind.x);
    }
    // Five-level ladders reach the page in the anchors packet. Take the same
    // causal envelope as the session research and follow the hero band only.
    try {
      const a=window.ApexLevels?.source?.(s)?.a, R=window.ApexResearch;
      const c=a && a.expiry===s.w0 && finite(a.made) && a.made<=now.t && a.context;
      if(c?.depth && typeof c.depth==='object' && R?.bookEvents){
        const subset={}, signed=new Map();
        for(const [key,r] of endpoints){
          if(!r||r.observerHeld)continue;
          const name=key.slice(0,-2)+'|'+key.slice(-2);
          if(c.depth[name]) subset[name]=c.depth[name];
          const sg=quote(r) ? prints(r) : null;
          if(sg) signed.set(name,sg);
        }
        const seen=R.bookEvents({depth:subset},ladder.prev,ladder.events,now.t,a.made,signed);
        ladder.prev=seen.now;
        batch.book={depth:c.depth,made:a.made};
        for(const row of seen.rows) batch.tracks.set(row.k,row);
      }
    } catch { batch.book=null; batch.tracks=new Map(); }
    // A common premium burst at a strike cannot back both directions.
    for(const [key,x] of batch.changes){
      if(!key.endsWith('CE') || !finite(x)) continue;
      const mate=key.slice(0,-2)+'PE', y=batch.changes.get(mate);
      if(!finite(y) || x*y<=0) continue;
      const common=Math.sign(x)*Math.min(Math.abs(x),Math.abs(y));
      batch.changes.set(key,x-common);batch.changes.set(mate,y-common);
    }
    const told={};
    return (side,aux={})=>{
      if(!['CE','PE'].includes(side)) return unavailable('Option side unavailable');
      const p=s.pos, k=p?p.strike:(aux?.strike??s.atm);
      const row=now.rows.get(k+side);
      if(!strikeOK(k) || (p && (p.rr!==side || p.expiry!=null && p.expiry!==s.w0 ||
         p.adjustment || p.id!=null && (!rowID(p.id)||row && p.id!==row.id) ||
         p.t_in!=null && (!positive(p.t_in)||p.t_in>now.t) ||
         p.trigger_t!=null && (!positive(p.trigger_t)||!positive(p.t_in)||p.trigger_t>p.t_in) ||
         p.key!=='NIFTY|OPT|'+s.w0+'|'+k+'|'+side))) return unavailable('Contract mismatch');
      const slim=aux?.slim===true;
      let both=shared.get(side);
      if(!both || both.slim && !slim) {
        const position=both?both.pair.position:openInterest(s,side,polls);
        shared.set(side,both={slim,pair:{position,sellers:pressure(now,side,wings,path,polls,told,slim)}});
      }
      const {position,sellers}=both.pair;
      if(p?.mark_stale)return {position,sellers,flow:{...unavailable('Stale held mark').flow,strike:k}};
      return {position,sellers,flow:orderFlow(side,k,p?p.qty:aux.qty,batch,p?.t_in,s,slim||aux?.brief===true,
        slim && aux?.omitQueueFacts===true)};
    };
  }
  function evaluate(s,side,aux){return prepare(s)(side,aux);}
  evaluate.prepare=prepare;
  // First session date on which the size test is a sweep of the visible bids.
  // One value, here. A test may set it; nothing else writes it.
  evaluate.SWEEP_FROM='2026-12-24';
  evaluate.heroRows=heroRows;
  evaluate.reset = reset;
  evaluate.interrupt = interrupt;
  window.ApexFlows = evaluate;
})();
