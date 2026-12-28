// Dashboard only. Each factor owns one slot. Positions, book agreement and P&L never vote.
(() => {
  'use strict';
  const owners = [
    ['anchor','AVWAP',15], ['stocks','Nifty stocks',20], ['flow','Queue change',30],
    ['position','Open interest',12], ['structure','Support & resistance',15], ['sellers','Seller pressure · wing IV proxy',8]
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
      levels:id==='position'?r?.levels:undefined,
      reactions:id==='structure'?r?.reactions:undefined,
      observer:id==='stocks'?r?.observer:undefined,
      // Structured drill-down for the page and the journal. Never read by the score.
      facts:r?.facts && typeof r.facts==='object' ? r.facts : undefined,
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
    const counter=rows[0].quality>0 && raw.anchor?.confirmation*(p-n)<0;
    return {rows,...verdict(p,n,coverage,essential,rows[2].quality>0,pending,counter)};
  }

  // Resolve a restored entry by the same unrounded arithmetic as the live display.
  function verdict(p,n,coverage,essential,queue,pending,counter) {
    coverage=Math.min(100,coverage);
    if (Math.abs(coverage-75)<1e-12) coverage=75;
    const gross=p+n, net=p-n, missing=100-coverage, lo=net-missing, hi=net+missing;
    const conflict=gross ? 2*Math.min(p,n)/gross : null, contested=gross>=30 && conflict>=.5;
    const robust=Math.min(p,n)+missing < Math.max(p,n)/3;
    const available=coverage>=75 && essential === true && queue;
    const grade=!available ? 'Insufficient evidence' : pending || contested || counter || !robust ? 'Mixed' :
      lo>=35 ? 'Well supported' : hi<=-35 ? 'Poorly supported' : 'Mixed';
    return {p, n, net,coverage, lo, hi, conflict, contested, pending, essential,counter,robust,
      score:available ? net : null, grade};
  }

  // ---- Idea 7 (docs/181 section 7): one reading, three adjacent explanations ----
  // Roster names as the owner knows them (docs/181 section 8). Display only.
  const BOOKS={ts_c20_9y:'Leader',spot_orb45:'Opening range',apex_edge:'Pullback',noise_brk:'Breakout',spot_pb45:'Filler'};
  const bookName=k=>typeof k==='string' && Object.hasOwn(BOOKS,k) ? BOOKS[k] : (typeof k==='string' && k ? k : 'The source book');
  const whole=n=>Number.isSafeInteger(n) ? n.toLocaleString('en-IN') : '—';
  const two=n=>valid(n) ? Number(n.toFixed(2)) : '—';
  // Below this covered weight a balance is described, never presented as a lean.
  const THIN=25;

  // Facts of THIS publication only: who holds, what the other books hold now,
  // and what the holder's own rules will do next. Never a remembered state.
  function context(s) {
    const p=s.pos, out={clock:typeof s.now==='string' ? s.now.slice(11) : null, held:!!p};
    if(!p) return out;
    out.src=p.src ?? null; out.exitPlan=p.exit_plan ?? null;
    const al=s.conductor?.alignment;
    if(al && al.key===p.key && al.t_in===p.t_in && !al.stale && Array.isArray(al.rows)) {
      const ok=r=>r && typeof r.book==='string' && !r.stale && !r.unresolved;
      const pick=state=>al.rows.filter(r=>ok(r) && r.state===state).slice(0,6)
        .map(r=>[r.book,Number.isSafeInteger(r.strike)?r.strike:null,['CE','PE'].includes(r.rr)?r.rr:null]);
      out.peers={for:pick('for'),against:pick('against'),neutral:pick('neutral').length,
        unknown:al.rows.filter(r=>!ok(r) || !['for','against','neutral'].includes(r.state)).length};
    }
    const next=[];
    if(valid(p.stop_pts)) next.push('stop '+two(p.stop_pts)+' pts away');
    if(valid(p.premium_stop_pct)) next.push('premium stop −'+two(Math.abs(p.premium_stop_pct))+'%');
    if(valid(p.premium_target_pct)) next.push('premium target +'+two(p.premium_target_pct)+'%');
    if(valid(p.lock_pct)) next.push('profit lock from +'+two(p.lock_pct)+'%');
    if(typeof p.time_exit==='string' && /^\d\d:\d\d$/.test(p.time_exit)) next.push('time exit '+p.time_exit);
    out.next=next.slice(0,4);
    return out;
  }

  // Direction, completeness and full-quantity exit, each said separately.
  // A thin covered budget is never given a direction tone.
  function dials(a) {
    const cov=valid(a.coverage) ? a.coverage : 0, net=valid(a.net) ? a.net : 0;
    let direction;
    if(!(cov>0)) direction={tone:'quiet',text:'No direction yet'};
    else if(a.score!=null) direction={tone:a.grade==='Well supported'?'plus':a.grade==='Poorly supported'?'minus':'quiet',
      text:a.grade+' · '+sig(a.score)};
    else if(cov<THIN) direction={tone:'quiet',text:'Too little to lean · '+sig(net)+' on '+two(cov)+' covered'};
    else direction={tone:'quiet',text:(Math.abs(net)<1?'Balanced':net>0?'Leaning for':'Leaning against')+
      ' · '+sig(net)+' on '+two(cov)+' covered · ungraded'};
    const gaps=(a.rows||[]).map(r=>[r.label,r.budget*(1-r.quality)]).filter(x=>x[1]>.5).sort((x,y)=>y[1]-x[1]);
    const short=l=>String(l).split(' · ')[0];
    const completeness={tone:cov>=75?'plus':'need',text:two(cov)+' of 100 covered'+
      (gaps.length?' · missing '+gaps.slice(0,2).map(x=>short(x[0])+' '+two(x[1])).join(', '):'')};
    const q=a.qty, b=a.bidQty;
    const exit=!Number.isSafeInteger(q)||q<1 ? {tone:'need',text:'Exit · full quantity unknown'} :
      !Number.isSafeInteger(b)||b<1 ? {tone:'need',text:'Exit · top-bid size unavailable for '+whole(q)+' units'} :
      b>=q ? {tone:'plus',text:'Exit · top bid shows '+whole(b)+' for '+whole(q)+' units'} :
      {tone:'minus',text:'Exit · top bid covers '+whole(b)+' of '+whole(q)+' units'};
    return [{k:'Direction',...direction},{k:'Evidence',...completeness},{k:'Exit',...exit}];
  }

  // One factual paragraph from this observation alone: who entered, who
  // disagrees now, what supports and threatens it, how complete the evidence
  // is, how much can be sold, and what the holder's rules do next.
  function brief(a) {
    const c=a.context;
    if(!c || !Array.isArray(a.rows)) return '';
    const leg=(a.strike??'—')+' '+sideName(a.side), out=[];
    out.push(c.held ? bookName(c.src)+' holds '+whole(a.qty)+' of the '+leg+'.' :
      'Flat. Reading the '+leg+(Number.isSafeInteger(a.qty)&&a.qty>0?' at an all-in '+whole(a.qty)+' units.':'.'));
    if(c.held) {
      const say=list=>list.map(([b,k,rr])=>bookName(b)+(k&&rr?' ('+k+' '+rr+')':'')).join(', ');
      out.push(c.peers ? 'Other books at '+(c.clock||'this publication')+' · '+
        (c.peers.against.length?say(c.peers.against)+' against':'none against')+' · '+
        (c.peers.for.length?say(c.peers.for)+' with it':'none with it')+
        (c.peers.neutral?' · '+c.peers.neutral+' flat':'')+(c.peers.unknown?' · '+c.peers.unknown+' unavailable':'')+'.' :
        'The other books’ current positions are unavailable for this publication.');
    }
    const seen=a.rows.filter(r=>r.quality>0);
    const pts=r=>r.label.split(' · ')[0]+' '+sig(r.points);
    const pro=seen.filter(r=>r.points>=.005).sort((x,y)=>y.points-x.points).slice(0,2);
    const con=seen.filter(r=>r.points<=-.005).sort((x,y)=>x.points-y.points).slice(0,2);
    out.push(pro.length?'Supporting · '+pro.map(pts).join(', ')+' points.':'No reading supports it now.');
    out.push(con.length?'Threatening · '+con.map(pts).join(', ')+' points.':'No reading opposes it now.');
    const gone=a.rows.filter(r=>!(r.quality>0)).map(r=>r.label.split(' · ')[0]);
    if(gone.length) out.push('Not available · '+gone.join(', ')+'.');
    const cov=valid(a.coverage)?a.coverage:0;
    out.push(cov>0 ? 'The readings cover '+two(cov)+' of 100 points. The observed balance is '+sig(a.net)+
      (cov<100?' and the missing inputs could move it between '+sig(a.lo)+' and '+sig(a.hi):'')+'.' :
      'No reading is available yet.');
    const [, , exit]=dials(a);
    out.push(exit.text.replace(/^Exit · /,'').replace(/^./,x=>x.toUpperCase())+' at this instant.');
    out.push(a.score==null ? 'The panel cannot establish a directional grade.' : 'Grade · '+a.grade+'.');
    if(c.held) out.push(bookName(c.src)+'’s own exit rules remain in control'+
      (c.next?.length?' · '+c.next.join(' · '):'')+'. These readings change no order.');
    return out.join(' ');
  }

  function describe(a) {
    const {rows,p,n,coverage,score,contested,pending,essential,grade} = a;
    const anchor=rows[0], flow=rows[2], parts=[];
    const split=rows.filter(r=>r.overlap>=.5).map(r=>r.label);
    // Compare weighted net contributions, never raw percentages or peer counts.
    if (coverage>0) {
      const missing=100-coverage;
      if (score==null) parts.push(`Observed balance ${sig(a.net)} points. The full LIVE score is unavailable.`);
      if (missing>1e-10) parts.push(`${missing<.01?'<0.01':Number(missing.toFixed(2))} points unobserved.`);
      let pro=null, con=null;
      for (const row of rows) {
        if (row.points>(pro?.points??0)) pro=row;
        if (row.points<(con?.points??0)) con=row;
      }
      const driver=(label,r)=>r && Number(r.points.toFixed(2)) ?
        `${label} · ${r.label} ${sig(r.points)} pts.` : '';
      parts.push(driver('Strongest net support',pro),driver('Strongest net objection',con));
    }
    const summary=parts.filter(Boolean).join(' ');
    parts.length=0;
    const unavailable=r=>r.label+' unavailable. '+sentence(r.detail==='Unavailable' ? r.reason : r.detail);
    if (anchor.quality) parts.push(sentence(anchor.detail));
    else parts.push(unavailable(anchor));
    if (anchor.quality && (pending || anchor.breakdown)) parts.push(sentence(anchor.reason || 'The chart confirmation sequence is incomplete.'));
    const overview=parts.join(' ');
    parts.length=0;
    for(const r of rows.slice(1)){
      if(r.quality){
        parts.push(`${r.label} (${sig(r.points)} pts) · ${sentence(r.detail)}`);
        if(r.id==='structure' && r.reason)parts.push(sentence(r.reason));
      }else parts.push(unavailable(r));
    }
    const details=parts.join(' ');
    parts.length=0;
    if (!p && !n) parts.push(coverage ? 'The available readings show no directional push.' : 'No direction is established yet.');
    if(split.length)parts.push('Substantial offsetting evidence within '+split.join(', ')+'.');
    if (contested) parts.push('Both sides carry meaningful evidence. The net score hides some of that disagreement.');
    if (!essential) {
      if (a.holdReason) parts.push(a.holdReason);
      if (a.flowReady===false) parts.push('The selected 10s flow still needs matched quotes and depth.');
      if (!Number.isSafeInteger(a.qty) || a.qty<1) parts.push('The full quantity cannot be verified.');
      else if (!Number.isSafeInteger(a.bidQty) || a.bidQty<1) parts.push('Fresh top-bid size is unavailable.');
      else if (a.bidQty<a.qty) parts.push(`The top bid falls short by ${a.qty-a.bidQty} units.`);
      else if (a.flowReady===false) parts.push('The size check passes, while flow remains unverified.');
      else if(!a.holdReason) parts.push('The selected contract has not passed the combined flow and size check.');
      if(flow.reason && !flow.quality && flow.reason!==flow.detail)parts.push(sentence(flow.reason));
    }
    if(coverage<75) {
      const gaps=rows.map(r=>[r.label,r.budget*(1-r.quality)]).sort((x,y)=>y[1]-x[1]);
      const need=75-coverage;
      const covered=need<.01?'just under 75%':pct(coverage);
      parts.push('Covered '+covered+' of the budget. '+(need<.01?'Less than 0.01':Number(need.toFixed(2)))+
        ' more points are required for 75, even with a full bid. Next coverage checks · '+
        gaps.slice(0,2).map(([k,n])=>k+' ('+Number(n.toFixed(2))+' pts missing)').join(' and ')+'.');
    }
    if(a.counter) parts.push('The selected pair’s sequence points against the combined readings.');
    else if (score != null && grade==='Mixed' && !pending && !contested) parts.push(
      !a.robust?'The stronger side must exceed three times the sum of opposition and missing weight. At 75 covered points even a unanimous vote cannot clear this test.':
      'The uncertainty interval still reaches inside the ±35 point decision boundary.');
    if (grade==='Well supported') parts.push('The evidence still favours this purchase after allowing for missing inputs.');
    if (grade==='Poorly supported') parts.push('Opposition outweighs support even after allowing for missing inputs.');
    return [brief(a),summary,overview,details,parts.filter(Boolean).join(' ')].filter(Boolean).join('\n');
  }

  function read(fn, s, side, aux) {
    try { return fn?.(s,side,aux) || {reason:'Source module or input missing.'}; }
    catch { return {reason:'Input processing failed on this update.'}; }
  }
  function shared(s, side, stockFrame) {
    const l=read(window.ApexLevels,s,side,{sideWatch:window.apexSideWatch});
    return {anchor:l.anchor || {reason:l.reason}, structure:l.structure || {reason:l.reason},
      stocks:read(window.ApexStocks,s,side,stockFrame)};
  }
  const validLag = s=>s.mode!=='live'||(valid(s.health?.lag_s)&&s.health.lag_s>=-1&&s.health.lag_s<=5);
  function validOwner(s,p) {
    const instance=p.src==='apex_edge' && s.conductor?.features?.includes('clock')?'edge_clock':p.src;
    return !['conductor','trial_summit','trial_entry','trial_plan_pressure'].includes(p.src) &&
      (!('source_instance' in p) || p.source_instance===instance) &&
      (s.champion!=='conductor' || typeof p.src==='string' && p.src.length>0 &&
        (p!==s.pos || s.conductor?.src==null || s.conductor.src===p.src));
  }
  function sameRow(a,b) {
    // Legacy observations can omit both IDs. One missing endpoint is ambiguous.
    return a===undefined && b===undefined || Number.isSafeInteger(a) && a>=0 && a===b;
  }
  function evaluate(s, side, strike, base,display,flows) {
    // The presentation total is rounded to rupees. Use the same paise and
    // full lots as config.all_in_lots. Older publishers omit capital_exact.
    const pos=s.pos, lot=s.lot_size, book=s.book;
    const capital=book?.capital_exact===undefined ? book?.capital : book.capital_exact;
    const matches=s.heroes?.filter(r=>r?.rr===side && r.strike===strike);
    const h=matches?.length===1?matches[0]:null;
    const quote=h && (h.key===undefined || h.key===contract(s,side,strike)) &&
      (h.expiry===undefined || h.expiry===s.w0) && (h.id===undefined ||
        Number.isSafeInteger(h.id) && h.id>=0 && !s.heroes.some(r=>r!==h && r?.id===h.id)) ? h : null;
    const ask=quote?.ask, paise=Math.round(ask*100);
    const qty=pos ? pos.qty : valid(capital) && capital>0 && Number.isSafeInteger(lot) && lot>0 && valid(ask) && paise>0
      ? Math.floor(Math.abs(ask*100-paise)>1e-7 ? capital/(lot*ask) : Math.round(capital*100)/(lot*paise))*lot : null;
    const f=read(flows,s,side,{strike, qty});
    const same=!pos || pos.rr===side && ['CE','PE'].includes(side) && !!s.w0 &&
      Number.isSafeInteger(pos.strike) && pos.strike>0 && pos.strike===strike &&
      pos.key===contract(s,side,strike) && (!pos.expiry||pos.expiry===s.w0);
    const unavailable={reason:f.reason || 'The selected contract has no matching current quote.'};
    const offBand=pos && !quote && Math.abs(s.atm-strike)>100;
    const flow=offBand ? {reason:'Held strike outside ATM ±100. A separate depth estimate cannot qualify the live queue.'}
      : same && f.flow?.strike===strike ? f.flow : unavailable;
    const holdReason=!pos ? '' :
      !same || !validOwner(s,pos) || !valid(pos.t_in) || pos.t_in<=0 || pos.t_in>s.published_s ||
      pos.trigger_t!=null && (!valid(pos.trigger_t) || pos.trigger_t<=0 || pos.trigger_t>pos.t_in) ||
      h && (!quote || !sameRow(pos.id,h.id)) ? 'Held identity does not match the current publication.' :
      pos.mark_stale ? 'The held mark is stale. A fresh mark is required for a LIVE score.' : '';
    const essential=!holdReason && !!quote && flow.essential===true && Number.isSafeInteger(qty) && qty>0;
    let anchor;
    try { anchor=base.anchor?.forStrike?.(strike,display) || base.anchor; }
    catch { anchor={reason:'Strike-specific anchor calculation failed.'}; }
    const a=assess({...base, anchor, flow, position:same && f.position || unavailable,
      sellers:same && f.sellers || unavailable}, essential, anchor?.pending!==false || anchor?.value==null);
    // Unselected candidates are frozen numerically. Format their paragraphs
    // only if the corresponding trade actually arrives.
    const result={...a,side,strike,qty,bidQty:flow.bidQty,flowReady:flow.ready===true,
      at:s.published_s,clock:s.now.slice(11),text:null};
    // Only a displayed reading carries the drill-down tables.
    if(!display)for(const r of result.rows)r.facts=undefined;
    else result.context=context(s);
    if(holdReason)result.holdReason=holdReason;
    if(quote)result.quoteId=quote.id;
    if(!holdReason && quote && flow.flowProof)result.flowProof=flow.flowProof;
    if(display) result.text=describe(result);
    return result;
  }

  // Use the last complete published frame at or before the trigger. A newly opened
  // tab, disconnected feed, unmatched contract or long gap can never backfill one.
  const identity = p => JSON.stringify([p.key, p.t_in, p.src, p.trigger_t]);
  const contract = (s, side, k) => `NIFTY|OPT|${s.w0}|${k}|${side}`;
  function matchesFill(s,p) {
    return !p.unresolved && !p.adjustment && ['CE','PE'].includes(p.rr) &&
      Number.isSafeInteger(p.strike) && p.strike>0 && !!s.w0 && (!p.expiry||p.expiry===s.w0) &&
      p.key===contract(s,p.rr,p.strike) && valid(p.t_in) && valid(p.trigger_t) &&
      p.trigger_t>0 && p.trigger_t<=p.t_in && p.t_in<=s.published_s &&
      validOwner(s,p);
  }
  function consistent(row) {
    if(typeof row.essential!=='boolean' || typeof row.pending!=='boolean' ||
        typeof row.counter!=='boolean')return false;
    if(row.essential && (!Number.isSafeInteger(row.qty)||row.qty<1))return false;
    const [p,n,coverage]=row.split.reduce(([p,n,c],[x,y,z])=>[p+x,n+y,c+z],[0,0,0]);
    const result=verdict(p,n,coverage,row.essential,row.split[2][2]>0,row.pending,row.counter);
    return result.grade===row.grade && (row.score===null ? result.score===null :
      valid(row.score)&&valid(result.score)&&Math.abs(row.score-result.score)<1e-8);
  }
  function create() {
    let scope='', frames=[], records=new Map(), active='', last=0, stream='';
    // docs/181 section 8. One write-once reading per stage of a held trade:
    // fill (first reading after the fill), decision (the reading before an
    // exit was decided) and close (the last held reading). The pre-trigger
    // reading stays in `records`. A stage, once written, is never replaced;
    // a different later value from another source is kept beside it.
    let stages=new Map(), held=null;
    function reset() {
      last=0; frames=[];
      for (const source of [window.ApexLevels,window.ApexStocks,window.ApexFlows]) {
        try { source?.reset?.(); } catch { /* advisory only */ }
      }
    }
    function switchSession(s) {
      const next='apex.evidence.v5.'+JSON.stringify([s.mode,s.champion,s.now.slice(0,10),
        s.conductor?.policy??null,[...(s.conductor?.features||[])].sort(),!!s.conductor?.fault]);
      if (scope===next) return;
      reset(); scope=next; active=''; records.clear(); stages.clear(); held=null;
      // Reload within this browser tab only. Never mix simulations with the live journal.
      if (s.mode!=='live') return;
      try {
        const saved=JSON.parse(window.sessionStorage.getItem(scope) || '[]');
        merge(s,{scope,entries:saved},false);
      } catch { records.clear(); }
      try {
        merge(s,{scope,entries:[],stages:JSON.parse(window.sessionStorage.getItem(scope+'#stages') || '[]')},false);
      } catch { stages.clear(); }
    }
    const stageKinds=['fill','decision','close'];
    function shot(r,s) {
      return {at:r.at,clock:r.clock,net:r.net,coverage:r.coverage,score:r.score,grade:r.grade,
        factors:r.rows.map(x=>x.quality?x.points:null),
        why:r.rows.map(x=>x.quality?(x.scope||'').slice(0,48):(x.reason||'').slice(0,48)),
        qty:r.qty??null,bidQty:r.bidQty??null,essential:r.essential===true,
        peers:r.context?.peers??null,mark_stale:!!s.pos?.mark_stale,
        capturedBy:window.evidenceObserver?'observer':'tab'};
    }
    function saveStages(s) {
      if (s.mode!=='live') return;
      try { window.sessionStorage.setItem(scope+'#stages',JSON.stringify([...stages])); } catch { /* memory only */ }
    }
    // Called once per fresh publication. `current` is this publication's
    // reading of the held contract, or null when flat.
    function stage(s,current) {
      const p=s.pos;
      const live=p && !p.adjustment && matchesFill(s,p) && current && current.at===s.published_s &&
        current.side===p.rr && current.strike===p.strike ? identity(p) : null;
      let changed=false;
      if(held && held.id!==live) {
        // The position left (or changed). The last held reading closes it.
        const st=stages.get(held.id);
        if(st && !st.close && held.last) {
          const t=(s.trades||[]).find(x=>x && !x.adjustment && identity(x)===held.id);
          st.close={...held.last,t_out:valid(t?.t_out)?t.t_out:null,reason:typeof t?.reason==='string'?t.reason.slice(0,80):null};
          changed=true;
        }
        held=null;
      }
      if(live) {
        let st=stages.get(live);
        if(!st){ st={}; stages.set(live,st); while(stages.size>32)stages.delete(stages.keys().next().value); }
        const now=shot(current,s);
        if(!st.fill){ st.fill=now; changed=true; }
        if(!st.decision && valid(p.exit_trigger_t) && p.exit_trigger_t>0) {
          // The reading the exit was decided on is the last one at or before it.
          const prior=held?.id===live && held.last && held.last.at<=p.exit_trigger_t ? held.last : null;
          st.decision={...(prior||now),exit_trigger_t:p.exit_trigger_t,exact:!!prior};
          changed=true;
        }
        held={id:live,last:now};
      }
      if(changed) saveStages(s);
    }
    // Resolve pre-trigger observations by event time. A delayed observer
    // cannot displace a fresher tab record. Retain the original if corrected.
    function record(id,row) {
      const prior=records.get(id);
      if(prior && (prior.at>row.at || prior.at===row.at &&
         (prior.capturedBy==='observer'||row.capturedBy!=='observer')))return false;
      if(prior && (prior.at!==row.at || prior.grade!==row.grade || prior.score!==row.score)){
        const {at,clock,grade,score,capturedBy}=prior;
        row={...row,revisedFrom:{at,clock,grade,score,capturedBy}};
      }
      records.set(id,row);
      while(records.size>32) records.delete(records.keys().next().value);
      return true;
    }
    function persist(s) {
      if (s.mode==='live') {
        try { window.sessionStorage.setItem(scope,JSON.stringify([...records])); } catch { /* memory only */ }
      }
    }
    function pin(s,p) {
      const id=identity(p);
      if (id===active) return;
      const t=p.trigger_t;
      if (!matchesFill(s,p)) return;
      const f=frames.findLast(frame=>frame.at<=t && t-frame.at<=1.25 && frame.data.has(p.key));
      const r=f?.data.get(p.key);
      // Compact closed-trade summaries omit row IDs. A current position
      // must also match the observed row in this uninterrupted stream.
      if (!r || r.side!==p.rr || r.strike!==p.strike ||
          (p===s.pos || p.id!==undefined) && !sameRow(p.id,r.quoteId)) return;
      const {at,clock,score,grade,coverage,qty}=r;
      const text=r.text??describe(r);
      const factors=r.rows.map(({points,quality})=>quality?points:null);
      if(record(id,{at,clock,score,grade,text,coverage,qty,factors,split:split(r.rows),lead:t-at,
        essential:r.essential,pending:r.pending,counter:r.counter,
        capturedBy:window.evidenceObserver?'observer':'tab'}))persist(s);
    }
    function next(s,side,selected) {
      switchSession(s);
      const now=s.published_s, pos=s.pos;
      if (!valid(now) || now<=0 || s.blackout?.on || !validLag(s) || s.conductor?.inputs?.paused ||
          pos?.unresolved || pos?.adjustment || pos?.stale || s.phase==='CLOSED' ||
          s.mode==='live' && s.feed!=='LIVE') {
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
        // Keep a display matrix for each ATM side in observer snapshots.
        other=evaluate(s,opp,s.atm,otherBase,!!window.evidenceObserver,flows);
        if(!other.text)other.text=describe(other);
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
      if (fresh) { try { stage(s,pos?current:null); } catch { /* the reading itself is unaffected */ } }
      const reviews=review(s);
      // The journal already evaluated the contracts in this publication.
      // A repeated paint must never borrow a candidate from another instant.
      const newest=frames.at(-1);
      return {current,other,reviews,candidates:!pos && newest?.at===now ? newest.data : null};
    }
    function review(s) {
      switchSession(s);
      return [...(s.pos && !s.pos.adjustment?[s.pos]:[]),...(s.trades||[]).filter(t=>t && !t.adjustment).slice(0,25)]
        .map(trade=>({trade,entry:matchesFill(s,trade)?records.get(identity(trade)):undefined,held:trade===s.pos,
          stages:matchesFill(s,trade)?stages.get(identity(trade)):undefined}));
    }
    function journal(){ return {scope,entries:[...records],stages:[...stages]}; }
    // Another source's stages fill only what this one lacks. A stage that is
    // already written is immutable; a different value is noted beside it once.
    function mergeStages(s,list) {
      let changed=false;
      if(!Array.isArray(list)) return false;
      for(const item of list.slice(-32)) {
        if(!Array.isArray(item) || typeof item[0]!=='string' || !item[1] || typeof item[1]!=='object') continue;
        let id;
        try{id=JSON.parse(item[0]);}catch{continue;}
        if(!Array.isArray(id)||id.length!==4||typeof id[0]!=='string'||!id[0].startsWith('NIFTY|OPT|'+s.w0+'|')||
           !valid(id[1])||id[1]>s.published_s) continue;
        let st=stages.get(item[0]);
        for(const kind of stageKinds) {
          const x=item[1][kind];
          if(!x || !valid(x.at) || x.at>s.published_s || x.at<id[1]-1.25 || !Array.isArray(x.factors) || x.factors.length!==6 ||
             !valid(x.coverage) || x.coverage<0 || x.coverage>100 || !valid(x.net) ||
             !['tab','observer'].includes(x.capturedBy) || typeof x.clock!=='string') continue;
          if(!st){ st={}; stages.set(item[0],st); }
          if(!st[kind]){ st[kind]=x; changed=true; }
          else if(!st[kind].also && (st[kind].at!==x.at || st[kind].net!==x.net) && st[kind].capturedBy!==x.capturedBy) {
            st[kind]={...st[kind],also:{at:x.at,clock:x.clock,net:x.net,coverage:x.coverage,grade:x.grade,capturedBy:x.capturedBy}};
            changed=true;
          }
        }
      }
      while(stages.size>32)stages.delete(stages.keys().next().value);
      return changed;
    }
    function merge(s,saved,save=true){
      switchSession(s);
      if(!saved || saved.scope!==scope || !Array.isArray(saved.entries))return;
      try { if(mergeStages(s,saved.stages) && save) saveStages(s); } catch { /* entries below are independent */ }
      let changed=false;
      for(const item of saved.entries.slice(-32)){
        if(!Array.isArray(item))continue;
        const [key,row]=item;
        if(typeof key!=='string'||!row||typeof row.text!=='string'||!valid(row.at)||row.at>s.published_s ||
           !valid(row.lead)||row.lead<0||row.lead>1.25 || !Array.isArray(row.factors) || row.factors.length!==6 ||
           !Array.isArray(row.split) || row.split.length!==6)continue;
        let id;
        try{id=JSON.parse(key);}catch{continue;}
        if(!Array.isArray(id)||id.length!==4||typeof id[0]!=='string'||!id[0].startsWith('NIFTY|OPT|'+s.w0+'|')||
           !valid(id[1])||!valid(id[3])||id[3]>id[1]||Math.abs(id[3]-row.at-row.lead)>1e-5 ||
           id[1]>s.published_s||!valid(row.coverage)||row.coverage<0||row.coverage>100||
           !['tab','observer'].includes(row.capturedBy)||typeof row.clock!=='string'||
           !['Well supported','Mixed','Poorly supported','Insufficient evidence'].includes(row.grade)||
           (row.score===null)!==(row.grade==='Insufficient evidence'))continue;
        const totals=row.split.every((parts,i)=>Array.isArray(parts)&&parts.length===3&&
          parts.every(v=>valid(v)&&v>=0)&&parts[2]<=owners[i][2]+1e-8&&parts[0]+parts[1]<=parts[2]+1e-8&&
          (parts[2]===0 ? row.factors[i]===null :
            valid(row.factors[i])&&Math.abs(parts[0]-parts[1]-row.factors[i])<1e-8));
        if(!totals||Math.abs(row.split.reduce((n,v)=>n+v[2],0)-row.coverage)>1e-8||
           !consistent(row))continue;
        if(record(key,row))changed=true;
      }
      if(changed && save)persist(s);
    }
    return {next,reset,review,journal,merge};
  }
  // Public DataGuard labels only. Never forward arbitrary exception text.
  function guardCause(why){
    if(typeof why==='string' && why.length<=72 && !/[\r\n]/.test(why)) {
      if(/^(?:starting|feed not live|feed has no futures quote|engine paused \d{1,6} s|feed silent: no quote on any instrument for \d{1,6} s|feed stale: futures quote \d{1,6} s old)$/.test(why))return why;
      if(why==='implausible futures jump'||/^implausible futures jump to \d{1,10}\.\d$/.test(why))return 'implausible futures jump';
    }
    return 'waiting for clean inputs';
  }
  window.ApexEvidence={guardCause,create,assess,validLag,describe,dials,brief,context,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
})();
