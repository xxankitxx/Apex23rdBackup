// Dashboard only. Each factor owns one slot. Positions, book agreement and P&L never vote.
(() => {
  'use strict';
  const owners = [
    ['anchor','AVWAP',15], ['stocks','Nifty stocks',20], ['flow','Queue change',30],
    ['position','Open interest',12], ['structure','Support & resistance',15], ['sellers','Wing IV change',8]
  ];
  const valid = Number.isFinite;
  const split=rows=>rows.map(x=>[Math.max(x.points,0)+x.overlap,Math.max(-x.points,0)+x.overlap,x.budget*x.quality]);
  const sideName = side => side === 'CE' ? 'call' : 'put';
  const sig = n => !valid(n) ? '—' : (Number(n.toFixed(2)) > 0 ? '+' : '') + Number(n.toFixed(2));
  const pct = n => Number(n.toFixed(2)) + '%';
  const sentence = s => s ? String(s).trim().replace(/([^.!?])$/, '$1.') : '';
  const weight = (r, i) => {
    const [id,label,budget] = owners[i];
    const ok = r && valid(r.value) && Math.abs(r.value) <= 100 && valid(r.quality) && r.quality > 0 && r.quality <= 1;
    const value = ok ? r.value : null, quality = ok ? r.quality : 0;
    const points=budget*quality*value/100;
    // Recover agreement and disagreement inside each of the six budgets.
    // The sum of their magnitudes cannot exceed its covered allocation.
    const overlap=ok && valid(r.overlap) ?
      Math.max(0,Math.min(r.overlap,(budget*quality-Math.abs(points))/2)) : 0;
    return {id,label,budget,value,quality,points,overlap,breakdown:r?.breakdown,
      detail:r?.detail || r?.reason || 'No verified reading.', scope:r?.scope || '', matrix:r?.matrix,
      reason:r?.reason || '', items:Array.isArray(r?.items) ? r.items.slice(0,60) : []};
  };

  // Same thresholds as design 157. Bound the unknown remainder and require robustness
  // to the worst possible counter-vote. Do not round before comparing thresholds.
  function assess(raw, essential, pending) {
    const rows = owners.map(([id],i) => weight(raw[id],i));
    let p = 0, n = 0, coverage = 0;
    for (const r of rows) {
      p += Math.max(0,r.points)+r.overlap; n += Math.max(0,-r.points)+r.overlap;
      coverage += r.quality*r.budget;
    }
    coverage=Math.min(100,coverage);
    if (Math.abs(coverage-75)<1e-12) coverage=75;
    const gross=p+n, net=p-n, missing=100-coverage, lo=net-missing, hi=net+missing;
    const conflict=gross ? 2*Math.min(p,n)/gross : null, contested=gross>=30 && conflict>=.5;
    const robust=Math.min(p,n)+missing < Math.max(p,n)/3;
    const available=coverage>=75 && essential === true && rows[2].quality>0;
    const counter=rows[0].quality>0 && raw.anchor?.confirmation*net<0;
    const grade=!available ? 'Insufficient evidence' : pending || contested || counter || !robust ? 'Mixed' :
      lo>=35 ? 'Well supported' : hi<=-35 ? 'Poorly supported' : 'Mixed';
    return {rows, p, n, net,coverage, lo, hi, conflict, contested, pending, essential,counter,
      score:available ? net : null, grade};
  }

  function describe(a) {
    const {rows,p,n,coverage,score,contested,pending,essential,grade} = a;
    const anchor=rows[0], flow=rows[2], parts=[];
    const split=rows.filter(r=>r.overlap>=.5).map(r=>r.label);
    if (score==null && coverage>0) parts.push(`Observed balance ${sig(a.net)} points. The full LIVE score is unavailable.`);
    if (anchor.quality) parts.push(sentence(anchor.detail));
    else parts.push('AVWAP unavailable. '+sentence(anchor.detail));
    if (anchor.quality && (pending || anchor.breakdown)) parts.push(sentence(anchor.reason || 'The chart confirmation sequence is incomplete.'));
    const overview=parts.join(' ');
    parts.length=0;
    for(const r of rows.slice(1)){
      if(r.quality){
        parts.push(`${r.label} (${sig(r.points)} pts) · ${sentence(r.detail)}`);
        if(r.id==='structure' && r.reason)parts.push(sentence(r.reason));
      }else parts.push(`${r.label} unavailable. ${sentence(r.detail)}`);
    }
    const details=parts.join(' ');
    parts.length=0;
    if (!p && !n) parts.push(coverage ? 'The available readings show no directional push.' : 'No direction is established yet.');
    if(split.length)parts.push('Substantial offsetting evidence within '+split.join(', ')+'.');
    if (contested) parts.push('Both sides carry meaningful evidence. The net score hides some of that disagreement.');
    if (!essential) {
      parts.push('The selected contract still needs fresh order flow and enough verified bid size for the full quantity.');
      if(flow.reason && !flow.quality && flow.reason!==flow.detail)parts.push(sentence(flow.reason));
    }
    if (coverage<75) parts.push(`Only ${pct(coverage)} of the evidence budget is covered. The minimum is 75%.`);
    if(a.counter) parts.push('The selected pair’s sequence points against the combined readings.');
    else if (score != null && grade==='Mixed' && !pending && !contested) parts.push('The balance or its uncertainty leaves no clear directional grade.');
    if (grade==='Well supported') parts.push('The evidence still favours this purchase after allowing for missing inputs.');
    if (grade==='Poorly supported') parts.push('Opposition outweighs support even after allowing for missing inputs.');
    return [overview,details,parts.filter(Boolean).join(' ')].filter(Boolean).join('\n');
  }

  function read(fn, s, side, aux) {
    try { return fn?.(s,side,aux) || {}; }
    catch { return {}; }  // a malformed factor cannot hide the others
  }
  function shared(s, side, stockFrame) {
    const aux = {sideWatch:window.apexSideWatch};
    const l=read(window.ApexLevels,s,side,aux);
    return {anchor:l.anchor, structure:l.structure, stocks:read(window.ApexStocks,s,side,stockFrame)};
  }
  function evaluate(s, side, strike, base,display,flows) {
    const pos=s.pos, lot=s.lot_size, capital=s.book?.capital;
    const matches=s.heroes?.filter(r=>r?.rr===side && r.strike===strike);
    const quote=matches?.length===1?matches[0]:null;
    const qty=pos ? pos.qty : valid(capital) && Number.isSafeInteger(lot) && lot>0 && valid(quote?.ask) && Math.round(quote.ask*100)>0
      ? Math.floor(Math.round(capital*100)/(lot*Math.round(quote.ask*100)))*lot : null;
    const f=read(flows,s,side,{strike, qty});
    const same=!pos || pos.rr===side && pos.key===`NIFTY|OPT|${s.w0}|${strike}|${side}` && (!pos.expiry||pos.expiry===s.w0);
    const flow=same && f.flow?.strike===strike ? f.flow : {reason:'The selected contract has no matching current quote.'};
    const essential=!!quote && flow.essential===true && Number.isSafeInteger(qty) && qty>0;
    const anchor=base.anchor?.forStrike?.(strike,display) || base.anchor;
    const a=assess({...base, anchor, flow, position:same ? f.position : null, sellers:same ? f.sellers : null},
                   essential, anchor?.pending!==false || anchor?.value==null);
    // Unselected candidates are frozen numerically. Format their paragraphs
    // only if the corresponding trade actually arrives.
    return {...a,side,strike,qty,at:s.published_s,clock:s.now.slice(11),text:display?describe(a):null};
  }

  // Use the last complete published frame at or before the trigger. A newly opened
  // tab, disconnected feed, unmatched contract or long gap can never backfill one.
  const identity = p => JSON.stringify([p.key, p.t_in, p.src, p.trigger_t]);
  const contract = (s, side, k) => `NIFTY|OPT|${s.w0}|${k}|${side}`;
  function create() {
    let scope='', frames=[], records=new Map(), active='', last=0, stream='';
    function reset() {
      last=0; frames=[];
      for (const source of [window.ApexLevels,window.ApexStocks,window.ApexFlows]) {
        try { source?.reset?.(); } catch { /* advisory only */ }
      }
    }
    function switchSession(s) {
      const next='apex.evidence.v4.'+JSON.stringify([s.mode,s.champion,s.now.slice(0,10),
        s.conductor?.policy??null,[...(s.conductor?.features||[])].sort(),!!s.conductor?.fault]);
      if (scope===next) return;
      reset(); scope=next; active=''; records.clear();
      // Reload within this browser tab only. Never mix simulations with the live journal.
      if (s.mode!=='live') return;
      try {
        const saved=JSON.parse(window.sessionStorage.getItem(scope) || '[]');
        for (const [key,r] of saved.slice(-32)) {
          if (typeof key==='string' && r && valid(r.at) && typeof r.grade==='string' &&
              typeof r.text==='string' && (r.score===null || valid(r.score))) records.set(key,r);
        }
      } catch { records.clear(); }
    }
    function pin(s,p) {
      const id=identity(p);
      if (id===active || records.has(id)) return;
      const t=p.trigger_t;
      if (!valid(t) || !valid(p.t_in) || t>p.t_in || p.t_in>s.published_s || !p.key) return;
      const f=frames.findLast(frame=>frame.at<=t && t-frame.at<=1.25 && frame.data.has(p.key));
      const r=f?.data.get(p.key);
      if (!r || r.side!==p.rr || r.strike!==p.strike) return;
      const {at,clock,score,grade,coverage,qty}=r;
      const text=r.text??describe(r);
      const factors=r.rows.map(({points,quality})=>quality?points:null);
      records.set(id,{at,clock,score,grade,text,coverage,qty,factors,split:split(r.rows),lead:t-at});
      while (records.size>32) records.delete(records.keys().next().value);
      if (s.mode==='live') {
        try { window.sessionStorage.setItem(scope,JSON.stringify([...records])); } catch { /* memory only */ }
      }
    }
    function next(s,side,selected) {
      switchSession(s);
      const now=s.published_s, pos=s.pos;
      if (!valid(now) || now<=0 || s.blackout?.on || s.health?.lag_s>5 || s.conductor?.inputs?.paused ||
          pos?.unresolved || s.mode==='live' && s.feed!=='LIVE') {
        reset();
        const a=assess({},false,true);
        return {current:{...a,side:pos?.rr||side,strike:pos?.strike??selected??s.atm,
          text:'Market data unavailable. Waiting for a fresh observation.'},other:null,reviews:review(s)};
      }
      const key=[s.w0,s.reconnects,s.blackout?.gaps_today].join('/');
      if (now<last || now-last>4.5 || key!==stream) { reset(); stream=key; }
      const fresh=now!==last;
      last=now;
      if (pos && !pos.adjustment) { pin(s,pos); active=identity(pos); } else active='';
      const trades=(s.trades || []).filter(t=>!t.adjustment);
      if (fresh) for (const t of trades.slice(0,3)) pin(s,t);
      const focus=pos?.rr || side;
      const strike=pos?.strike ?? selected ?? s.atm;
      const stockFrame={};
      const base=shared(s,focus,stockFrame);
      // Prepare once for both sides and every possible pre-trigger contract.
      let flows=window.ApexFlows;
      try {
        if(flows?.prepare){
          const batch=flows.prepare(s);
          flows=(_,rr,aux)=>batch(rr,aux);
        }
      }catch{flows=null;}
      const current=evaluate(s,focus,strike,base,true,flows);
      let other=null;
      if (!pos) {
        const opp=focus==='CE'?'PE':'CE', otherBase=shared(s,opp,stockFrame);
        other=evaluate(s,opp,s.atm,otherBase,false,flows);
        other.text=describe(other);
        if (fresh) {
          const data=new Map();
          for (const h of (s.heroes || []).slice(0,16)) {
            if (!['CE','PE'].includes(h?.rr) || !valid(h.strike)) continue;
            const view=h.rr===focus ? current : other;
            // Only visible readings need a copy of the two anchor tables.
            const r=h.strike===view.strike ? view : evaluate(s,h.rr,h.strike,h.rr===focus ? base : otherBase,false,flows);
            data.set(contract(s,h.rr,h.strike),r);
          }
          frames.push({at:now,data});
        }
      }
      frames=pos ? [] : frames.filter(f=>now-f.at<=5).slice(-192);
      const reviews=review(s);
      return {current,other,reviews};
    }
    function review(s) {
      switchSession(s);
      return [...(s.pos && !s.pos.adjustment?[s.pos]:[]),...(s.trades||[]).filter(t=>t && !t.adjustment).slice(0,25)]
        .map(trade=>({trade,entry:records.get(identity(trade)),held:trade===s.pos}));
    }
    return {next,reset,review};
  }
  window.ApexEvidence={create,assess,describe,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
})();
