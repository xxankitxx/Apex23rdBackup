/* LIVE evidence 02. Nifty cash constituents only. Read the same quote snapshot for both
 * sides. No subscriptions, tick callbacks, timers or persistence. */
(() => {
  'use strict';
  const finite = Number.isFinite;
  const positive = n => finite(n) && n > 0;
  const fresh = age => finite(age) && age >= 0 && age <= 5;
  // A stock price may be this many seconds old, by its own exchange or trade
  // stamp. A one-second candle crosses a socket, a write cycle of up to 1.3 s,
  // a one-second poll and one publication before it is read, and a name that
  // skips a second sends no candle. Five seconds left less than one quiet
  // second. The limit and the oldest price used are shown with the reading.
  const LIMIT = 10;
  const within = age => finite(age) && age >= 0 && age <= LIMIT;
  // One full vote is a move of twice the stock's own usual one-minute move.
  const FULL = 2, FLOOR = .05, PLAIN = .10, PAST = 20, LEAST = 5, KEEP = 38;
  const rowId = id => Number.isSafeInteger(id) && id >= 0;
  // Number(x.toFixed(d)) without printing and parsing the number again. The scaled value
  // must be clearly nearer one integer; a near tie, a huge or a non-finite number takes the old way.
  const P10=[1,10,100,1000,10000];
  const near=(x,d)=>{
    const m=P10[d], r=x*m, n=Math.round(r);
    return Math.abs(r-n)<.4999 && Math.abs(n)<1e11 ? (x===0 ? 0 : n/m) : Number(x.toFixed(d));
  };
  const pct = n => near(n,2) + '%';
  const sign = n => (n > 0 ? '+' : '') + near(n,2);
  const label = g => {
    const name=typeof g==='string' ? g.trim() : '';
    if(!name)return 'Unclassified';
    return name.length<=4 && /^(it|fmcg|psu|nbfc)$/i.test(name) ? name.toUpperCase() : name[0].toUpperCase()+name.slice(1);
  };
  const missing = (reason, items=[]) => ({value:null, quality:0, detail:reason, reason, items});

  // Keep at most two publications per second. A later publication in the
  // target second may still be in the future of a fractional lookback.
  const slots = new Array(915);
  function remember(t,frame) {
    const second=Math.floor(t), i=second % slots.length, old=slots[i];
    if(!frame || old?.second!==second) {
      slots[i]=frame ? {second,latest:frame,earlier:null} : null;
      return;
    }
    if(old.latest.at<t) old.earlier=old.latest;
    old.latest=frame;
  }
  let session, last, roster;
  // First-seen order of independent stream generations, and one price per
  // name per clock minute for the usual-move estimate. Both die with reset().
  let gens = new Map(), marks = new Map(), futMarks = [], names = [], dark = 0;
  // Counts changes of the minute marks. Between two of them (nearly every publication) a
  // figure drawn from past minutes is the same figure, so it is kept, not worked out again.
  let marked = 0, ranked = null, faceRank = null;
  // Interruptions since the last reset, the last publication accepted before
  // the latest one, and whether anything has been accepted since it.
  let cuts = 0, cutAt = null, open = false;
  // A new day, another mode, another expiry or a clock that runs backwards.
  // Everything goes. Nothing from before can return.
  function reset() {
    slots.fill(null);
    session = last = roster = null;
    gens = new Map(); marks = new Map(); futMarks = []; names = []; dark = 0; marked++; ranked = faceRank = null;
    cuts = 0; cutAt = null; open = false;
  }
  // The main feed or the page lost continuity (reconnect, gap, blackout, feed
  // not live, a pause, more than 4.5 s without a publication). Nothing is
  // erased. What follows is this:
  //  - `dark` is part of every primary quote's connection tag, so no main-feed
  //    price (a stock's primary quote or the future's print) from before the
  //    interruption can pair with one after it, in a return or a minute mark.
  //  - A candle of the separate one-second stream is an exchange-stamped price
  //    that never travelled on the main feed. It stays eligible as an endpoint
  //    only for the same name, weight and weight date, the same price source,
  //    an ordered stream generation and its own stamp within the age limit of
  //    the moment it stands for. Each such interval is counted and shown.
  //  - Minute marks stay. step() refuses a pair that is not one clock minute
  //    apart, 30 to 90 s by its own stamps, one source, one weight date.
  // One interruption counts once, however many publications it lasts.
  function interrupt() {
    if(!open)return;
    open = false; dark++; cuts++; cutAt = last;
  }
  function before(target) {
    // The latest frame can have a hole for just one symbol, and a publication
    // can be skipped. Look back as far as a price may be old and enforce the
    // age limit on each price's own stamp at the actual endpoint.
    const frames=[];
    for (let i = Math.floor(target); i >= Math.floor(target)-LIMIT; i--) {
      const slot=slots[i % slots.length];
      if(slot?.second!==i)continue;
      const f=slot.latest.at<=target ? slot.latest : slot.earlier;
      if (f && f.at <= target && target - f.at <= LIMIT) frames.push(f);
    }
    return {target,frames,spot:frames[0]?.spot};
  }

  // One sample per name per clock minute, taken at the first publication that
  // shows it. Only earlier publications are ever read back.
  function sample(frame,t) {
    const m=Math.floor(t/60);
    for(const q of frame.quotes.values()) {
      let a=marks.get(q.sym);
      if(!a)marks.set(q.sym,a=[]);
      const z=a[a.length-1];
      if(z && z.m>=m)continue;
      a.push({m,pub:t,at:q.at,p:q.price,kind:q.kind||'primary',id:q.id,feed:q.feed,
        cash:q.cash,cashId:q.cashId,cashAt:q.cashAt,w:q.w,v:q.vintage,own:null});
      marked++;
      if(a.length>KEEP)a.shift();
    }
    const z=futMarks[futMarks.length-1];
    if(frame.fut!=null && (!z || z.m<m)) {
      futMarks.push({m,pub:t,at:frame.futAt,p:frame.fut,feed:frame.feed});marked++;
      if(futMarks.length>KEEP)futMarks.shift();
    }
  }
  // Percentage return between two consecutive minute samples of one name from
  // one price source. Two different sources never form a return.
  function step(x,y) {
    if(y.m-x.m!==1)return null;
    // Same name is the caller's key. Same weight and weight date here.
    if(x.w!==y.w || x.v!==y.v)return null;
    let a,b,dt;
    if(x.kind===y.kind && x.id===y.id && (x.kind==='candle' || x.feed===y.feed)) {a=x.p;b=y.p;dt=y.at-x.at;}
    else if(positive(x.cash) && positive(y.cash) && x.cashId!=null && x.cashId===y.cashId && x.feed===y.feed) {
      a=x.cash;b=y.cash;dt=y.cashAt-x.cashAt;
    } else return null;
    if(!positive(a) || !positive(b) || !(dt>=30 && dt<=90))return null;
    return {r:100*(b/a-1),dt};
  }
  // The stock's own usual one-minute move, in percent: root mean square of up
  // to PAST one-minute returns that had ended by mark `top`. Null before LEAST.
  function usual(a,top,q) {
    if(top<1)return null;
    const kept=a[top].own;
    if(kept && kept.first===a[0] && kept.asked===!!q && kept.w===q?.w && kept.v===q?.vintage)return kept.value;
    let n=0,sum=0;
    for(let k=top;k>0 && n<PAST;k--) {
      // Earlier minutes count only under the weight and weight date in use now.
      if(q && (a[k].w!==q.w || a[k].v!==q.vintage))continue;
      const s=step(a[k-1],a[k]);
      if(!s)continue;
      sum+=s.r*s.r*60/s.dt;n++;
    }
    const value=n>=LEAST ? Math.sqrt(sum/n) : null;
    a[top].own={first:a[0],asked:!!q,w:q?.w,v:q?.vintage,value};
    return value;
  }
  const scale = own => own==null ? PLAIN : Math.max(FLOOR,FULL*own);
  // Both directions use the same earlier minutes. Search the ordered marks
  // once, continuing backwards for each older cutoff. Only this publication's
  // private comparisons retain the scales. A new mark invalidates the batch.
  function setScales(q,t) {
    const a=marks.get(q.sym);
    let top=a ? a.length-1 : -1;
    for(let i=0;i<q.prices.length-1;i++){
      const until=t-spans[i];
      while(top>0 && a[top].pub>until)top--;
      const own=usual(a,top,q), cap=scale(own)*Math.sqrt(minutes[i]);
      if(!i){q.own=own;q.cap1=cap;}
      else if(i===1)q.cap5=cap;
      else q.cap15=cap;
    }
  }
  // Past one-minute returns of a weighted basket and of the future, each from
  // samples taken at the same two publications. Newest first, ended by `until`.
  const pasts = new WeakMap();
  function minutesPast(names,until) {
    let top=futMarks.length-1;
    while(top>0 && futMarks[top].pub>until)top--;
    let kept=pasts.get(names);
    if(!kept || kept.marked!==marked)pasts.set(names,kept={marked,by:new Map()});
    // The gap scale and minute-order counts depend only on this exact
    // history. A new mark, basket or cutoff selects a different entry.
    if(!kept.by.has(top))kept.by.set(top,{past:minutesFrom(names,top),usual:null,seq:null});
    return kept.by.get(top);
  }
  function minutesFrom(names,top) {
    const out=[];
    let total=0;
    for(const n of names)total+=n.w;
    for(let k=top;k>0 && out.length<PAST;k--) {
      const f1=futMarks[k], f0=futMarks[k-1], dt=f1.at-f0.at;
      // The future is a main-feed price. Both ends come from one connection.
      if(f1.m-f0.m!==1 || !(dt>=30 && dt<=90) || f1.feed!==f0.feed)continue;
      let w=0,sum=0;
      for(const n of names) {
        const a=marks.get(n.sym);
        if(!a)continue;
        let j=a.length-1;
        while(j>0 && a[j].m>f1.m)j--;
        if(j<1 || a[j].pub!==f1.pub || a[j-1].pub!==f0.pub)continue;
        const s=step(a[j-1],a[j]);
        if(!s)continue;
        w+=n.w;sum+=n.w*s.r;
      }
      if(w>0 && w>=total/2)out.push({m:f1.m,b:sum/w,f:100*(f1.p/f0.p-1)});
    }
    return out;
  }

  // One row per symbol. Prefer the same candle source for all 50. If a candle is
  // absent, allow a fresh primary quote for that symbol with the SAME dated weight.
  // Never splice different price sources or socket generations across a return.
  function universe(s) {
    if(s.mode!=='live') return null;
    const day=s.now?.slice(0,10);
    const packets=Array.isArray(window.niftyBreadth)?window.niftyBreadth:[];
    let b=null;
    for(const x of packets){
      if(x?.day!==day || !positive(x.made) || x.made>s.published_s)continue;
      if(x.stream==='backup')continue;
      if(!b || x.made>b.made)b=x;
    }
    // Retain only validated roster metadata, never the independent marks.
    // An ahead-only read or anchor backup supplies no usable cash prices.
    // Keep the validated same-session weight basis for fresh primary IDs.
    if(!b && roster && roster.day===day)b=roster;
    // A malformed new roster invalidates the previous metadata too.
    const invalid=()=>{roster=null;return null;};
    const dated=x=>typeof x==='string' && /^\d{4}-\d{2}-\d{2}$/.test(x) &&
      Number.isFinite(Date.parse(x)) && new Date(x).toISOString().slice(0,10)===x;
    // D229 publishes the date of the actual weight file, never a claim of
    // live weight verification. Still validate the original dated packets.
    const file=b?.weights_source==='dated_csv';
    if(!b || !dated(b.asof) || b.asof>day || (!file && (!dated(b.verified) || b.asof>b.verified || b.verified>day)) ||
       !b.stream || !Array.isArray(b.stocks) || b.stocks.length!==50) return invalid();
    // A validated packet is already unique, canonical and in roster order.
    // Keep that index for snapshot() instead of building it a second time.
    const rows=new Map(), primary=new Map(), ids=new Set(), ambiguous=new Set();
    for (const e of s.eq||[]) if(e?.sym) {
      primary.set(e.sym,primary.has(e.sym)?null:e);
      if(e.id!=null && ids.has(e.id)) ambiguous.add(e.id);
      if(e.id!=null) ids.add(e.id);
    }
    let weight=0, candles=0, fallback=0;
    // The envelope's age is a status only. A candle is judged by its own
    // exchange second, so a late file cannot pass an old price as current.
    const packet=b!==roster, alive=packet && s.published_s-b.made<=3.5;
    const gen=!packet ? null : gens.has(b.stream) ? gens.get(b.stream) : gens.size;
    for(const row of b.stocks) {
      if(!Array.isArray(row)) return invalid();
      const [sym,wn,group,at,price]=row;
      if(typeof sym!=='string' || !sym || sym!==sym.trim().toUpperCase() || rows.has(sym) || !positive(wn)) return invalid();
      weight+=wn;
      const e=primary.get(sym), cash=within(e?.age_s) && positive(e?.ltp) && rowId(e.id) && !ambiguous.has(e.id);
      const candle=packet && positive(at) && at<=b.made && within(s.published_s-at) && positive(price);
      if(candle) candles++;else if(cash) fallback++;
      rows.set(sym,{sym,wn,group,wtag:'dated',source:candle?b.stream:'primary',kind:candle?'candle':'primary',gen,
        ltp:candle?price:cash?e.ltp:null,age_s:candle?s.published_s-at:cash?e.age_s:null,
        chg:cash?e.chg:null, stream:b.stream, vintage:b.asof,
        cash:cash?e.ltp:null, cashId:cash?e.id:null, cashAt:cash?s.published_s-e.age_s:null});
    }
    if(Math.abs(weight-100)>.001) return invalid();
    if(packet && !gens.has(b.stream))gens.set(b.stream,gen);
    if(roster?.stream!==b.stream || roster?.asof!==b.asof || roster?.verified!==b.verified || roster?.weights_source!==b.weights_source)
      roster={day,stream:b.stream,asof:b.asof,verified:b.verified,weights_source:b.weights_source,resolved:b.resolved,
        stocks:b.stocks.map(([sym,w,group])=>[sym,w,group])};
    // A mapped name, a fresh price and a matched return are three different facts.
    const observer=cashStatus(b===roster?null:s.published_s-b.made,b.status,candles,fallback);
    // What the stock process says it refused on arrival. A candle more than
    // five seconds late is dropped there and can never reach this page.
    const late=packet && Number.isInteger(b.stats?.stale) && b.stats.stale>=0 ? b.stats.stale : null;
    const lateNames=new Set();
    if(packet && b.cash_health && typeof b.cash_health==='object')
      for(const sym of rows.keys()) if(Array.isArray(b.cash_health[sym]) && b.cash_health[sym][3]==='stale')lateNames.add(sym);
    const weightDays=file?(Date.parse(day)-Date.parse(b.asof))/86400000:null;
    return {rows,observer,late,lateNames,weightDays,mapped:Number.isInteger(b.resolved)?b.resolved:null,asof:b.asof,
      summary:`${alive?b.status:'Candle feed stale'} · ${b.resolved}/50 mapped · ${candles} candles · ${fallback} primary quotes. Weights as of ${b.asof}.${file?' Static file, '+weightDays+' calendar days old. No live weight verification.':''}`};
  }

  function cashStatus(age,status,candles,fallback){
    if(age==null)return 'Cash roster only · '+fallback+' primary quotes';
    if(age>3.5)return 'Candle feed stale · '+(age<3.55?'>3.5':Number(age.toFixed(1)))+'s old · '+fallback+' primary quotes';
    if(status==='Streaming'&&candles<50)return 'Cash candles '+candles+'/50 fresh · '+fallback+' primary quotes';
    return status||'Cash feed status unavailable';
  }
  function primaryRows(s,conflicts) {
    const rows = new Map(), ids = new Map();
    for (const e of s.eq || []) {
      if (!positive(e?.wn) || typeof e.sym !== 'string' || e.wtag === 'n/a') continue;
      if (s.mode==='live' && Number.isInteger(s.reconnects) && !rowId(e.id)) continue;
      const sym = e.sym.trim().toUpperCase();
      if (!sym) continue;
      // Ignore duplicate subscriptions. Mark inconsistent identifiers or weights
      // ambiguous instead of counting a symbol twice or picking a convenient quote.
      const prev = rows.get(sym);
      if (e.id != null) {
        const other = ids.get(e.id);
        if (other && other !== sym) { conflicts.add(sym); conflicts.add(other); }
        ids.set(e.id,sym);
      }
      if (prev && (prev.wn !== e.wn || prev.id !== e.id || prev.wtag !== e.wtag ||
          (prev.age_s === e.age_s && prev.ltp !== e.ltp))) conflicts.add(sym);
      if (!prev || !within(prev.age_s) || (within(e.age_s) && e.age_s < prev.age_s)) rows.set(sym,e);
    }
    return rows;
  }
  function snapshot(s) {
    const full=universe(s);
    const conflicts=full ? null : new Set();
    const rows=full?.rows || primaryRows(s,conflicts);
    const quotes = new Map(), missing=[];
    let listed = [];
    // A primary quote is only compared inside one connection of the main feed.
    // Blackout publications seen here count too, should the gap counter not move.
    const feed = [s.reconnects,s.blackout?.gaps_today,dark].join('|');
    let weight = 0;
    for (const [sym, e] of rows) {
      weight += e.wn;
      listed.push({sym,w:e.wn,group:label(e.group)});
      if (conflicts?.has(sym) || !within(e.age_s) || !positive(e.ltp)) {
        missing.push(sym);
        continue;
      }
      quotes.set(sym,{sym, w:e.wn, tag:e.wtag, price:e.ltp, day:e.chg, group:e.group, source:e.source,
        kind:e.kind||'primary',gen:e.gen,feed,
        stream:e.stream,vintage:e.vintage,id:e.id,at:s.published_s-e.age_s,
        cash:e.cash,cashId:e.cashId,cashAt:e.cashAt});
    }
    if (rows.size > 50 || weight > 100.000001) return null;
    // An unchanged basket is one shared list, not one copy per publication.
    if(names.length===listed.length && names.every((n,i)=>n.sym===listed[i].sym && n.w===listed[i].w && n.group===listed[i].group))listed=names;
    else names=listed;
    // The future's last print, for a same-publication comparison only.
    const fut=positive(s.fut_ltp) && fresh(s.fut_age) && fresh(s.fut_trade_age_s);
    return {
      at:s.published_s, quotes, omitted:rows.size-quotes.size, summary:full?.summary, observer:full?.observer,
      feed, late:full ? full.late : null, lateNames:full?.lateNames || null,
      missing,
      listed, mapped:full ? full.mapped : rows.size, asof:full?.asof,weightDays:full?.weightDays,
      fut:fut ? s.fut_ltp : null, futAt:fut ? s.published_s-s.fut_trade_age_s : null,
      spot:positive(s.spot) && fresh(s.spot_range?.age) ? s.spot : null
    };
  }

  // The price of the same name, from the same price source, at an earlier
  // moment. A new connection of the independent candle stream does not void an
  // exchange-stamped candle of the same name and weight vintage: both ends are
  // real prices from that one source. A primary quote never crosses a change of
  // the main connection, and a candle and a primary quote never form a return.
  function endpoint(q,base,primary,gen) {
    for(const frame of base.frames){
      const left=frame.quotes.get(q.sym);
      if(!left)continue;
      if(left.w!==q.w || left.tag!==q.tag || left.vintage!==q.vintage)return null;
      if(primary){
        if(left.cashId!=null && q.cashId!==left.cashId)return null;
        if(left.feed!==q.feed)return null;
        if(q.cashId!=null && q.cashId===left.cashId && positive(left.cash) && within(base.target-left.cashAt))
          return left;
      }else{
        // A missing mark may use an earlier valid observation. A changed
        // identity invalidates the comparison. So does a stream generation
        // that reappears after a later one: two writers are interleaved.
        if(q.id!==left.id)return null;
        if(q.kind!=='candle' && q.feed!==left.feed)return null;
        if(q.stream!==left.stream && !(q.kind==='candle' && left.kind==='candle' && left.gen<q.gen))return null;
        // Generations may only fall while walking back in time.
        if(q.kind===left.kind && within(base.target-left.at))
          return left.gen!=null && gen!=null && left.gen>gen ? null : left;
      }
    }
    return null;
  }

  function path(q,bases,primary) {
    let prices,ats,gen=primary?null:q.gen,bridged=0,kept=0;
    for(let i=0;i<bases.length;i++){
      const e=endpoint(q,bases[i],primary,gen);
      if(!e)break;
      if(!i){
        prices=[primary?q.cash:q.price];
        ats=[primary?q.cashAt:q.at];
      }
      if(!primary && e.gen!=null && gen!=null && e.gen<gen)bridged++;
      // A candle stored before an interruption or reconnect of the main feed.
      // endpoint() never returns a primary quote from another connection.
      if(e.feed!==q.feed)kept++;
      gen=primary?null:e.gen;
      prices.push(primary?e.cash:e.price);ats.push(primary?e.cashAt:e.at);
    }
    if(!prices)return null;
    return {sym:q.sym,w:q.w,group:q.group,vintage:q.vintage,
      source:primary?'primary':q.source,kind:primary?'primary':q.kind,
      prices,ats,bridged,kept,bp:0,own:null,cap1:null,cap5:null,cap15:null,index:0};
  }

  function series(q,bases) {
    // Prefer the most complete coherent history, then the independent series
    // on ties. Choice is independent of direction, price change or outcome.
    const independent=q.source==='primary' ? null : path(q,bases,false);
    if(q.tag!=='dated' || !positive(q.cash) || independent?.prices.length>bases.length)return independent;
    const cash=path(q,bases,true);
    return cash && (!independent || cash.prices.length>independent.prices.length) ? cash : independent;
  }

  // The standalone 5m and 15m figures each need only one pair. A matched
  // independent pair wins every tie, even if the scored path picked cash.
  function changeSince(q,base) {
    const left=q.source==='primary' ? null : endpoint(q,base,false,q.gen);
    if(left)return (q.price/left.price-1)*100;
    const primary=q.tag==='dated' && positive(q.cash) && endpoint(q,base,true);
    return primary ? (q.cash/primary.cash-1)*100 : null;
  }

  function compare(frame, bases, collect) {
    const moves=collect ? [] : null, base=bases?.[0];
    const estimates=collect ? [] : null;
    let weight=0, net=0, untagged=0;
    // A scored path cannot pass an empty window on either source. Limit
    // both searches to its reachable prefix. The standalone 5m and 15m
    // summaries still receive their own windows, and close has no bases.
    if (base) {
      const gap=bases.findIndex(b=>!b.frames.length);
      if (gap===0) return {moves, weight, net, pts:null, estimates, untagged};
      if (gap>0) bases=bases.slice(0,gap);
    }
    for (const q of frame.quotes.values()) {
      let move,change;
      if(!bases) change=q.day;
      else if(!collect) change=changeSince(q,base);
      else {
        move=series(q,bases);
        if(!move)continue;
        change=(move.prices[0]/move.prices[1]-1)*100;
      }
      if (!finite(change) || change <= -100 || !finite(change*q.w)) continue;
      // Both sides have the same absolute bp and stable tie order. Apply
      // the sign when reading them, leaving the shared history untouched.
      const bp=change*q.w;
      if(moves){
        if(move)move.bp=bp;
        moves.push(move || {sym:q.sym,group:q.group,bp});
        // The precision note uses subscription order, before ranking by bp.
        if(q.tag==='estimate')estimates.push(q.sym);
        else if(q.tag!=='exact' && q.tag!=='dated')untagged++;
      }
      net+=bp;
      weight+=q.w;
    }
    if(moves)moves.sort((a,b)=>Math.abs(b.bp)-Math.abs(a.bp));
    const pts = base?.spot ? net * base.spot / 10000 : null;
    return {moves, weight, net, pts, estimates, untagged};
  }
  function summary(label, m, dir) {
    if (!m?.weight) return label + ' unavailable';
    const pts = finite(m.pts) ? ` (≈ ${sign(dir*m.pts)} pts)` : '';
    return `${label} ${sign(dir*m.net)} bp${pts} on ${pct(m.weight)} weight`;
  }

  function explain(m,dir) {
    if (!m?.weight) return [];
    const sorted=m.moves;
    const withSide=[],against=[],flat=[],sectors=new Map();
    let gross=0,top=0,outsideFor=0,outsideAgainst=0;
    for(let i=0;i<sorted.length;i++){
      const x=sorted[i],bp=dir*x.bp;
      if(bp>0){withSide.push(x.sym+' '+sign(bp));if(i>=3)outsideFor++;}
      else if(bp<0){against.push(x.sym+' '+sign(bp));if(i>=3)outsideAgainst++;}
      else flat.push(x.sym);
      gross+=Math.abs(x.bp);
      if(i<3)top+=Math.abs(x.bp);
      if(x.group)sectors.set(x.group,(sectors.get(x.group)||0)+bp);
    }
    const names = a => a.join(' · ') || 'none';
    const items = [
      `Support (bp) · ${names(withSide)}`,
      `Against (bp) · ${names(against)}`
    ];
    if (flat.length) items.push('Unchanged · ' + flat.join(', '));
    if (sectors.size) {
      const ranked = Array.from(sectors).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
      items.push('Sectors (bp) · ' + ranked.map(([k,v]) => k+' '+sign(v)).join(' · '));
    }
    if (gross && sorted.length>=3) {
      items.push(`Top three account for ${pct(100*top/gross)} of absolute movement.` +
        (sorted.length>3 ? ` Outside them, ${outsideFor} support and ${outsideAgainst} oppose.` : ''));
    }
    return items;
  }

  // A batch lives for one publication. Keep histories off the frame itself:
  // the frame stays in the lookback ring long after both sides are read.
  const comparisons=new WeakMap();
  const spans=[60,300,900], minutes=[1,4,10];
  function stocks(s,side,batch) {
    if (side !== 'CE' && side !== 'PE') return missing('Choose a call or put.');
    const t = s?.published_s;
    if (!positive(t) || (!Array.isArray(s.eq) && !Array.isArray(window.niftyBreadth))) {
      // One unusable publication is an interruption, not a new session.
      interrupt();
      return missing('Fresh, timestamped cash quotes unavailable.');
    }
    // A new day, another mode or a clock that runs backwards clears everything.
    // A reconnect does not: each return checks its own two ends instead.
    const day = [s.mode,s.now?.slice(0,10) || Math.floor((t + 19800) / 86400)].join('|');
    if (day !== session || t < last) reset();
    session = day;
    last = t;
    // Nothing is read or stored while the main feed is distrusted. Earlier
    // candles stay, and the hole is seen by any return that needs it.
    if (s.blackout?.on) {
      // A first blackout publication after a reset has nothing behind it to
      // protect, but it still separates what follows from what came before.
      if(open)interrupt();else dark++;
      return missing('Fresh, timestamped cash quotes unavailable.');
    }
    const frame = batch?.input===s && batch?.session===day ? batch.frame : snapshot(s);
    if(batch && Object.isExtensible(batch)) Object.assign(batch,{input:s,session:day,frame});
    remember(t,frame);
    if (!frame) return missing('The configured Nifty basket exceeds 50 stocks or 100% weight.');
    open=true;
    sample(frame,t);
    // The observer's second publication of a flat second: the score and its wording are kept
    // for the pre-trigger frame, the item list and the tables are never read.
    const brief=batch?.brief===true;
    const scope=frame.quotes.size+'/50 fresh';
    const status=[frame.summary || 'Primary quotes only · full candle feed unavailable.'];
    if(frame.missing.length) status.push('Missing or stale · '+frame.missing.join(', '));
    const observer=s.mode==='live' ? frame.observer || 'Primary quotes only' : '';
    const dir = side==='CE' ? 1 : -1;
    if (!frame.quotes.size) return {...missing('No positive-weight Nifty stocks with fresh cash quotes.',status),scope,observer,
      facts:unscoredFacts(s,frame,dir,t)};
    let pair=comparisons.get(batch);
    if(!pair || pair.frame!==frame || pair.t!==t || pair.marked!==marked){
      const bases=spans.map(d=>before(t-d));
      const one=compare(frame,bases,true);
      const scored=new Map();
      for(const q of one.moves){q.index=scored.size;scored.set(q.sym,q);}
      // Only the private observer owns these two answers until encoding.
      // Browser callers keep independently mutable tables on each side.
      const job=window.observerInputs;
      const common=job?.state===s && job.shareStockTables===true && !s.pos && !brief ? {} : null;
      pair={frame,t,marked,bases,one,scored,common};
      if(batch && Object.isExtensible(batch))comparisons.set(batch,pair);
    }
    const {bases,one,scored}=pair;
    const shared=!s.pos && batch ? pair : null;
    const items=brief ? [] : overview();
    function overview() {
      pair.five??=compare(frame,[bases[1]],false);
      pair.fifteen??=compare(frame,[bases[2]],false);
      pair.close??=compare(frame,null,!one.weight);
      const basis=one.weight ? one : pair.close;
      const {estimates,untagged}=basis;
      const items=[
        ...status,
        `${frame.quotes.size}/50 fresh cash names · ${frame.omitted} stale, missing or ambiguous in the configured basket. A price may be up to ${LIMIT}s old by its own stamp.`,
        summary('1m',one,dir)+' · '+summary('5m',pair.five,dir)+' · '+summary('15m',pair.fifteen,dir),
        summary('Since close',pair.close,dir)+'. Contributions are signed for the '+(dir>0?'call':'put')+'.',
        ...explain(basis,dir)
      ];
      if (estimates.length) items.push('Estimated weights · '+estimates.join(', '));
      if (untagged) items.push(`${untagged} weights lack a precision tag.`);
      return items;
    }
    if (!one.weight) return {...missing('Waiting for matched 1m quotes. Any contributors shown use the previous close.',items),scope,observer,
      facts:brief ? undefined : unscoredFacts(s,frame,dir,t,shared)};
    // Partition the past 15 minutes. A single move cannot reappear in three
    // overlapping returns. Require continuity of symbol, source and weight.
    // Each move is measured against the stock's own usual move, estimated
    // only from minutes that had ended before that interval began.
    let support=0,opposition=0,covered=0,tilt=0,bridged=0,kept=0;
    let forSide=0,against=0,leader,drag;
    const attribution=[],paired=[];
    const horizons=[0,0,0], fractions=[.60,.25,.15];
    for(const q of one.moves) {
      if(q.source==='primary')paired.push(q.sym);
      const bp=dir*q.bp;
      if(bp>0){forSide++;leader??=q;}
      if(bp<0){against++;drag??=q;}
      let pro=0,con=0;
      if(q.cap1==null)setScales(q,t);
      for(let i=0;i<q.prices.length-1;i++){
        const allocation=fractions[i]*q.w;
        const cap=!i ? q.cap1 : i===1 ? q.cap5 : q.cap15;
        const move=Math.max(-1,Math.min(1,dir*100*(q.prices[i]/q.prices[i+1]-1)/cap));
        if(!i)tilt+=q.w*move;
        pro+=.20*allocation*Math.max(0,move);
        con+=.20*allocation*Math.max(0,-move);
        support+=allocation*Math.max(0,move);
        opposition+=allocation*Math.max(0,-move);
        covered+=allocation;
        horizons[i]+=q.w;
      }
      bridged+=q.bridged||0;
      kept+=q.kept||0;
      attribution.push({sym:q.sym,group:q.group,pro,con,net:pro-con,bp,windows:q.prices.length-1});
    }
    const value=Math.max(-100,Math.min(100,100*(support-opposition)/covered));
    // Quality is the share of the whole index allocation that was matched,
    // whichever path matched it. Unseen weight is never assumed to agree.
    const quality=Math.min(1,covered/100);
    if(paired.length) items.push('Primary at both 1m endpoints · '+paired.join(', '));
    items.push(`Matched weight · last 1m ${pct(horizons[0])} · preceding 4m ${pct(horizons[1])} · preceding 10m ${pct(horizons[2])}.`);
    if(bridged) items.push(bridged+' matched intervals span a new connection of the candle stream. Both ends are candles of the same name and weight date.');
    if(kept) items.push(kept+' matched intervals start at a candle stored before an interruption or reconnect of the main feed. Both ends are exchange-stamped candles of the same name and weight date. No main-feed quote crosses it.');
    const unmatched=[];
    for(const k of frame.quotes.keys())if(!scored.has(k))unmatched.push(k);
    if(unmatched.length)items.push('Fresh but no matching 1m endpoint · '+unmatched.join(', '));
    const byWeight=attribution.slice();
    attribution.sort((a,b)=>Math.abs(b.net)-Math.abs(a.net));
    // Accumulate each signed group in stable rank order, including the
    // original summation order at weight rounding boundaries.
    const withSide=[],againstSide=[],neutral=[],sectors=new Map();
    let total=0,top=0,proWeight=0,conWeight=0,flip;
    for(let i=0;i<attribution.length;i++){
      const x=attribution[i];
      if(x.net>0){withSide.push(x);proWeight+=scored.get(x.sym).w;}
      else if(x.net<0){againstSide.push(x);conWeight+=scored.get(x.sym).w;}
      else if(!x.net)neutral.push(x);
      if(!flip && x.net*x.bp<0)flip=x;
      total+=Math.abs(x.net);
      if(i<3)top+=Math.abs(x.net);
      if(x.group)sectors.set(x.group,(sectors.get(x.group)||0)+x.net);
    }
    const point=v=>v!==0&&Math.abs(v)<.0005?(v>0?'+<0.0005':'−<0.0005'):(v>0?'+':'')+near(v,3);
    const list=rows=>rows.map(x=>x.sym+' '+point(x.net)+' ('+x.windows+'/3)').join(' · ')||'none';
    const sorted=[...sectors].sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
    if(!brief) items.push('Scored contribution · points in the 20-point budget, with matched intervals in brackets.',
      'For · '+list(withSide),'Against · '+list(againstSide),'Neutral · '+list(neutral));
    if(sorted.length)items.push('Net by sector · '+sorted.map(([k,v])=>k+' '+point(v)).join(' · '));
    const concentrated=total && attribution.length>3 && top/total>.5
      ? ' Three names account for '+pct(100*top/total)+' of absolute net stock points.' : '';
    const leaders=[withSide[0],againstSide[0]].filter(Boolean).map(x=>x.sym+' '+point(x.net)).join(' · ');
    const sector=sorted[0];
    const sectorWarning=sector && total && Math.abs(sector[1])>total*.5 && attribution.length>1 ?
      ' '+sector[0]+' drives '+point(sector[1])+' points across the scored intervals.':'';
    const direction='Weighted vote · '+withSide.length+' for, '+againstSide.length+' against, '+neutral.length+' neutral.'+
      (leaders?' Largest for and against · '+leaders+' points.':'')+
      (flip?' '+flip.sym+' reverses its 1m direction over the scored history.':'')+concentrated+sectorWarning;
    const detail = `${forSide} support and ${against} oppose over 1m across ${one.moves.length}/50 stocks (${pct(one.weight)} of Nifty weight).` +
      (leader ? ` ${leader.sym} is the largest support (${sign(dir*leader.bp)} bp).` : '') +
      (drag ? ` ${drag.sym} is the largest drag (${sign(dir*drag.bp)} bp).` : '');
    const reason = 'The latest minute, preceding four and preceding ten receive 60%, 25% and 15% of each stock’s weight. A full vote is twice the stock’s own usual one-minute move, measured on earlier minutes only (never under 0.05%; 0.10% until five earlier minutes exist), times the square root of the interval’s minutes. Sector and cumulative returns add no votes.';
    const split=tilt*value<0?' The earlier intervals outweigh the last minute in the other direction.':'';
    const score={support,opposition,covered,horizons,bridged,kept,value,quality,byWeight};
    // The card's one line, in figures: how much of Nifty by index WEIGHT votes for THIS option and how much against it,
    // from the same stocks and the same net votes that make the points. The rest is neutral or was not seen: the share
    // seen is said under 80 %, a missing top-ten name always. Who drives the points is told in the detail.
    // The card breaks weight ties by subscription order, the tables by symbol.
    // Keep each ordering for the shared list, but check missing names afresh.
    if(faceRank?.from!==frame.listed)
      faceRank={from:frame.listed,top10:frame.listed.slice().sort((a,b)=>b.w-a.w).slice(0,10)};
    const gone=[];
    for(const n of faceRank.top10)if(!scored.has(n.sym))gone.push(n.sym);
    const share=total?100*top/total:0;
    const seen=Math.round(horizons[0]), ours=Math.round(proWeight);
    const theirs=Math.max(0,Math.min(Math.round(conWeight),seen-ours));   // rounding never adds up to more than was seen
    const face=ours+'% of Nifty for it · '+theirs+'% against'+(seen<80?' · '+seen+'% seen':'')+
      (gone.length?' · '+gone.slice(0,2).join(', ')+(gone.length>2?' +'+(gone.length-2):'')+' missing':'');
    return {value,quality,face,top3:share,gone,detail:detail+split+' '+direction.trim(),reason,items,observer,attribution,scope:one.moves.length+'/50 scored',
      overlap:Math.min(support,opposition)*.20,facts:brief ? undefined : facts(frame,dir,t,scored,score,bases[0],!!s.pos,shared)};
  }

  // Relative performance over the SAME last minute: the weighted basket's
  // return less the future's, both from the same two publications. The gap is
  // judged against its own size in earlier minutes. Cash and futures are
  // normally locked together, so a gap under its usual size reads "in step".
  // A larger return inside one minute does not show which moved first, so
  // nothing here is a lead. `read` keeps its old words for stored records;
  // `rel` is what the owner sees.
  function leadership(frame,t,set,names,base) {
    let total=0,w=0,sum=0;
    for(const n of names) {
      total+=n.w;
      const q=set.get(n.sym);
      if(!q)continue;
      w+=n.w;sum+=n.w*100*(q.prices[0]/q.prices[1]-1);
    }
    const out={weight:w,total,basket:null,future:null,gap:null,usual:null,ratio:null,seen:0,read:'No comparison',rel:'No comparison'};
    const stop=why=>{out.read=out.rel=why;return out;};
    if(!(w>0) || w<total/2) return stop('Too little weight matched');
    out.basket=sum/w;
    let then=null;
    // The future's earlier print must come from the same connection of the
    // main feed as the present one. It is a primary quote like any other.
    for(const f of base?.frames||[]) if(f.fut!=null && f.feed===frame.feed && fresh(base.target-f.futAt)) {then=f.fut;break;}
    if(frame.fut==null || then==null) return stop('Future not fresh at both ends');
    out.future=100*(frame.fut/then-1);
    out.gap=out.basket-out.future;
    const history=minutesPast(names,t-60);
    out.seen=history.past.length;
    if(out.seen<LEAST) return stop('Needs '+LEAST+' earlier minutes');
    if(history.usual==null){
      let sum=0;
      for(const x of history.past){
        const gap=x.b-x.f;
        sum+=gap*gap;
      }
      history.usual=Math.max(.005,Math.sqrt(sum/out.seen));
    }
    out.usual=history.usual;
    out.ratio=out.gap/out.usual;
    out.read=Math.abs(out.ratio)<1 ? 'In step' : out.gap*out.basket>0 ? 'Leads' : 'Lags';
    out.rel=Math.abs(out.ratio)<1 ? 'In step' : out.gap>0 ? 'Stronger than future' : 'Weaker than future';
    return out;
  }
  // Time order, counted and nothing more. For each pair of consecutive past
  // minutes: did the future's next minute go the way the basket's minute went
  // (basket first), and did the basket's next minute go the way the future's
  // went (future first, the fair comparison)? Minutes with no move on either
  // leg are left out. At most 36 such pairs exist in a session's kept marks,
  // they overlap, and one-minute marks cannot resolve a move of a few seconds,
  // so this module never calls the result a lead.
  function order(names,until) {
    const history=minutesPast(names,until);
    if(history.seq)return history.seq;
    const {past}=history, by=new Map(past.map(x=>[x.m,x]));
    const out={first:0,firstN:0,after:0,afterN:0,same:0,sameN:0};
    for(const x of past) {
      if(x.b && x.f){out.sameN++;if(x.b*x.f>0)out.same++;}
      const y=by.get(x.m-1);
      if(!y)continue;
      if(y.b && x.f){out.firstN++;if(y.b*x.f>0)out.first++;}
      if(y.f && x.b){out.afterN++;if(y.f*x.b>0)out.after++;}
    }
    history.seq=out;
    return out;
  }

  // Both sides of this publication have identical endpoints and sectors.
  // Resolve each name once. Keep this private in the comparison batch and
  // give each output its own rows. Signed votes still belong to each side.
  function rosterFacts(frame,t,moves,listed,lateNames) {
    const r2=n=>n==null || !finite(n) ? null : near(n,2);
    const sectors=new Map(),sources=[];
    let basket=0,changed=0;
    for(const n of listed) {
      basket+=n.w;
      let g=sectors.get(n.group);
      if(!g)sectors.set(n.group,g={w:0,got:[0,0,0],names:0});
      g.w+=n.w;
      const q=moves.get(n.sym), have=q ? q.prices.length-1 : 0;
      for(let i=0;i<have;i++)g.got[i]+=n.w;
      if(!have)g.names++;
      const f=frame.quotes.get(n.sym), price=q||f;
      const notes=[];
      if(lateNames.has(n.sym))notes.push('late');
      if(f){
        const a=marks.get(n.sym);
        let k=a ? a.length-1 : -1;
        while(k>=0 && a[k].pub>=t)k--;
        if(k>=0 && a[k].kind!==(f.kind||'primary')){changed++;notes.push('source changed');}
      }
      if(q?.kept)notes.push('interruption');
      if(q?.bridged)notes.push('reconnect');
      sources.push([n.sym,r2(n.w),n.group,
        q ? 'scored '+have+'/3' : f ? 'fresh, no 1m pair' : 'stale or missing',
        price ? (price.kind==='candle'?'candle':'primary') : null,
        q ? r2(t-q.ats[0]) : f ? r2(t-f.at) : null,
        q ? r2(q.ats[0]-q.ats[1]) : null,notes.join(' · ') || null]);
    }
    const sectorRows=[...sectors].map(([k,g])=>[k,r2(g.w),r2(g.got[0]),r2(g.w-g.got[0]),r2(g.w-g.got[1]),r2(g.w-g.got[2]),g.names])
      .sort((a,b)=>b[3]-a[3] || b[1]-a[1]);
    if(basket<99.999) sectorRows.push(['Not in the configured basket',r2(100-basket),0,r2(100-basket),r2(100-basket),r2(100-basket),null]);
    return {changed,sectorRows,sources};
  }

  // Badges, tables and the journal record. Built only from values already
  // computed for this reading. Nothing here feeds back into the score.
  const heavyweightNote=dir=>'Points are out of the 20-point stock budget, signed for the '+(dir>0?'call':'put')+'. Move ÷ usual compares the last minute with that stock’s own earlier minutes.';
  function unscoredFacts(s,frame,dir,t,batch){
    const job=window.observerInputs;
    if(s.pos||job?.state!==s||!job.shareStockTables)return facts(frame,dir,t,null,null,null,false,batch);
    // Without any matched prices there are no directional votes. Reuse the
    // private provenance only for this exact frame. Both the table note and
    // the journal side describe the requested contract, even for empty data.
    const prior=job.unscored;
    if(prior && prior.frame===frame && prior.t===t && prior.marked===marked && prior.cuts===cuts){
      const {badges,tables,record}=prior.result;
      const copy=tables.slice();
      copy[0]={...tables[0],note:heavyweightNote(dir)};
      return {badges,tables:copy,record:{...record,side:dir>0?'CE':'PE'}};
    }
    const result=facts(frame,dir,t,null,null,null,false,batch);
    job.unscored={frame,t,marked,cuts,result};
    return result;
  }
  function facts(frame,dir,t,scored,score,base,held=false,batch) {
    const r2=n=>n==null || !finite(n) ? null : near(n,2);
    const r3=n=>n==null || !finite(n) ? null : near(n,3);
    const signed=n=>(n>0?'+':n<0?'−':'')+Math.abs(near(n,2));
    // An unchanged basket is one shared list (see snapshot), so its order is kept with it.
    if(ranked?.from!==frame.listed) {
      const all=frame.listed.slice().sort((a,b)=>b.w-a.w || (a.sym<b.sym?-1:1));
      ranked={from:frame.listed,all,top10:all.slice(0,10)};
    }
    const listed=ranked.all;
    const moves=scored || new Map();
    const kinds={candle:0,primary:0};
    let weight1=0,full=0,oldest=0,own=0;
    // Seconds between the two prices of each scored interval, by their own
    // stamps: the effective endpoints, against the nominal 60, 240 and 600.
    const apart=[[Infinity,-Infinity],[Infinity,-Infinity],[Infinity,-Infinity]];
    for(const q of moves.values()) {
      kinds[q.kind==='candle'?'candle':'primary']++;
      weight1+=q.w;
      if(q.prices.length===4)full++;
      if(q.own!=null)own++;
      oldest=Math.max(oldest,t-q.ats[0]);
      for(let i=0;i<q.ats.length-1;i++) {
        const d=q.ats[i]-q.ats[i+1];
        apart[i][0]=Math.min(apart[i][0],d);apart[i][1]=Math.max(apart[i][1],d);
      }
    }
    const range=i=>{
      if(!finite(apart[i][0]))return null;
      const a=Number(apart[i][0].toFixed(1)), b=Number(apart[i][1].toFixed(1));
      return a===b ? String(a) : a+'–'+b;
    };
    const plural=n=>n+(n===1?' name':' names');
    const lateNames=frame.lateNames || new Set();
    const provenance=batch?.provenance ?? rosterFacts(frame,t,moves,listed,lateNames);
    if(batch)batch.provenance=provenance;
    const {changed,sectorRows,sources}=provenance;
    const horizons=score?.horizons||[0,0,0], covered=score?.covered||0;
    // Unseen allocation is everything in the index's 100 that has no matched
    // interval. The reading could move by a fifth of it in budget points.
    const unseen=Math.max(0,100-covered), pts=score ? .20*(score.support-score.opposition) : null;
    const worst=score ? pts-.20*unseen : null, best=score ? pts+.20*unseen : null;
    const canFlip=score ? Math.abs(score.support-score.opposition)<unseen : null;
    const gap=sectorRows.find(r=>r[3]>0);
    const heavy=listed.slice(0,12).map((n,i)=>{
      // byWeight preserves the original move order before attribution ranking.
      const q=moves.get(n.sym), x=q ? score.byWeight[q.index] : null;
      const move=q ? 100*(q.prices[0]/q.prices[1]-1) : null;
      return [n.sym,r2(n.w),r3(move),q && q.own!=null ? r3(q.own) : null,
        q && q.own!=null ? r2(move/Math.max(q.own,FLOOR/FULL)) : null,
        x ? r3(x.pro) : null, x ? r3(-x.con) : null, q ? (q.prices.length-1)+'/3' : sources[i][3],sources[i][4],sources[i][5]];
    });
    const top10=ranked.top10;
    // Both baskets and minute order are independent of option side. Their
    // primitive values are copied into separate output rows below.
    const lead=scored ? batch?.lead ?? leadership(frame,t,moves,top10,base) : null;
    const all=scored ? batch?.all ?? leadership(frame,t,moves,listed,base) : null;
    const bp=n=>n==null ? null : r2(100*n);
    const leadRow=(label,x)=>[label,r2(x.weight),bp(x.basket),bp(x.future),bp(x.gap),bp(x.usual),r2(x.ratio),x.seen,x.rel];
    const seq=batch?.seq ?? order(listed,t);
    if(batch){batch.lead=lead;batch.all=all;batch.seq=seq;}
    const badges=[];
    const count=moves.size, scoredN=score ? score.byWeight.length : 0;
    const since=cutAt==null ? null : t-cutAt, kept=score?.kept||0;
    badges.push({text:`${count}/50 scored · ${Number(weight1.toFixed(1))}% weight${finite(frame.weightDays)?' · static weights '+frame.weightDays+'d old':''}`,
      tone:weight1>=90?'plus':count?'need':'quiet'});
    badges.push({text:`${frame.mapped??'?'} mapped · ${frame.quotes.size} fresh · ${count} matched 1m · ${full} full 15m`,tone:'quiet'});
    if(score) badges.push({text:`Weight 1m ${Number(horizons[0].toFixed(1))}% · 4m ${Number(horizons[1].toFixed(1))}% · 10m ${Number(horizons[2].toFixed(1))}%`,tone:'quiet'});
    // Relative performance is a fact about one minute, not support for a side.
    if(lead && lead.ratio!=null)
      badges.push({text:lead.rel==='In step' ? 'Same minute · top 10 in step with future · gap '+signed(100*lead.gap)+' bp' :
        `Same minute · top 10 ${signed(100*lead.gap)} bp vs future · not a lead`,tone:'quiet'});
    else if(lead) badges.push({text:'Same-minute comparison: '+lead.rel.toLowerCase(),tone:'quiet'});
    if(gap) badges.push({text:`Missing: ${gap[0]} ${Number(gap[3].toFixed(1))}%`,tone:'need'});
    if(score) {
      badges.push({text:`Unseen weight could move ±${Number((.20*unseen).toFixed(2))} pts`+(canFlip?' · sign could flip':''),
        tone:canFlip?'need':'quiet'});
      // Stable descending order chooses the first maximum and last minimum.
      // Retain the original comparator for an exceptional non-finite input.
      let f,a;
      for(const x of score.byWeight){
        if(!finite(x.net)){
          const sorted=score.byWeight.slice().sort((a,b)=>b.net-a.net);
          f=sorted[0];a=sorted.at(-1);
          break;
        }
        if(!f||x.net>f.net)f=x;
        if(!a||x.net<=a.net)a=x;
      }
      if(f && f.net>0) badges.push({text:`Top for: ${f.sym} ${signed(f.net)} pts`,tone:'plus'});
      if(a && a.net<0) badges.push({text:`Top against: ${a.sym} ${signed(a.net)} pts`,tone:'minus'});
      if(score.bridged) badges.push({text:score.bridged+' intervals kept across a candle reconnect',tone:'quiet'});
      if(kept) badges.push({text:kept+' intervals rest on candles from before an interruption',tone:'need'});
    }
    if(frame.late) badges.push({text:`Stock process refused ${frame.late} late candles (over 5s)`+(lateNames.size?` · ${plural(lateNames.size)} now`:''),
      tone:lateNames.size?'need':'quiet'});
    if(count) badges.push({text:`Oldest price ${Number(oldest.toFixed(1))}s · limit ${LIMIT}s`,tone:'quiet'});
    // Ten fit. The two top names are also the first rows of the table below.
    for(const re of [/^Top against: /,/^Top for: /]) {
      const i=badges.length>10 ? badges.findIndex(b=>re.test(b.text)) : -1;
      if(i>=0)badges.splice(i,1);
    }
    const tables=[{title:'Heavyweights · top 12 by index weight',
      note:heavyweightNote(dir),
      head:['Name','Weight %','1m move %','Usual 1m %','Move ÷ usual','Points for','Points against','Intervals','Source','Age s'],rows:heavy}];
    // Only roster provenance and the same-minute comparison are independent
    // of direction. Never share weighted votes, point ranges or conclusions.
    const common=batch?.common;
    if(common?.sector)tables.push(common.sector);
    else tables.push({title:'Missing weight by sector',
      note:'Index weight with no matched price pair in each interval. Missing weight is never assumed to agree.',
      head:['Sector','Index weight %','Scored 1m %','Missing 1m %','Missing prior 4m %','Missing prior 10m %','Names missing'],rows:batch&&!common ? sectorRows.map(r=>r.slice()) : sectorRows});
    if(common)common.sector=tables.at(-1);
    if(lead&&common?.relative)tables.push(common.relative);
    else if(lead) tables.push({title:'Relative performance (same minute) · stock basket against the Nifty future',
      note:'Same two publications for both. Stronger: the basket’s return was above the future’s in that one minute. Weaker: below. A gap smaller than its usual size reads in step. It does not show which moved first. Shown only, not scored.',
      head:['Basket','Weight matched %','Basket bp','Future bp','Gap bp','Usual gap bp','Gap ÷ usual','Earlier minutes','Reading'],
      rows:[leadRow('Top 10 by weight',lead),leadRow('All listed names',all)]});
    if(lead&&common)common.relative=tables.at(-1);
    if(score) tables.push({title:'If the unseen weight all went one way',
      note:'Unseen is index allocation with no matched interval: '+Number(unseen.toFixed(2))+'% of 100.',
      head:['Case','Points of 20','Value if all seen'],
      rows:[['Reading now',r3(pts),r2(score.value)],
        ['Unseen all against',r3(worst),r2(score.support-score.opposition-unseen)],
        ['Unseen all for',r3(best),r2(score.support-score.opposition+unseen)]]});
    if(common?.prices)tables.push(common.prices);
    else tables.push({title:'Price source by name',
      note:'Candle: the separate one-second cash stream. Primary: the main feed’s own quote. A return never mixes the two. Ends apart: seconds between the last-minute pair’s two prices, by their own stamps. Late: the stock process refused its latest candle. Interruption, reconnect: the earlier end is a candle from before one.',
      head:['Name','Weight %','Sector','State','Source','Age s','1m ends apart s','Note'],
      rows:batch&&!common ? sources.map(r=>r.slice()) : sources});
    if(common)common.prices=tables.at(-1);
    const all50=n=>n===50 ? 'all 50' : 'not all 50';
    const firstRange=range(0);
    const ends=(span,nominal)=>span ? 'ends '+span+' s apart · nominal '+nominal : null;
    tables.push({title:'The 50-name index roster · coverage, freshness and time order',
      note:'The 50 names are the separate stock process’s dated index list. The main feed’s own stock quotes and each book’s own list are smaller and are not this count. Shown only, not scored.',
      head:['Check','Now','Out of','Note'],
      rows:[['Mapped by the stock process',frame.mapped??null,50,frame.mapped==null?null:all50(frame.mapped)],
        ['Fresh price · own stamp within '+LIMIT+' s',frame.quotes.size,50,all50(frame.quotes.size)],
        ['Matched one-minute pair',count,50,all50(count)],
        ['Scored',scoredN,50,all50(scoredN)],
        ['Matched weight · last 1m %',r2(horizons[0]),100,ends(firstRange,60)],
        ['Matched weight · prior 4m %',r2(horizons[1]),100,ends(range(1),240)],
        ['Matched weight · prior 10m %',r2(horizons[2]),100,ends(range(2),600)],
        ['Unseen allocation %',score ? r2(unseen) : null,100,score ? '±'+Number((.20*unseen).toFixed(2))+' pts'+(canFlip?' · sign could flip':'') : null],
        ['Oldest price used · s',count ? r2(oldest) : null,LIMIT,'page limit, by the price’s own stamp'],
        ['Late candles refused by the stock process',frame.late,null,frame.late==null ? 'not reported' :
          'over 5 s late on arrival · never reach this page · latest refused for '+plural(lateNames.size)],
        ['Names whose price source changed',changed,50,'against each name’s previous minute mark'],
        ['Intervals resting on a candle from before an interruption',kept,null,
          since==null ? 'no interruption since the last reset' : 'last interruption '+Number(since.toFixed(0))+' s ago · '+cuts+' so far'],
        ['Intervals across a candle-stream reconnect',score?.bridged||0,null,null],
        ['Basket minute, then future next minute · same direction',seq.first,seq.firstN,'time order not established'],
        ['Future minute, then basket next minute · same direction',seq.after,seq.afterN,'the fair comparison for the row above'],
        ['Same minute · same direction',seq.same,seq.sameN,null]]});
    const record={mapped:frame.mapped??null,listed:listed.length,fresh:frame.quotes.size,matched_1m:count,
      scored:score ? score.byWeight.length : 0,full_15m:full,src_candle:kinds.candle,src_primary:kinds.primary,
      bridged:score?.bridged||0,w_1m:r2(horizons[0]),w_4m:r2(horizons[1]),w_10m:r2(horizons[2]),
      covered:r2(covered),unseen:r2(unseen),pts:r3(pts),pts_worst:r3(worst),pts_best:r3(best),
      can_flip:canFlip==null ? null : canFlip?1:0,value:r2(score?.value),quality:r3(score?.quality),
      miss_sector:gap ? gap[0] : null,miss_sector_w:gap ? gap[3] : null,
      oldest_s:count ? r2(oldest) : null,limit_s:LIMIT,own_scale:own,plain_scale:count-own,
      lead:lead?.read ?? null,lead_ratio:r2(lead?.ratio),lead_w:r2(lead?.weight),
      basket_bp:bp(lead?.basket),future_bp:bp(lead?.future),gap_bp:bp(lead?.gap),gap_usual_bp:bp(lead?.usual),
      gap_all_bp:bp(all?.gap),weights_asof:frame.asof||null,side:dir>0?'CE':'PE',
      // docs/183 H-07. `lead` above keeps its old words; this is the reading shown.
      rel_1m:lead?.rel ?? null,
      // All 50 mapped, fresh, matched over one minute, scored: one digit each.
      all50:[frame.mapped,frame.quotes.size,count,scoredN].map(n=>n===50?1:0).join(''),
      // Counted time order: basket-first agreements / pairs, then future-first.
      order:seq.first+'/'+seq.firstN+';'+seq.after+'/'+seq.afterN+';same '+seq.same+'/'+seq.sameN,
      // late = candles the stock process refused / names so now. cut = interruptions
      // @ seconds since the last. kept = intervals on a pre-interruption candle.
      // ep = seconds between the one-minute endpoints. chg = names whose source changed.
      prov:'late='+(frame.late==null?'?':frame.late)+'/'+lateNames.size+';cut='+cuts+(since==null?'':'@'+Number(since.toFixed(0)))+
        ';kept='+kept+';ep='+(firstRange||'?').replace('–','-')+';chg='+changed};
    const out={badges:badges.slice(0,10),tables,record};
    // Page-only provenance for the live trade. Reuse the exact signed votes already
    // included in the stock budget. Keep the observer packet and journal unchanged.
    if(held && score && !window.evidenceObserver) Object.defineProperty(out,'tradeVotes',{
      value:score.byWeight.map(x=>{
        const q=moves.get(x.sym);
        return [x.sym,q.w,x.net,x.windows,q.kind==='candle'?'candle':'primary',q.ats[0]];
      })
    });
    return out;
  }
  stocks.reset = reset;
  stocks.interrupt = interrupt;
  window.ApexStocks = stocks;
})();
