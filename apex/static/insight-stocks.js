/* LIVE evidence 02. Nifty cash constituents only. Read the same quote snapshot for both
 * sides. No subscriptions, tick callbacks, timers or persistence. */
(() => {
  'use strict';
  const finite = Number.isFinite;
  const positive = n => finite(n) && n > 0;
  const fresh = age => finite(age) && age >= 0 && age <= 5;
  const pct = n => Number(n.toFixed(2)) + '%';
  const sign = n => (n > 0 ? '+' : '') + Number(n.toFixed(2));
  const missing = (reason, items=[]) => ({value:null, quality:0, detail:reason, reason, items});

  // Keep one sample per second for the longest requested lookback plus slack.
  const slots = new Array(905);
  let session, last;
  function reset() {
    slots.fill(null);
    session = last = null;
  }
  function before(target) {
    // Never pick a quote after the comparison time, even within the same second.
    for (let i = Math.floor(target); i >= Math.floor(target)-2; i--) {
      const f = slots[i % slots.length];
      if (f && f.at <= target && target - f.at <= 2) return f;
    }
    return null;
  }

  // One row per symbol. Prefer the same candle source for all 50. If a candle is
  // absent, allow a fresh primary quote for that symbol with the SAME dated weight.
  // Never splice different price sources or socket generations across a return.
  function universe(s) {
    if(s.mode!=='live' || !Array.isArray(window.niftyBreadth)) return null;
    const day=s.now?.slice(0,10);
    const b=window.niftyBreadth.find(x=>x?.day===day && positive(x.made) && x.made<=s.published_s);
    const dated=x=>typeof x==='string' && /^\d{4}-\d{2}-\d{2}$/.test(x) &&
      Number.isFinite(Date.parse(x)) && new Date(x).toISOString().slice(0,10)===x;
    if(!b || !dated(b.asof) || !dated(b.verified) || b.asof>b.verified || b.verified>day ||
       !b.stream || !Array.isArray(b.stocks) || b.stocks.length!==50) return null;
    const seen=new Set(), primary=new Map(), rows=[];
    for (const e of s.eq||[]) if(e?.sym) primary.set(e.sym,primary.has(e.sym)?null:e);
    let weight=0, candles=0, fallback=0;
    const alive=s.published_s-b.made<=3.5;
    for(const row of b.stocks) {
      if(!Array.isArray(row)) return null;
      const [sym,wn,group,at,price]=row;
      if(typeof sym!=='string' || !sym || sym!==sym.trim().toUpperCase() || seen.has(sym) || !positive(wn)) return null;
      seen.add(sym);weight+=wn;
      const e=primary.get(sym), cash=fresh(e?.age_s) && positive(e?.ltp);
      const candle=alive && positive(at) && at<=b.made && fresh(s.published_s-at) && positive(price);
      if(candle) candles++;else if(cash) fallback++;
      rows.push({sym,wn,group,wtag:'dated',source:candle?b.stream:'primary',
        ltp:candle?price:cash?e.ltp:null,age_s:candle?s.published_s-at:cash?e.age_s:null,
        chg:cash?e.chg:null});
    }
    if(Math.abs(weight-100)>.001) return null;
    return {rows,summary:`${alive?b.status:'Candle feed stale'} · ${b.resolved}/50 mapped · ${candles} candles · ${fallback} primary quotes. Weights as of ${b.asof}.`};
  }

  function snapshot(s) {
    const full=universe(s);
    const rows = new Map(), ids = new Map(), conflicts = new Set();
    for (const e of full?.rows || s.eq || []) {
      if (!positive(e?.wn) || typeof e.sym !== 'string' || e.wtag === 'n/a') continue;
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
      if (!prev || !fresh(prev.age_s) || (fresh(e.age_s) && e.age_s < prev.age_s)) rows.set(sym,e);
    }
    const quotes = new Map();
    let weight = 0;
    for (const [sym, e] of rows) {
      weight += e.wn;
      if (conflicts.has(sym) || !fresh(e.age_s) || !positive(e.ltp)) continue;
      quotes.set(sym,{sym, w:e.wn, tag:e.wtag, price:e.ltp, day:e.chg, group:e.group, source:e.source});
    }
    if (rows.size > 50 || weight > 100.000001) return null;
    return {
      at:s.published_s, quotes, omitted:rows.size-quotes.size, summary:full?.summary,
      missing:[...rows.keys()].filter(k=>!quotes.has(k)),
      spot:positive(s.spot) && fresh(s.spot_range?.age) ? s.spot : null
    };
  }

  function compare(frame, base, dir, close=false) {
    const moves = [];
    let weight=0, net=0, tilt=0;
    for (const q of frame.quotes.values()) {
      const first = base?.quotes.get(q.sym);
      if (!close && (!first || first.w !== q.w || first.tag !== q.tag || first.source!==q.source)) continue;
      const change = close ? q.day : (q.price / first.price - 1) * 100;
      if (!finite(change) || change <= -100 || !finite(change*q.w)) continue;
      // Percentage weight times percentage return equals contribution in index bp.
      const bp = dir * change * q.w;
      moves.push({...q, bp});
      net += bp;
      weight += q.w;
      tilt += q.w * Math.max(-1,Math.min(1,dir * change / 0.10));
    }
    const pts = base?.spot ? net * base.spot / 10000 : null;
    return {moves, weight, net, tilt, pts};
  }
  function summary(label, m) {
    if (!m?.weight) return label + ' unavailable';
    const pts = finite(m.pts) ? ` (≈ ${sign(m.pts)} pts)` : '';
    return `${label} ${sign(m.net)} bp${pts} on ${pct(m.weight)} weight`;
  }

  function explain(m) {
    if (!m?.weight) return [];
    const sorted = m.moves.sort((a,b) => Math.abs(b.bp)-Math.abs(a.bp));
    const withSide = sorted.filter(x=>x.bp>0), against = sorted.filter(x=>x.bp<0);
    const names = a => a.map(x => `${x.sym} ${sign(x.bp)}`).join(' · ') || 'none';
    const items = [
      `Support (bp) · ${names(withSide)}`,
      `Against (bp) · ${names(against)}`
    ];
    const flat=sorted.filter(x=>!x.bp);
    if (flat.length) items.push('Unchanged · ' + flat.map(x=>x.sym).join(', '));
    const sectors = new Map();
    let gross = 0, top = 0;
    sorted.forEach((x,i) => {
      gross += Math.abs(x.bp);
      if (i<3) top += Math.abs(x.bp);
      if (x.group) sectors.set(x.group,(sectors.get(x.group)||0)+x.bp);
    });
    if (sectors.size) {
      const ranked = Array.from(sectors).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]));
      items.push('Sectors (bp) · ' + ranked.map(([k,v]) => k+' '+sign(v)).join(' · '));
    }
    if (gross && sorted.length>=3) {
      const rest=sorted.slice(3);
      items.push(`Top three account for ${pct(100*top/gross)} of absolute movement.` +
        (rest.length ? ` Outside them, ${rest.filter(x=>x.bp>0).length} support and ${rest.filter(x=>x.bp<0).length} oppose.` : ''));
    }
    return items;
  }

  function stocks(s,side,batch) {
    if (side !== 'CE' && side !== 'PE') return missing('Choose a call or put.');
    const t = s?.published_s;
    if (!positive(t) || s.blackout?.on || (!Array.isArray(s.eq) && !Array.isArray(window.niftyBreadth))) {
      reset();
      return missing('Fresh, timestamped cash quotes unavailable.');
    }
    const day = [s.mode,s.now?.slice(0,10) || Math.floor((t + 19800) / 86400),s.reconnects,s.blackout?.gaps_today].join('|');
    if (day !== session || t < last) reset();
    session = day;
    last = t;
    const frame = batch?.input===s && batch?.session===day ? batch.frame : snapshot(s);
    if(batch && Object.isExtensible(batch)) Object.assign(batch,{input:s,session:day,frame});
    slots[Math.floor(t) % slots.length] = frame;
    if (!frame) return missing('The configured Nifty basket exceeds 50 stocks or 100% weight.');
    const scope=frame.quotes.size+'/50 fresh';
    const status=[frame.summary || 'Primary quotes only · full candle feed unavailable.'];
    if(frame.missing.length) status.push('Missing or stale · '+frame.missing.join(', '));
    if (!frame.quotes.size) return {...missing('No positive-weight Nifty stocks with fresh cash quotes.',status),scope};
    const dir = side==='CE' ? 1 : -1;
    const bases=[60,300,900].map(d=>before(t-d));
    const [one,five,fifteen] = bases.map(b=>compare(frame,b,dir));
    const close=compare(frame,null,dir,true);
    const basis=one.weight ? one : close;
    const estimates=basis.moves.filter(x=>x.tag==='estimate').map(x=>x.sym);
    const untagged=basis.moves.filter(x=>!['exact','estimate','dated'].includes(x.tag)).length;
    const items=[
      ...status,
      `${frame.quotes.size}/50 fresh cash names · ${frame.omitted} stale, missing or ambiguous in the configured basket.`,
      summary('1m',one)+' · '+summary('5m',five)+' · '+summary('15m',fifteen),
      summary('Since close',close)+'. Contributions are signed for the '+(dir>0?'call':'put')+'.',
      ...explain(basis)
    ];
    if (estimates.length) items.push('Estimated weights · '+estimates.join(', '));
    if (untagged) items.push(`${untagged} weights lack a precision tag.`);
    if (!one.weight) return {...missing('Waiting for matched 1m quotes. Any contributors shown use the previous close.',items),scope};
    const forSide=one.moves.filter(x=>x.bp>0).length, against=one.moves.filter(x=>x.bp<0).length;
    // Partition the past 15 minutes. A single move cannot reappear in three
    // overlapping returns. Require continuity of symbol, source and weight.
    let support=0,opposition=0,covered=0;
    const horizons=[0,0,0], fractions=[.60,.25,.15], caps=[.10,.20,.10*Math.sqrt(10)];
    for(const q of one.moves) {
      let right=q;
      for(let i=0;i<3;i++){
        const left=bases[i]?.quotes.get(q.sym);
        if(!left || left.w!==q.w || left.tag!==q.tag || left.source!==q.source) break;
        const allocation=fractions[i]*q.w;
        const move=Math.max(-1,Math.min(1,dir*100*(right.price/left.price-1)/caps[i]));
        support+=allocation*Math.max(0,move);
        opposition+=allocation*Math.max(0,-move);
        covered+=allocation;
        horizons[i]+=q.w;
        right=left;
      }
    }
    const value=Math.max(-100,Math.min(100,100*(support-opposition)/covered));
    const quality=Math.min(1,covered/100);
    items.push(`Matched weight · last 1m ${pct(horizons[0])} · preceding 4m ${pct(horizons[1])} · preceding 10m ${pct(horizons[2])}.`);
    // explain() has ranked these by absolute contribution. Use direction-specific
    // labels even for puts, where a falling heavyweight is supportive.
    const leader = one.moves.find(x=>x.bp>0), drag = one.moves.find(x=>x.bp<0);
    const detail = `${forSide} support and ${against} oppose over 1m across ${one.moves.length}/50 stocks (${pct(one.weight)} of Nifty weight).` +
      (leader ? ` ${leader.sym} leads support (${sign(leader.bp)} bp).` : '') +
      (drag ? ` ${drag.sym} is the largest drag (${sign(drag.bp)} bp).` : '');
    const reason = 'The latest minute, preceding four and preceding ten receive 60%, 25% and 15% of each stock’s weight. Absolute caps are 0.10%, 0.20% and 0.316%. Sector and cumulative returns add no votes.';
    const split=one.tilt*value<0?' The earlier intervals outweigh the last minute in the other direction.':'';
    return {value,quality,detail:detail+split,reason,items,scope:one.moves.length+'/50 scored',
      overlap:Math.min(support,opposition)*.20};
  }
  stocks.reset = reset;
  window.ApexStocks = stocks;
})();
