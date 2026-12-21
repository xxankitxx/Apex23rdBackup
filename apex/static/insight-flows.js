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
  const step = 50; // NIFTY strike spacing in config.STRIKE_STEP
  const quote = r => !!r && fresh(r.age_s) && positive(r.bid) && finite(r.ask) && r.ask >= r.bid;
  const depth = r => quote(r) && fresh(r.depth_age_s) &&
    [r.imb_q, r.imb_o].every(x => finite(x) && Math.abs(x) <= 1) &&
    units(r.sbo) && units(r.sso);

  // Preserve at most one small row set per second and one set per chain
  // publication. Several sides and strikes can be queried in the same frame.
  const frames = new Map(), chains = [];
  let session, last, latestChain;
  function reset() {
    session = last = latestChain = null;
    frames.clear();
    chains.length = 0;
  }

  function chain(s, t) {
    const age = s.pressure?.chain_age;
    const skew = s.pressure?.pair_skew_s;
    if (!fresh(age, 135) || (skew != null && (!fresh(skew, 5) || age+skew>135)) || s.pressure.chain_rejected || s.chain_expiry !== s.w0 ||
        !Array.isArray(s.chain) || !s.chain.length) {
      chains.length = 0;
      return;
    }
    // REST receipt age increases between polls. A new ATM can change the set
    // of published strikes without a new poll. Never treat that as a change.
    const stamp = s.chain_stamp_s ?? (s.mode==='live' ? null : t-age);
    if (!positive(stamp) || stamp > t || t - stamp > 135 || Math.abs(t-stamp-age)>2) { chains.length=0; return; }
    const prior = chains[0];
    if (latestChain && stamp < latestChain) { chains.length=0; latestChain=null; return; }
    latestChain=stamp;
    if (prior && stamp === prior.stamp) return;
    if (prior && stamp>prior.stamp && stamp-prior.stamp<1) {chains.length=0;return;}
    if (prior && stamp - prior.stamp > 200) chains.length = 0;
    const pairs = new Map();
    for (const row of s.chain) {
      if (!Array.isArray(row)) continue;
      const [k, c, p] = row;
      if (positive(k)) pairs.set(k, !pairs.has(k) && units(c) && units(p) ? [c, p] : null);
    }
    const ref=positive(s.spot)?s.spot:positive(s.fut)?s.fut:s.atm;
    if(!positive(ref)){ chains.length=0; return; }
    const index=ref/step, floor=Math.floor(index);
    const center=(index-floor===.5 && floor%2===0 ? floor : Math.round(index))*step;
    chains.unshift({stamp, pairs, center});
    if (chains.length > 48) chains.pop();
  }

  function observe(s) {
    const t = s.published_s, key = [s.mode, s.now?.slice(0,10), s.w0, s.reconnects, s.blackout?.gaps_today].join('|');
    if (key !== session || t < last || t - last > 5) reset();
    session = key;
    last = t;
    const rows = new Map(), ids=new Map();
    for (const r of Array.isArray(s.heroes) ? s.heroes : []) {
      if (!positive(r?.strike) || !['CE','PE'].includes(r.rr)) continue;
      const id = r.strike + r.rr;
      if(r.id!=null && ids.has(r.id) && ids.get(r.id)!==id) {
        rows.set(ids.get(r.id),null); rows.set(id,null); continue;
      }
      if(r.id!=null) ids.set(r.id,id);
      rows.set(id, rows.has(id) || r.expiry && r.expiry!==s.w0 ||
        r.key && r.key!=='NIFTY|OPT|'+s.w0+'|'+r.strike+'|'+r.rr ? null : r);
    }
    const f = s.fut_book;
    // Reject the same wide futures spreads as FUT_MID_MAX_SPREAD.
    const forward=fresh(s.fut_age) && positive(s.fut_bid) && s.fut_ask>=s.fut_bid && s.fut_ask-s.fut_bid<=30 ?
      (s.fut_bid+s.fut_ask)/2 : null;
    const now = {t, rows, atm:s.atm, forward, greekAge:s.greek_age_s, fut:f && s.fut_ask-s.fut_bid <= 30 && {bid:s.fut_bid, ask:s.fut_ask, age_s:s.fut_age,
      ttq:f.ttq, depth_age_s:s.fut_depth_age_s, imb_o:f.imb_o, imb_q:f.imb_q, sbo:f.sbo, sso:f.sso}};
    // Rows belong to immutable websocket messages, never to a polling timer.
    const sec = Math.floor(t);
    if(!frames.has(sec)) frames.set(sec, now);
    while (frames.keys().next().value < sec - 65) frames.delete(frames.keys().next().value);
    chain(s, t);
    return now;
  }

  function before(now, seconds) {
    const target = now.t - seconds, sec = Math.floor(target);
    // Require an observed endpoint within a second. No forward fill over holes.
    for (let i = sec; i >= sec-1; --i) {
      const row=frames.get(i);
      if(row && row.t<=target && target-row.t<=1.01) return row;
    }
    return null;
  }

  // Idea 3. Queue size and order count describe one event. A change earns
  // directional credit only when the midpoint and executable bid both follow.
  const sameInstrument=(r,b)=>r.id==null && b.id==null || r.id!=null && r.id===b.id;
  const synced=r=>depth(r) && positive(r.depth_bid) && Math.abs(r.depth_bid-r.bid)<=.011;
  function response(r, old, future=false) {
    const ready=future?depth:synced;
    if (!ready(r) || !ready(old) || !sameInstrument(r,old)) return null;
    // A disappearing wall alone does not show a trade. A volume increase
    // is necessary, but still cannot attribute a fill to a particular order.
    if(!units(r.ttq) || !units(old.ttq) || r.ttq<old.ttq) return null;
    if(r.ttq===old.ttq) return 0;
    const force = .6 * (r.imb_q - old.imb_q) + .4 * (r.imb_o - old.imb_o);
    const db = r.bid - old.bid, mid = (db + r.ask - old.ask) / 2;
    if (force * db <= 0 || force * mid <= 0) return 0;
    const scale = Math.max(.05, (old.ask - old.bid + r.ask - r.bid) / 2);
    return 100 * Math.tanh(2 * force) * Math.tanh(Math.min(Math.abs(db), Math.abs(mid)) / scale);
  }

  function orderFlow(side, k, qty, now) {
    const old = now.baseline;
    const leg = k + side;
    const r = now.rows.get(leg), b = old?.rows.get(leg);
    const own = now.changes.get(leg)??null;
    const future = now.futureChange;
    const valid = quote(r) && fresh(r.depth_age_s) && units(r.bqty) &&
      positive(r.depth_bid) && Math.abs(r.depth_bid-r.bid)<=.011 && units(r.depth_bqty);
    const bidQty = valid ? Math.min(r.bqty,r.depth_bqty) : null;
    const full = valid && units(qty) && bidQty >= qty;
    const ready = valid && own !== null;
    const meta = {strike:k, ready, essential: !!(full && ready),
      bid:valid ? r.bid : null, bidQty, fullBid:full ? r.bid : null};
    const size = !valid ? 'No matching fresh bid and depth size.' : !units(qty) ? 'No full quantity to compare.' :
      (full ? 'Top bid covers ' : 'Top bid covers only ') + Math.min(qty,bidQty) + ' of ' + qty +
      ' units at ₹' + r.bid.toFixed(2) + (full ? ' before fees.' : '. Deeper prices unknown.');
    const items = [size];
    if (own !== null) {
      items.push(leg + ' · ' + r.sbo + ' bid / ' + r.sso + ' ask orders · bid ' + sign(r.bid - b.bid, 2) +
        ' · order count change ' + sign(r.sbo - b.sbo, 0) + ' / ' + sign(r.sso - b.sso, 0));
    }
    // Retain visible peer evidence, but only the target can unlock the score.
    const unavailable='Need matching fresh prices and order counts for ' + leg + ' now and about 10 seconds earlier.';
    if (!old) return {...missing('Building queue history',unavailable,items),...meta};
    // The selected book owns 40%. Its own queue cannot reappear in the
    // 35% peer panel, even when it is also ATM or a reference contract.
    let pos=0,neg=0,q=0;
    const add=(x,w)=>{
      if(x===null)return;
      pos+=w*Math.max(x,0);neg+=w*Math.max(-x,0);q+=w;
    };
    add(own,.40);
    const peers=[];
    if(positive(now.atm))for(const rr of ['CE','PE']) for(const n of [0,1,2,-1]) {
      const key=(now.atm+(rr==='CE'?-step:step)*n)+rr;
      if(key!==leg) peers.push([key,rr]);
    }
    let count=0;
    const names=[];
    for(const [key,rr] of peers) {
      const x=now.changes.get(key)??null;
      if(x===null) {names.push(key+' missing');continue;}
      const adjusted=rr===side?x:-x;
      add(adjusted,.35/peers.length);count++;
      names.push(key+' '+sign(adjusted,0));
    }
    const adjustedFuture=future==null?null:future*(side==='CE'?1:-1);
    add(adjustedFuture,.25);
    if(!q) return {...missing('Depth unavailable',unavailable,items),...meta};
    const v=(pos-neg)/q;
    items.push(`Direction-adjusted queue response · ${leg} ${own===null?'missing':sign(own,0)} · futures ${adjustedFuture===null?'missing':sign(adjustedFuture,0)}.`,
      names.join(' · '),'Target 40%, other premiums 35%, futures 25%. Measures change, so sustained imbalances can read zero. Volume cannot identify a particular fill or buyer.');
    const why = Math.round(v) > 0 ? 'Supportive queues' : Math.round(v) < 0 ? 'Opposing queues' : 'No net confirmation';
    const scope=`${count}/${peers.length} peers`;
    const target=own===null ? unavailable : `${leg} bid ${sign(r.bid-b.bid,2)} over ${Math.round(now.t-old.t)}s.`;
    const detail=`${target} ${scope} matched. Futures ${adjustedFuture==null?'unavailable':'matched'}. ${size}`;
    return {...reading(v,q,why,detail,items), ...meta,scope,overlap:.30*Math.min(pos,neg)};
  }

  // Idea 4. Compare fixed pairs from independent REST snapshots. Aggregating
  // signed deltas before normalisation offsets migration within the band.
  // Net PE build relative to CE is an explicitly labelled positioning proxy.
  function net(position, base, k) {
    let n = 0, dc = 0, dp = 0, calls = 0, puts = 0, biggest = 0, label = '';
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
      for (let j=0; j<2; ++j) {
        const change = a[j] - b[j];
        if (Math.abs(change) > Math.abs(biggest)) { biggest = change; label = strike + (j ? 'PE' : 'CE'); }
      }
    }
    return n >= 3 ? {n, dc, dp, calls, puts, biggest, label} : null;
  }

  function openInterest(s, side) {
    // Freeze the band at receipt. A later spot move cannot re-score an old poll.
    const [current, prior] = chains;
    const k=current?.center;
    if (s.pressure?.pair_skew_s > 5) return missing('Chain out of sync','Call and put receipts were over five seconds apart.');
    if (!current) return missing('Chain unavailable','Need a fresh, accepted chain for the same expiry.');
    const skew=s.pressure.pair_skew_s;
    const age = Math.round(s.pressure.chain_age), receipt = 'Chain received ' + age + 's ago' +
      (Number.isFinite(skew) ? ' · call and put receipts ' + skew.toFixed(2) + 's apart' : ' · leg timing unknown');
    if (!prior) return missing('One chain only', receipt + '. Waiting for another independent observation.');
    const change = net(current, prior, k);
    if (!change) return missing('Too few matched strikes', 'Need both sides at ' + k + ' and two nearby strikes across both updates.');
    const {n, dc, dp, calls, puts, biggest, label} = change;
    const duration = Math.round(current.stamp - prior.stamp);
    // Net within each side FIRST to remove same-side strike migration.
    // Separate call and put contributions share a single saturating scale.
    const direction=side==='CE'?1:-1;
    const ce=-direction*dc/calls, pe=direction*dp/puts;
    const gross=Math.abs(ce)+Math.abs(pe);
    const scale=gross?100*Math.tanh(10*gross)/gross:0;
    const v=(ce+pe)*scale;
    const q=n/21*Math.min(1,(180-s.pressure.chain_age)/90);
    const scope=n+'/21 strikes';
    const items = [receipt+' · '+s.w0+' expiry · '+scope+' matched around '+k+'.',
      `Call change ${sign(100*dc/calls,2)}%, put change ${sign(100*dp/puts,2)}% of their own starting OI.`,
      label ? 'Largest change · ' + label + ' ' + sign(biggest,0) + '.' : 'No change at matched strikes.'];
    const windows = [];
    for (const minutes of [3, 5, 15, 30, 60]) {
      const baseline = chains.find(r => Math.abs(current.stamp - r.stamp - minutes * 60) <= 45);
      const diff = baseline && net(current, baseline, k);
      if (diff) windows.push(Math.round((current.stamp - baseline.stamp) / 60) + 'm ' + sign(diff.dc,0) + ' / ' + sign(diff.dp,0));
    }
    if (windows.length) items.push('Other windows · CE / PE · ' + windows.join(' · '));
    items.push('Positioning proxy only. Relative put additions or call reductions favour calls in this model. Calls and puts are polled separately. OI cannot identify a writer or a roll.');
    const overlap=ce*pe<0?12*q*Math.min(Math.abs(ce),Math.abs(pe))*scale/100:0;
    return {...reading(v,q,Math.round(v) === 0 ? 'Balanced change' : v > 0 ? 'Supportive OI change' : 'Opposing OI change',
      `Across ${scope} over ${duration}s, call OI ${sign(dc,0)} and put OI ${sign(dp,0)}. ${receipt}.`,items),scope,overlap};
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
  function legCost(now, old, strike, rr) {
    const key=strike+rr;
    const a = now.rows.get(key), b = old.rows.get(key);
    if (!quote(a) || !quote(b) || !sameInstrument(a,b) || !positive(a.iv) || !positive(b.iv) ||
        !positive(b.vega) || !positive(a.vega)) return null;
    const noise = .5 * ((a.ask-a.bid)/a.vega + (b.ask-b.bid)/b.vega) + .01;
    const shift=drift(old,strike,rr,now.forward-old.forward);
    return shift===null ? null : {move:a.iv-b.iv-shift, vega:b.vega, noise};
  }

  function pressure(now, side) {
    const k=now.atm, old=before(now,60);
    if(!old || !positive(k))
      return missing('Need matched wings','Waiting for one minute of matched volatility observations.');
    if(![old,now].every(f=>positive(f.forward)) || Math.abs(now.forward-old.forward)>step)
      return missing('IV reference unavailable','Need two fresh futures midpoints within one strike of each other.');
    if(![old,now].every(f=>fresh(f.greekAge,2)))
      return missing('Stale option model','Both observations need Greeks updated within two seconds.');
    // A call and a put at one strike estimate the same local IV movement.
    // Combine them by quote precision before forming a single wing comparison.
    let contracts=0;
    const pair=strike=>{
      const legs=['CE','PE'].map(rr=>legCost(now,old,strike,rr)).filter(Boolean);
      if(!legs.length) return null;
      contracts+=legs.length;
      let precision=0, change=0, vega=0, noise=0;
      for(const x of legs){
        const w=1/(x.noise*x.noise);
        change+=w*x.move;vega+=w*x.vega;noise+=w*x.noise;precision+=w;
      }
      return precision>0?{move:change/precision,vega:vega/precision,noise:noise/precision,q:legs.length/2}:null;
    };
    const center=pair(k);
    if(!center) return missing('ATM IV unavailable','Waiting for valid quotes, IV and vega at the current ATM strike at both observations.');
    const cost=x=>x && ({v:x.vega*(x.move-center.move),risk:x.vega*(x.noise+center.noise),q:x.q});
    const excess=(x,wing)=>{
      const v=x.v-(wing?.v??0);
      return Math.sign(v)*Math.max(0,Math.abs(v)-x.risk-(wing?.risk??0));
    };
    const items=[`ATM ${k} · local smile adjusted for a ${sign(now.forward-old.forward)} point futures move. Common IV change removed ${sign(center.move,2)} points.`];
    let pos=0,neg=0,q=0;
    const bands=[];
    for(const distance of [step,2*step]){
      const high=cost(pair(k+distance)), low=cost(pair(k-distance));
      if(!high || !low){items.push(`±${distance} · unmatched wing. No points allocated.`);continue;}
      const weight=.5*center.q*Math.min(high.q,low.q);
      const h=excess(high),l=excess(low);
      const total=Math.abs(h)+Math.abs(l);
      const direction=side==='CE'?1:-1;
      const unit=total?weight*Math.tanh(total/Math.max(.10,high.risk+low.risk))/total:0;
      pos+=unit*(Math.max(0,direction*h)+Math.max(0,-direction*l));
      neg+=unit*(Math.max(0,-direction*h)+Math.max(0,direction*l));q+=weight;
      bands.push({high,low});
      items.push(`±${distance} short strangle · higher / lower strike residual ₹${h.toFixed(2)} / ₹${l.toFixed(2)} beyond spread uncertainty.`);
    }
    if(!q) return missing('No matched strike pair','Need at least one symmetric pair of strikes with fresh prices, IV and vega.',items);
    if(bands.length===2){
      const [inner,outer]=bands;
      const hedge=excess(inner.high,outer.high)-excess(inner.low,outer.low);
      items.push(`Iron condor · difference between the two hypothetical credit spreads ₹${sign(hedge,2)}. Same legs, no additional points.`);
    }
    const value=100*(pos-neg)/q;
    const scope=contracts+'/10 IV legs';
    const readingSide=Math.abs(value)<.5?'balanced':(value>0)===(side==='CE')?'stronger at higher strikes':'stronger at lower strikes';
    items.push('Each distance owns half the budget. Calls and puts at a strike share a single IV estimate. Actual seller holdings, hedges and covering are unknown.');
    return {...reading(value,q,'Relative volatility pressure',
      `Across ${scope}, relative IV pressure over ${Math.round(now.t-old.t)}s is ${readingSide}. This estimates relative wing repricing. Seller positions are unknown.`,items),
      scope,overlap:8*Math.min(pos,neg)};
  }

  function unavailable(reason) {
    return {flow:{...missing(reason),ready:false,essential:false,fullBid:null,bid:null,bidQty:null,strike:null},
      position:missing(reason),sellers:missing(reason)};
  }
  function prepare(s) {
    if (!s || !positive(s.published_s) || typeof s.now !== 'string' ||
        !/^\d{4}-\d\d-\d\d$/.test(s.w0) || s.w0 < s.now.slice(0,10) ||
        s.blackout?.on || s.health?.lag_s > 5 || (s.mode === 'live' && s.feed !== 'LIVE')) {
      reset();
      return ()=>unavailable('Fresh market snapshot unavailable');
    }
    const now=observe(s), shared=new Map();
    const prior=before(now,10);
    // Per publication only. Never retain a linked chain of frame objects.
    const batch={...now,baseline:prior,changes:new Map(),futureChange:response(now.fut,prior?.fut,true)};
    if(prior)for(const [key,r] of now.rows) batch.changes.set(key,response(r,prior.rows.get(key)));
    // A common premium burst at a strike cannot back both directions.
    for(const [key,x] of batch.changes){
      if(!key.endsWith('CE') || !finite(x)) continue;
      const mate=key.slice(0,-2)+'PE', y=batch.changes.get(mate);
      if(!finite(y) || x*y<=0) continue;
      const common=Math.sign(x)*Math.min(Math.abs(x),Math.abs(y));
      batch.changes.set(key,x-common);batch.changes.set(mate,y-common);
    }
    return (side,aux={})=>{
      if(!['CE','PE'].includes(side)) return unavailable('Option side unavailable');
      const p=s.pos, k=p?p.strike:(aux?.strike??s.atm);
      if(!positive(k) || (p && (p.rr!==side || p.expiry && p.expiry!==s.w0 ||
         p.key!=='NIFTY|OPT|'+s.w0+'|'+k+'|'+side))) return unavailable('Contract mismatch');
      if(!shared.has(side)) shared.set(side,{position:openInterest(s,side), sellers:pressure(now,side)});
      return {...shared.get(side),flow:orderFlow(side,k,p?p.qty:aux.qty,batch)};
    };
  }
  function evaluate(s,side,aux){return prepare(s)(side,aux);}
  evaluate.prepare=prepare;
  evaluate.reset = reset;
  window.ApexFlows = evaluate;
})();
