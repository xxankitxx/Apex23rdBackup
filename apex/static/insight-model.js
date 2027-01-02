// Dashboard only. Each factor owns one slot. Positions, book agreement and P&L never vote.
(() => {
  'use strict';
  // SWITCHES. All five stand here, one line each: change true to false, or false to true, and reload the page and the
  // observer. Four stand as the page counted before 25 Dec; LEVEL_HISTORY_REPAIR was turned on on 26 Dec (docs/199).
  // The owner decides each (docs/194, docs/214). Each day's saved rows name the ones that differ. The recommended
  // side is written after each.
  const SWITCH=Object.freeze({
    SOLD_BOOKS_COUNT: true,          // recommended false: a comparison book that has sold is not a vote
    CANCELLED_QUEUE_RULE: false,     // recommended true: a queue that shrank by cancelling is not buying or selling
    ANCHOR_BLOCKS_GRADE: true,       // since grade version 2 (docs/201) it holds back the strict grade only; the shown grade ignores it
    LEVEL_HISTORY_REPAIR: true,      // turned on 26 Dec (docs/199); recommended true: an ordinary late print no longer erases the tested levels
    REPEATED_OI_POLL_REPAIR: false,  // recommended true: the same open interest sent again is old news, not a new reading
  });
  window.ApexSwitches=SWITCH;
  const owners = [
    ['anchor','AVWAP',15], ['stocks','Nifty stocks',20], ['flow','Queue change',30],
    ['position','Open interest',12], ['structure','Support & resistance',15], ['sellers','Seller pressure · wing IV proxy',8]
  ];
  const valid = Number.isFinite;
  const portion=x=>[Math.max(x.points,0)+x.overlap,Math.max(-x.points,0)+x.overlap,x.budget*x.quality];
  const split=rows=>rows.map(portion);
  const sideName = side => side === 'CE' ? 'call' : 'put';
  // Number(x.toFixed(d)) without printing and parsing the number again. The scaled value
  // must be clearly nearer one integer; a near tie, a huge or a non-finite number takes the old way.
  const P10=[1,10,100,1000,10000];
  const near=(x,d)=>{
    const m=P10[d], r=x*m, n=Math.round(r);
    return Math.abs(r-n)<.4999 && Math.abs(n)<1e11 ? (x===0 ? 0 : n/m) : Number(x.toFixed(d));
  };
  const sig = n => {
    if(!valid(n)) return '—';
    const x=near(n,2);
    return (x > 0 ? '+' : '') + x;
  };
  const pct = n => near(n,2) + '%';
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
    const row={id,label,budget,value,quality,points,overlap,breakdown:r?.breakdown,
      levels:id==='position'?r?.levels:undefined,
      reactions:id==='structure'?r?.reactions:undefined,
      observer:id==='stocks'?r?.observer:undefined,
      // Structured drill-down for the page and the journal. Never read by the score.
      facts:r?.facts && typeof r.facts==='object' ? r.facts : undefined,
      detail:r?.detail || r?.reason || 'No verified reading.', scope:r?.scope || '', face:r?.face || '', matrix:r?.matrix,
      reason:r?.reason || '', items:Array.isArray(r?.items) ? r.items.slice(0,60) : []};
    if(id==='anchor'){
      if(r?.confirmation===1 || r?.confirmation===-1)row.confirmation=r.confirmation;
      if(r?.setup?.v===1)row.setup=r.setup;
    }
    if(id==='structure'){
      const u=r?.remainingFor,d=r?.remainingAgainst;
      // Only verified allocations narrow the interval. An invalid or legacy row
      // retains the full uncertainty on each side.
      if(valid(u)&&valid(d)&&u>=0&&d>=0&&u<=7.5&&d<=7.5&&
        Math.abs(u+d-15*(1-quality))<1e-8 &&
        Math.max(points,0)+overlap+u<=7.5+1e-8 && Math.max(-points,0)+overlap+d<=7.5+1e-8){
        row.remainingFor=u;row.remainingAgainst=d;
      }
    }
    return row;
  };

  // Strict confirmation keeps the thresholds of design 157. Bound the unknown remainder and require robustness
  // to the worst possible counter-vote. Do not round before comparing thresholds.
  // `kept` holds this publication's rows: the readings the strikes of one side share are
  // weighted once. `slim` leaves out the drill-down facts of a reading nobody displays.
  function scoredRow(r,i,kept,slim) {
    if(!kept || !r)return weight(r,i);
    // A missing anchor can be the same object on all strikes of a side.
    // Distinct anchors remain distinct by reference. Queue readings are
    // always specific to a contract, so skip their map entries entirely.
    const shared=slim && i!==2 && (i!==0 || r.value==null);
    if(shared){
      const prior=kept.get(r);
      if(prior && prior.id===owners[i][0])return prior;
    }
    const row=weight(r,i);
    if(slim)row.facts=undefined;
    if(shared)kept.set(r,row);
    return row;
  }
  function assess(raw, essential, pending, kept, slim) {
    return assessRows(raw,essential,pending,kept,slim,false);
  }
  function assessRows(raw, essential, pending, kept, slim, reading) {
    const rows=[scoredRow(raw.anchor,0,kept,slim),scoredRow(raw.stocks,1,kept,slim),
      scoredRow(raw.flow,2,kept,slim),scoredRow(raw.position,3,kept,slim),
      scoredRow(raw.structure,4,kept,slim),scoredRow(raw.sellers,5,kept,slim)];
    let p = 0, n = 0, coverage = 0;
    for (const r of rows) {
      p += Math.max(0,r.points)+r.overlap; n += Math.max(0,-r.points)+r.overlap;
      coverage += r.quality*r.budget;
    }
    const counter=rows[0].quality>0 && raw.anchor?.confirmation*(p-n)<0;
    return verdict(p,n,coverage,essential,rows[2].quality>0,pending,counter,rows,reading?raw:null);
  }

  // Evidence grade v2. Six signed net votes, each counted once. No future prices,
  // P&L, probabilities, peer books or candle states enter this calculation.
  // Use identical arithmetic on archived and current rows. Within-factor offsets
  // are already netted. The original split still drives the strict benchmark.
  const sources=['charts','stocks','queue','positioning'];
  function gradeSupport(a,b,c,d,e,f,coveredSR,covered,qualified){
    const net=a+b+c+d+e+f, side=net<0?-1:1, magnitude=Math.abs(net);
    const mass=Math.abs(a)+Math.abs(b)+Math.abs(c)+Math.abs(d)+Math.abs(e)+Math.abs(f);
    const votesFor=(mass+magnitude)/2,votesAgainst=(mass-magnitude)/2;
    // Charts share prices. OI and seller pressure can share positioning inputs.
    // Remove a whole family, including its opposing votes, in one stress test.
    const charts=side*(a+e),stocks=side*b,queue=side*c,positioning=side*(d+f);
    const top=Math.max(charts,stocks,queue,positioning);
    const driver=top<=0?null:sources[top===charts?0:top===stocks?1:top===queue?2:3];
    const gap=Math.max(0,15-coveredSR);
    // Each S/R half can spend at most 7.5. Use the largest physically
    // possible adverse remainder even when a finer live split is known.
    // Malformed older factors must never imply a narrower gap.
    const room=Math.abs(e)<=7.5+1e-9 ? Math.min(gap,Math.max(0,7.5+Math.min(0,side*e))) : gap;
    const missing=Math.max(0,100-covered-gap)+room;
    // The denominator cannot shrink below the largest single family's
    // 30-point budget. Several near-zero votes cannot earn a strong grade.
    const without=100*(magnitude-top)/Math.max(30,mass);
    const adverse=100*(magnitude-missing)/Math.max(30,mass+missing);
    const clear= votesFor-3*votesAgainst>1e-9;
    const grade=!qualified?'Insufficient evidence':
      !clear||without<35||adverse<35?'Mixed':net>0?'Well supported':'Poorly supported';
    return {grade,driver,without,adverse,clear,missing};
  }
  function supportText(x){
    if(!x||x.gradeVersion!==2||x.score==null||!x.support)return '';
    const v=x.support;
    const why=[];
    if(!v.clear)why.push('opposing factor votes are too large for a clear 3 to 1 majority');
    if(v.without<35)why.push(v.driver?'too dependent on '+v.driver:'no dominant side');
    if(v.adverse<35)why.push('too little margin for missing evidence');
    const pct=x=>x<35 && x>34.95?'just under 35%':near(x,1)+'%';
    return (why.length?'Mixed because '+why.join(' and ')+'. ':'Evidence survives both checks. ')+
      'Margin without '+(v.driver||'the leading source')+' '+pct(v.without)+
      ', with missing evidence against it '+pct(v.adverse)+'. Each needs 35%.';
  }
  // Resolve a restored entry by the same unrounded arithmetic as the live display.
  const exitVerdicts=['top','sweep','short','unknown'];
  function verdict(p,n,coverage,essential,queue,pending,counter,rows,reading) {
    coverage=Math.min(100,coverage);
    if (Math.abs(coverage-75)<1e-12) coverage=75;
    const gross=p+n, net=p-n, missing=100-coverage, lo=net-missing, hi=net+missing;
    const conflict=gross ? 2*Math.min(p,n)/gross : null, contested=gross>=30 && conflict>=.5;
    const robust=Math.min(p,n)+missing < Math.max(p,n)/3;
    const available=coverage>=75 && essential === true && queue;
    const strictGrade=!available ? 'Insufficient evidence' : pending && SWITCH.ANCHOR_BLOCKS_GRADE || contested || counter || !robust ? 'Mixed' :
      lo>=35 ? 'Well supported' : hi<=-35 ? 'Poorly supported' : 'Mixed';
    const score=available ? net : null;
    // Restored entries check their saved factor vector separately in consistent().
    if(!rows)return {grade:strictGrade,score,coverage};
    const support=gradeSupport(rows[0].points,rows[1].points,rows[2].points,rows[3].points,
      rows[4].points,rows[5].points,15*rows[4].quality,coverage,score!==null);
    // Direction is a separate statement about current evidence. Never feed it back
    // as an extra vote or use the sequence or exit depth as directional evidence.
    const r=rows[4], gap=r.budget*(1-r.quality);
    const other=Math.max(0,100-coverage-gap);
    const directionLo=net-(other+(r.remainingAgainst??gap)), directionHi=net+(other+(r.remainingFor??gap));
    // Standalone scores and paused publications have no quote fields.
    const direction=classify(coverage,directionLo,directionHi);
    if(!reading)return {p, n, net,coverage, lo, hi, conflict, contested, pending, essential,counter,robust,
      score,grade:support.grade,strictGrade,gradeVersion:2,support,directionLo,directionHi,direction,rows};
    // Allocate the candidate's fixed fields together. Flat publications
    // keep up to 16 of these per frame for a possible later purchase.
    const {side,strike,qty,flow}=reading;
    return {p, n, net,coverage, lo, hi, conflict, contested, pending, essential,counter,robust,
      score,grade:support.grade,strictGrade,gradeVersion:2,support,directionLo,directionHi,direction,rows,
      side,strike,qty,bidQty:flow.bidQty,
      // A valid top alone does not guarantee a full sale.
      exitVerdict:exitVerdicts.includes(flow.exitVerdict)?flow.exitVerdict:null,
      sweepAvg:valid(flow.sweepAvg)&&flow.sweepAvg>0?flow.sweepAvg:null,
      flowReady:flow.ready===true,
      // docs/187 item 8: the size test grading this reading ('top' before SWEEP_FROM).
      sizeBasis:flow.sizeBasis==='sweep'?'sweep':'top',
      depthShort:flow.depthShort===true,depthUnknown:flow.depthUnknown===true,
      at:reading.s.published_s,clock:reading.base.clock,text:null};
  }

  // ---- Idea 7 (docs/181 section 7): one reading, three adjacent explanations ----
  // Roster names as the owner knows them (docs/181 section 8). Display only.
  const BOOKS={ts_c20_9y:'Leader',spot_orb45:'Opening range',apex_edge:'Pullback',noise_brk:'Breakout',spot_pb45:'Filler'};
  const bookName=k=>typeof k==='string' && Object.hasOwn(BOOKS,k) ? BOOKS[k] : (typeof k==='string' && k ? k : 'The source book');
  // The isolated worker formats integer quantities and rounded rupees.
  // Group the last three digits, then pairs, without initializing ICU on
  // startup or moving that first-use expense to the first held quote.
  // The page keeps its locale formatter. No price or score is rounded here.
  let grouped;
  function whole(n){
    if(!Number.isSafeInteger(n))return '—';
    if(!window.evidenceObserver)return (grouped??=new Intl.NumberFormat('en-IN')).format(n);
    const digits=String(Math.abs(n)),sign=n<0||Object.is(n,-0)?'-':'';
    let end=digits.length-3;
    if(end<=0)return sign+digits;
    let tail=digits.slice(end);
    for(;end>2;end-=2)tail=digits.slice(end-2,end)+','+tail;
    return sign+digits.slice(0,end)+','+tail;
  }
  const two=n=>valid(n) ? near(n,2) : '—';
  // Below this covered weight a balance is described, never presented as a lean.
  const THIN=25;
  const classify=(coverage,lo,hi)=>coverage<THIN?'thin':lo>1e-9?'for':hi< -1e-9?'against':'open';

  // Facts of THIS publication only: who holds, what the other books hold now,
  // and what the holder's own rules will do next. Never a remembered state.
  // docs/183 H-02. The comparison of the account's trade with the other
  // source books. Both the strip and paragraph use this check for roster, alias, source, direction, duplicates and
  // missing members. One row per EXPECTED book, so an absent or unverifiable
  // book is named as unknown instead of silently reading as "none against".
  // A row says what a book holds now. It is never a fresh signal or a veto.
  // Parenthesized function expressions let V8 prepare first-fill code
  // at setup. No function is called and no market state is created here.
  const peerView=(function peerView(s) {
    const p=s?.pos, c=s?.conductor, a=c?.alignment;
    if(!p || s.champion!=='conductor' || p.unresolved || p.adjustment || p.stale ||
       s.blackout?.on || c?.inputs?.paused || s.phase==='CLOSED' ||
       s.mode==='live' && (s.feed!=='LIVE' || !valid(s.health?.lag_s) ||
         s.health.lag_s< -5 || s.health.lag_s>5)) return {state:'inactive'};
    const known=b=>typeof b==='string' && Object.hasOwn(BOOKS,b);
    const resolve=b=>b==='apex_edge' && Array.isArray(c?.features) && c.features.includes('clock')?'edge_clock':b;
    const parts=typeof p.key==='string'?p.key.split('|'):[];
    // docs/194 row 62: the reason goes with it, for the strip (app.js). Not enumerable, so saved records and their comparisons are unchanged.
    const none=why=>Object.defineProperty({state:'unavailable'},'why',{value:why});
    if(!a || !['CE','PE'].includes(p.rr) || !known(p.src) ||
       parts.length!==5 || parts[0]!=='NIFTY' || parts[1]!=='OPT' || !parts[2] || parts[4]!==p.rr ||
       !Number.isSafeInteger(p.strike) || p.strike<=0 || parts[3]!==String(p.strike) ||
       (s.w0 && s.w0!==parts[2]) || (p.expiry && parts[2]!==p.expiry) || !valid(p.t_in) || p.t_in<=0 || p.t_in>s.published_s ||
       a.rr!==p.rr || a.src!==p.src || a.key!==p.key || a.t_in!==p.t_in || a.source_instance!==resolve(p.src) ||
       a.stale || a.trigger_t!==undefined && a.trigger_t!==p.trigger_t ||
       p.trigger_t!=null && (!valid(p.trigger_t) || p.trigger_t<=0 || p.trigger_t>p.t_in) ||
       (c.src!=null && c.src!==p.src) || (p.source_instance!=null && a.source_instance!==p.source_instance) ||
       !Array.isArray(a.rows) || !valid(s.published_s)) return none(!a?'no list of books sent':a.stale?'the list of books is old':
         a.key!==p.key||a.t_in!==p.t_in||a.rr!==p.rr||a.src!==p.src?'the list is for another trade':'this trade cannot be checked');
    let members=null;
    const size=c.policy==='summit'?Object.keys(BOOKS).length:c.policy==='pair'?2:0;
    if(size && Array.isArray(c.members)) {
      const names=c.members.map(m=>m?.book);
      if(names.length===size && new Set(names).size===size && names.every(known) && names.includes(p.src)) members=names;
    }
    const declared=Array.isArray(a.expected);
    // The account's own member list decides. A declared list that disagrees with it is never shown.
    if((size && c.members!=null && !members) || (!declared && !members)) return none('the book list does not match');
    const names=members?members.filter(b=>b!==p.src):a.expected;
    const expected=new Set(names);
    if(!expected.size || expected.size!==names.length || expected.has(p.src) || names.some(b=>!known(b))) return none('the book list does not match');
    const allowed=declared?new Set(a.expected):expected;
    if(declared && (allowed.size!==a.expected.length || a.expected.some(b=>!expected.has(b)))) return none('the book list does not match');
    const used=new Set([p.src,a.source_instance]), seen=new Map(), rows=[];
    for(const r of a.rows) {
      if(!r?.book || !expected.has(r.book) || !allowed.has(r.book)) continue;
      seen.set(r.book,seen.has(r.book)?null:r);
    }
    for(const b of expected) {
      const r=seen.get(b), alias=r?.instance;
      let state='unavailable';
      if(alias===resolve(b) && !used.has(alias) && !used.has(b)) {
        used.add(alias); used.add(b);
        const direction=['CE','PE'].includes(r.rr) ? (r.rr===p.rr?'for':'against') :
          r.rr===null && r.strike===null?'neutral':'unavailable';
        if(r.state===direction && !r.unresolved && !r.stale &&
           (direction==='neutral' || !r.pending && Number.isSafeInteger(r.strike) && r.strike>0)) state=direction;
      }
      const live=state==='for'||state==='against';
      const row={book:b,state,strike:live?r.strike:null,rr:live?r.rr:null,pending:state==='neutral'&&!!r.pending};
      // docs/186 C8: the instance actually reported, for the strip's tooltip. Not
      // enumerable, so saved stage records and their comparisons are unchanged.
      if(typeof alias==='string' && alias.length<=40) Object.defineProperty(row,'instance',{value:alias});
      rows.push(row);
    }
    const unknown=rows.filter(r=>r.state==='unavailable').length;
    return {state:unknown?'partial':'complete',src:p.src,declared,rows,known:rows.length-unknown,expected:rows.length};
  });
  const peers=s=>{ try { return peerView(s); } catch { return {state:'unavailable'}; } };
  // HH:MM:SS of an engine time, from this publication's own clock.
  function stamp(s,t) {
    const m=/^(\d\d):(\d\d):(\d\d)$/.exec(typeof s.now==='string'?s.now.slice(11):'');
    if(!m || !valid(t) || !valid(s.published_s)) return null;
    const x=m[1]*3600+m[2]*60+ +m[3]-Math.floor(s.published_s)+Math.floor(t);
    if(!(x>=0 && x<86400)) return null;
    const z=n=>String(n).padStart(2,'0');
    return z(Math.floor(x/3600))+':'+z(Math.floor(x/60)%60)+':'+z(x%60);
  }
  // docs/183 H-01. Position state, order state and the exit controller are
  // separate facts, all read from this publication. What is not published
  // stays unknown. The wording follows the engine's own
  // decision_commentary.summit_commentary, which names the same three plans.
  function context(s) {
    const p=s.pos, out={clock:typeof s.now==='string' ? s.now.slice(11) : null, held:!!p};
    if(!p) {
      const pe=s.pos_pending;
      if(pe && typeof pe==='object' && typeof pe.key==='string') {
        const k=pe.key.split('|');
        out.order={leg:k.length===5 ? k[3]+' '+sideName(k[4]) : null,book:typeof pe.book==='string'?pe.book:null,
          time:typeof pe.time==='string'?pe.time.slice(0,8):null};
      }
      return out;
    }
    out.src=p.src ?? null; out.exitPlan=p.exit_plan ?? null;
    out.controller=p.exit_plan==='premium' ? {plan:'premium',text:'the premium exit plan ('+BOOKS.apex_edge+'’s rules)'} :
      p.exit_plan==='structure' ? {plan:'structure',text:'the expiry structure exit plan ('+BOOKS.spot_pb45+'’s rules)'} :
      p.exit_plan==='source' ? {plan:'source',text:bookName(p.src)+'’s own exit rules'} : null;
    const pend=p.pending;
    if(pend && typeof pend==='object' && valid(pend.since) && pend.since>0 && pend.since<=s.published_s)
      out.exitPending={since:pend.since,clock:stamp(s,pend.since),reason:typeof pend.reason==='string'?pend.reason.slice(0,60):null};
    // docs/186 C4: a pending exit with an unusable time is still said, without a clock.
    else if(pend && typeof pend==='object') out.exitPending={since:null,clock:null,reason:typeof pend.reason==='string'?pend.reason.slice(0,60):null,unverified:true};
    if(valid(p.pressure_at) && p.pressure_at>0 && p.pressure_at<=s.published_s) out.pressure={at:p.pressure_at,clock:stamp(s,p.pressure_at)};
    out.basis=p.true_fill===true && valid(p.fill_entry) && p.fill_entry>0 ? {kind:'account',paid:p.fill_entry,rule:valid(p.entry)?p.entry:null} :
      {kind:'source',paid:null,rule:valid(p.entry)?p.entry:null};
    out.markStale=!!p.mark_stale;
    out.peers=peers(s);
    const next=[];
    const rule=p.exit_plan==='source' && p.rules?.book==='council' ? p.rules : null;
    if(rule){
      if(valid(rule.sl_px) && rule.sl_px>0)next.push('stop ₹'+two(rule.sl_px));
      if(valid(rule.floor_px) && rule.floor_px>0)next.push('bid floor ₹'+two(rule.floor_px));
      if(rule.pt_armed===true && valid(rule.pt_trail_px) && rule.pt_trail_px>0)
        next.push('premium trail ₹'+two(rule.pt_trail_px));
      else if(valid(rule.trail_px) && rule.trail_px>0)next.push('forward trail '+two(rule.trail_px));
      if(valid(rule.hold_s) && rule.hold_s>0){
        const left=rule.clock_left_s;
        next.push(two(rule.hold_s)+' s holding limit'+(!valid(left)||left>rule.hold_s?'':left<=0?
          ' reached':', '+two(left)+' s left'));
      }
    }else if(valid(p.stop_pts)){
      const label=p.on_spot===true?'spot stop':p.on_spot===false?'futures stop':'stop';
      next.push(p.stop_pts<0?two(-p.stop_pts)+' pts beyond the '+label:label+' '+two(p.stop_pts)+' pts away');
    }
    if(!rule && p.lock_armed && valid(p.lock_floor) && p.lock_floor>0)next.push('lock floor ₹'+two(p.lock_floor));
    if(valid(p.premium_stop_pct)) next.push('premium stop −'+two(Math.abs(p.premium_stop_pct))+'%');
    if(valid(p.premium_target_pct)) next.push('premium target +'+two(p.premium_target_pct)+'%');
    // docs/186 C1: a lock of 0 is off in the engine, so it is not listed.
    if(valid(p.lock_pct) && p.lock_pct>0) next.push('profit lock from +'+two(p.lock_pct)+'%');
    // docs/186 C2: the plan's own holding limit, when the publisher sends it.
    if(!rule && valid(p.max_hold_s) && p.max_hold_s>0) next.push(two(p.max_hold_s/60)+' min holding limit');
    // The published time is the flatten-by clock, not a limit on how long a trade may run.
    if(typeof p.time_exit==='string' && /^\d\d:\d\d$/.test(p.time_exit)) next.push('flatten by '+p.time_exit);
    out.next=next;
    return out;
  }

  function directionWord(a){
    if(!a || a.direction==='thin' || !(a.coverage>=THIN))return 'Too little evidence';
    if(a.direction==='for')return 'Favours this option';
    if(a.direction==='against')return 'Opposes this option';
    return Math.abs(a.net)<1?'Balanced':a.net>0?'Leans for · uncertain':'Leans against · uncertain';
  }
  function setupWord(a){
    const r=a?.rows?.[0],rec=r?.facts?.record;
    const s=r?.setup;
    if(s){
      const word={
        missing_price:'Pair price unavailable',missing_anchor:'Prior AVWAP missing',
        missing_history:'Waiting for closed bars',history_gap:'Candle history interrupted',
        quiet_15:'No opposing volume',unverified_15:'15m candle unverified',missing_5:'5m history missing',
        both_below:'Both premiums below',need_15:'Need full 15m below',
        forming_15:'15m candle pending',need_5:'15m passed · need 5m bounce',
        forming_1:'Bounce seen · waiting for 1m',missing_1:'1m result missing',failed_1:'1m failed · need new bounce',
        lost_5:'Bounce lost its line',price_left:'Price left the setup',
        opposite:'Opposite setup confirmed',confirmed:'Setup confirmed',
        missing_futures:'Futures unavailable',futures_disagree:'Futures not aligned',
        basket_disagree:'Options not aligned'
      }[s.state];
      if(word)return word;
    }
    if(!r?.quality)return 'AVWAP unavailable';
    if(a.counter)return 'Chart opposes the balance';
    if(!a.pending)return rec?.sel_seq===-1 || r.confirmation===-1?'Opposite setup confirmed':'Setup confirmed';
    if(rec?.sel_seq===-1)return 'Opposite setup · alignment pending';
    if(rec?.sel_seq===1)return 'Setup formed · alignment pending';
    if(rec?.sel_state==='early')return 'Rolling only · chart pending';
    if(rec?.sel_state==='invalid')return 'Setup invalidated';
    if(rec?.sel_state==='tilt')return 'Both premiums weak';
    return rec?.sel_wait?'Waiting for '+rec.sel_wait.replace(/^a /,''):'Setup pending';
  }
  function setupNote(a){
    const s=a?.rows?.[0]?.setup;
    if(!s)return a.pending?'Exact pair unconfirmed':a.counter?'Opposes the evidence':'Pair and basket aligned';
    const pair=s.ce+' CE / '+s.pe+' PE';
    if(s.state==='confirmed')return pair+(a.counter?' · evidence conflicts':' · aligned');
    if(s.state==='opposite')return pair+' · against this option';
    if(s.seq===1||s.seq===-1)return pair+(s.seq===1?' · chart passed':' · opposite chart passed');
    if(s.state==='need_5'&&s.miss5){
      const [t,p,d]=s.miss5;
      return pair+' · '+t+' · '+(p===d?'both lines · '+p:'prior '+p+' · today '+d);
    }
    if(s.state==='failed_1'&&s.miss1)return pair+' · '+s.miss1;
    if(s.early)return pair+' · rolling indication only';
    if(s.state==='forming_15'&&s.wait)return pair+' · '+s.wait;
    if(s.state==='need_5')return pair+' · 15m to '+s.closed15+(s.next5?' · next 5m '+s.next5:'');
    if(s.state==='forming_1'&&s.wait)return pair+' · '+s.wait;
    return pair+' · unconfirmed';
  }
  // Rebuild a journaled interval from the original signed allocations alone.
  // Legacy rows without the side split retain their original description.
  function recordedDirection(r){
    if(!Array.isArray(r?.levelRoom)||r.levelRoom.length!==2||!Array.isArray(r.split)||
       r.split.length!==6||!valid(r.coverage))return null;
    const [up,down]=r.levelRoom, level=r.split[4];
    if(!valid(up)||!valid(down)||up<0||down<0||!Array.isArray(level)||
       level[0]+up>7.5+1e-8||level[1]+down>7.5+1e-8||
       Math.abs(up+down+level[2]-15)>1e-8)return null;
    const net=r.split.reduce((n,x)=>n+x[0]-x[1],0), missing=Math.max(0,100-r.coverage-up-down);
    const directionLo=net-missing-down,directionHi=net+missing+up;
    return {coverage:r.coverage,net,directionLo,directionHi,
      direction:classify(r.coverage,directionLo,directionHi)};
  }
  function gradeChecks(a){
    let bits=0;
    if(a.coverage<75)bits|=1;
    if(!a.essential)bits|=2;
    if(!a.rows[2].quality)bits|=4;
    if(a.pending&&SWITCH.ANCHOR_BLOCKS_GRADE)bits|=8;
    if(a.counter)bits|=16;
    if(a.contested)bits|=32;
    if(!a.robust)bits|=64;
    if(a.lo<35&&a.hi> -35)bits|=128;
    return bits;
  }
  // Direction, completeness and full-quantity exit, each said separately.
  // A thin covered budget is never given a direction tone.
  function dials(a) {
    const cov=valid(a.coverage) ? a.coverage : 0, net=valid(a.net) ? a.net : 0;
    let direction;
    if(!(cov>0)) direction={tone:'quiet',text:'No direction yet'};
    else if(a.direction && (a.grade==='Mixed'||(a.score==null&&cov>=75))) direction={
      tone:a.direction==='for'?'plus':a.direction==='against'?'minus':'quiet',
      text:directionWord(a)+' · '+sig(net)+(a.score==null?' · ungraded':'')};
    else if(a.score!=null) direction={tone:a.grade==='Well supported'?'plus':a.grade==='Poorly supported'?'minus':'quiet',
      text:gradeWord(a.grade)+' · '+sig(a.score)};
    else if(cov<THIN) direction={tone:'quiet',text:'Too little to lean · '+sig(net)+' on '+two(cov)+' covered'};
    else direction={tone:'quiet',text:(Math.abs(net)<1?'Balanced':net>0?'Leaning for':'Leaning against')+
      ' · '+sig(net)+' on '+two(cov)+' covered · ungraded'};
    const gaps=(a.rows||[]).map(r=>[r.label,r.budget*(1-r.quality)]).filter(x=>x[1]>.5).sort((x,y)=>y[1]-x[1]);
    const short=l=>String(l).split(' · ')[0];
    const completeness={tone:cov>=75?'plus':'need',text:two(cov)+' of 100 covered'+
      (gaps.length?' · missing '+gaps.slice(0,2).map(x=>short(x[0])+' '+two(x[1])).join(', '):'')};
    return [{k:'Direction',...direction},{k:'Evidence',...completeness},{k:'Exit',...exitDial(a)},{k:'AVWAP',tone:a.pending?'need':'quiet',text:setupWord(a)}];
  }
  // The holding paragraph needs only the exit sentence. Avoid sorting gaps and
  // formatting the other three dials every time a paragraph is written.
  function exitDial(a) {
    const q=a.qty, b=a.bidQty;
    return !Number.isSafeInteger(q)||q<1 ? {tone:'need',text:'Exit · full quantity unknown'} :
      !Number.isSafeInteger(b)||b<1 ? {tone:'need',text:'Exit · top-bid size unavailable for '+whole(q)+' units'} :
      b>=q ? {tone:'plus',text:'Exit · top bid shows '+whole(b)+' for '+whole(q)+' units'} :
      a.sizeBasis==='sweep' && a.exitVerdict==='sweep' && a.sweepAvg ? {tone:'plus',text:'Exit · visible bids take all '+whole(q)+' near ₹'+two(a.sweepAvg)+' · top bid '+whole(b)} :
      a.sizeBasis==='sweep' && a.exitVerdict!=='short' ? {tone:'need',text:'Exit · lower bids not read · top bid covers '+whole(b)+' of '+whole(q)+' units'} :
      a.sizeBasis==='sweep' ? {tone:'need',text:'Exit · depth short · top bid covers '+whole(b)+' of '+whole(q)+' units'} :
      a.exitVerdict==='sweep' && a.sweepAvg ? {tone:'need',text:'Exit · top bid '+whole(b)+' of '+whole(q)+' · visible bids take all near ₹'+two(a.sweepAvg)} :
      {tone:'minus',text:'Exit · top bid covers '+whole(b)+' of '+whole(q)+' units'+(a.exitVerdict==='short'?' · visible bids fall short':'')};
  }

  // One factual paragraph from this observation alone: who entered, who
  // disagrees now, what supports and threatens it, how complete the evidence
  // is, how much can be sold, and what the holder's rules do next.
  function brief(a) {
    const c=a.context;
    if(!c || !Array.isArray(a.rows)) return '';
    const leg=(a.strike??'—')+' '+sideName(a.side), out=[];
    out.push(c.held ? bookName(c.src)+' holds '+whole(a.qty)+' of the '+leg+
        (c.basis?.kind==='account' ? ' · paid ₹'+two(c.basis.paid)+' (account fill'+(c.basis.rule!=null?' · signal price ₹'+two(c.basis.rule):'')+')' :
          c.basis?.rule!=null ? ' · signal price ₹'+two(c.basis.rule)+' (account fill not published)' : '')+
        (c.markStale?' · the held mark is stale':'')+'.' :
      (c.order ? 'No position. An order is waiting for a fill'+(c.order.leg?' · '+c.order.leg:'')+
        (c.order.book?' from '+bookName(c.order.book):'')+(c.order.time?' since '+c.order.time:'')+'. ' : 'Flat. ')+
      'Reading the '+leg+(Number.isSafeInteger(a.qty)&&a.qty>0?' at an all-in '+whole(a.qty)+' units.':'.'));
    if(c.held) {
      const v=c.peers, at=c.clock||'this publication';
      if(v && (v.state==='complete' || v.state==='partial')) {
        const of=k=>v.rows.filter(r=>r.state===k);
        const say=(list,held)=>list.map(r=>bookName(r.book)+(held&&r.strike&&r.rr?' ('+r.strike+' '+r.rr+')':r.pending?' (order pending)':'')).join(', ');
        out.push('Other books’ positions at '+at+' · against '+(say(of('against'),true)||'none')+
          ' · with it '+(say(of('for'),true)||'none')+' · flat '+(say(of('neutral'),false)||'none')+
          (of('unavailable').length?' · unknown '+say(of('unavailable'),false):'')+
          ' · '+v.known+' of '+v.expected+' verified. A position held now is not a new signal.');
      } else out.push('The other books’ current positions are unavailable for this publication.');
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
    const oi=a.rows[3]?.facts?.record, stress=a.rows[5]?.facts?.record;
    if(oi?.oi_changed>0 && oi.oi_confirmed===0)
      out.push('No OI change has both premium and IV confirmation. '+oi.oi_half+' counted at half weight, '+oi.oi_set_aside+' set aside.');
    if(stress?.sell_stressed_legs>0 && stress.sell_oi_timing==='ambiguous' &&
       valid(stress.sell_oi_from) && valid(stress.sell_oi_to) && stress.sell_oi_to-stress.sell_oi_from>stress.sell_span_s)
      out.push('The OI polls span more than the stress window. They cannot establish that writers covered after the move.');
    if(a.direction && cov>=THIN && a.rows[4]?.remainingFor!=null)
      out.push(directionWord(a)+'. Allowing for the two sides of each level, the range is '+sig(a.directionLo)+' to '+sig(a.directionHi)+'. '+sentence(setupWord(a)));
    const exit=exitDial(a);
    out.push(exit.text.replace(/^Exit · /,'').replace(/^./,x=>x.toUpperCase())+' at this instant.');
    out.push(a.score==null ? 'The panel cannot establish a directional grade.' :
      a.gradeVersion===2?'Evidence grade · '+a.grade+'. '+supportText(a):'Strict grade · '+a.grade+'.');
    if(c.held) out.push((c.controller ? 'The exit is managed under '+c.controller.text :
        'The exit controller is not published for this trade')+
      (c.exitPending ? ' · an exit is pending'+(c.exitPending.unverified?' (time not verified)':'')+(c.exitPending.clock?' since '+c.exitPending.clock:'')+
          (c.exitPending.reason?' ('+c.exitPending.reason+')':'')+', closing price unknown' :
        c.pressure ? ' · a Pressure exit is armed'+(c.pressure.clock?' at '+c.pressure.clock:'')+
          ' and needs a full-size bid one to five seconds after its signal' : '')+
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
      else if (a.bidQty<a.qty && a.sizeBasis!=='sweep') parts.push(`The top bid falls short by ${a.qty-a.bidQty} units.`);
      else if (a.sizeBasis==='sweep' && !['top','sweep'].includes(a.exitVerdict)) parts.push(a.exitVerdict==='short'?'Visible bids fall short of the full quantity.':'Full exit depth is unknown.');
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
    else if (a.gradeVersion!==2 && score != null && grade==='Mixed' && !pending && !contested) parts.push(
      !a.robust?'The stronger side must exceed three times the sum of opposition and missing weight. At 75 covered points even a unanimous vote cannot clear this test.':
      'The uncertainty interval still reaches inside the ±35 point decision boundary.');
    if (grade==='Well supported') parts.push('The six factors favour this option. This does not confirm entry timing.');
    if (grade==='Poorly supported') parts.push('The six factors oppose this option. This is not an exit instruction.');
    // docs/183 H-03: a compact observer reading says what it lacks.
    const lead=a.detailMissing ? 'Session observer reading of this strike. Its six points and grade come from the observer’s own history. '+
      'The detail tables and the holding paragraph are not carried for a strike the observer was not following.' : brief(a);
    return [lead,summary,overview,details,parts.filter(Boolean).join(' ')].filter(Boolean).join('\n');
  }


  // ---- One total and one call (docs/187 item 6) -----------------------------
  // DISPLAY ONLY. Nothing in the engine reads this and it changes no order.
  // Every reading the page already has for the contract is mapped to -1 (fully
  // against) … +1 (fully for), averaged by the weights below and shown as one
  // total from -100 to +100 with one call. A missing reading stays null and
  // contributes no points. Its budget never transfers to the remaining answers.
  // CHANGE THE NUMBERS HERE, nowhere else.
  const CALL=Object.freeze({
    // Goes up by one with EVERY change to a weight, a threshold, a scale or a reader below.
    // Trades taken under different versions are counted apart, never together.
    version:5,      // 5 (29 Dec, docs/229): fixed applicable denominator, revised evidence inputs.
                    // 4 (25 Dec, docs/194): the forecast is for this exact strike and expiry, every reading has an age
                    //   limit, the forecaster's lean is read as numbers. A turned SWITCH is written beside the version.
                    // 3 (24 Dec): the forecast is read while holding under either engine label
    // Equal weights, except two that are shown and not counted (weight 0, from version 2;
    // research/live23dec/L/SCORES.md). Reach is below zero on nearly every entry because its
    // target is twice as far as its stop. The win chance is one number per book at entry.
    // Neither tells one trade from another. That is about how they are built: neither
    // has been shown to pick losing trades.
    weights:Object.freeze({evidence:1,winchance:0,reach:0,forecast:1,conditions:1,sidenow:1,books:1,sidewatch:1,premium:1,desks:1,lab:1}),
    take:20,        // total at or above this: TAKE (flat) / HOLD (holding)
    away:-20,       // total at or below this: STAY AWAY
    min:3,          // fewer readings than this: TOO FEW ANSWERS
    hold_s:35,      // a valid total stays on screen this long, with its age, when the next is momentarily invalid
    age_s:0,        // a held reading older than this shows its age: any held reading does
    word_by:5,      // the WORD changes at once when the total is this far past a line,
    word_gap_s:5,   // (after a silence longer than this the word starts afresh)
    word_s:10,      // or when it has stayed past the line this long. The number is never held back.
    // How old a reading may be and still count, in seconds: about two of its writer's periods, so one missed write
    // never blinks it and a stopped writer never counts. premium and desks are stamped by the minute.
    old:Object.freeze({forecast:5,voice:5,sidewatch:150,premium:180,card:12,desks:180,lab:10}),
    // The size of a reading that counts as fully for (+1) or fully against (-1).
    full:Object.freeze({forecast:.25,reach:50,desks:3,premium:.5,lean:.5})
  });
  const CALL_LABEL=Object.freeze({evidence:'Market evidence',winchance:'Ends-in-profit chance',reach:'Target before stop',
    forecast:'Option forecast',conditions:'Market push',sidenow:'Day direction',books:'Other books',
    sidewatch:'Option chart',premium:'Option holding up',desks:'Past patterns',lab:'Next 2 minutes'});
  // Only these exist while a trade is held; the rest apply flat and holding.
  const HELD_ONLY=new Set(['winchance','reach','conditions','books','desks']);
  const unit=x=>Math.max(-1,Math.min(1,x));
  const num=x=>typeof x==='number' && valid(x);
  // Live only: a source with a time must be young enough and not from the future. Without a time the caller's own test stands.
  const young=(s,at,limit)=>s.mode!=='live' || !num(at) || !num(s.published_s) || s.published_s-at<=limit && at-s.published_s<=5;
  // The same for a source stamped only 'HH:MM' (the minute it describes).
  const youngMinute=(s,t,limit)=>{
    const a=/^(\d\d):(\d\d)/.exec(typeof t==='string'?t:''), b=/^(\d\d):(\d\d)/.exec(typeof s.now==='string'?s.now.slice(11):'');
    return s.mode!=='live' || !a || !b || Math.abs((b[1]-a[1])*3600+(b[2]-a[2])*60)<=limit;
  };
  // Each reader returns a number in -1…+1, or null when it has nothing to say.
  // `x` is the set of side-file payloads the tab has. The observer reads the same files
  // itself while a trade is held (session_evidence.cjs, panelData).
  const CALL_READ={
    // A quarter of the evidence is worth at most a quarter of this input.
    // Preserve the earlier definition for inspecting pre-D229 observations.
    evidence:(s,a)=>num(a?.coverage) && a.coverage>=THIN && num(a.net) ?
      unit(a.net/(typeof s?.now==='string' && s.now.slice(0,10)<'2026-12-29'?a.coverage:100)) : null,
    winchance:s=>{
      const w=s.pos?.win_chance, v=w && (num(w.p_show)?w.p_show:w.p);
      return num(v) && v>=0 && v<=100 ? (v-50)/50 : null;
    },
    reach:s=>{
      const cv=s.pos?.conviction, c=cv?.chips_checked?.chips || cv?.chips;
      if(!Array.isArray(c) || c.length!==3) return null;
      const t=Number(c[1]?.[1]), st=Number(c[2]?.[1]);
      return c[1]?.[1]!=null && c[2]?.[1]!=null && num(t) && num(st) && t>=0 && st>=0 && t+st<=100 ? unit((t-st)/CALL.full.reach) : null;
    },
    forecast:(s,a)=>{
      const f=s.forecast;
      // One contract's forecast says nothing about another strike or expiry. No exact row: no reading.
      if(!f || f.expiry!=null && f.expiry!==s.w0 || !young(s,f.t,CALL.old.forecast)) return null;
      const at=(list,tags)=>Array.isArray(list) ? list.find(r=>r && r.side===a.side && r.strike===a.strike && tags.includes(r.tag)) : null;
      // "exe" the engine would buy it, "held" a book holds it, `near` the at-the-money contracts it also scores.
      const r=at(f.rows,['exe','held']) || at(f.near,['near']);
      return r && num(r.up) && num(r.down) ? unit((r.up-r.down)/CALL.full.forecast) : null;
    },
    conditions:s=>{
      const list=s.voice?.hold?.cond?.readings;
      if(!Array.isArray(list) || !list.length || !young(s,s.voice.t,CALL.old.voice)) return null;
      let w=0,g=0;
      for(const r of list){ if(r?.dir>0)w++; else if(r?.dir<0)g++; }
      return (w-g)/list.length;
    },
    sidenow:(s,a)=>{
      const n=s.voice?.now;
      if(!n || typeof n!=='object' || !young(s,s.voice.t,CALL.old.voice)) return null;
      if(n.side!=='CE' && n.side!=='PE') return 0;
      return num(n.score) ? (n.side===a.side?1:-1)*Math.min(4,Math.abs(n.score))/4 : null;
    },
    books:(s,a,x)=>{
      const v=x?.agree;
      if(SWITCH.SOLD_BOOKS_COUNT){
        if(v && Array.isArray(v.agree) && Array.isArray(v.disagree) && v.agree.length+v.disagree.length>0)
          return (v.agree.length-v.disagree.length)/(v.agree.length+v.disagree.length);
        const rows=a?.context?.peers?.rows;
        if(!Array.isArray(rows)) return null;
        const f=rows.filter(r=>r.state==='for').length, g=rows.filter(r=>r.state==='against').length;
        return f+g ? (f-g)/(f+g) : null;
      }
      // One population only: every other book, and only those HOLDING a side now. A book that has sold is not a vote.
      // The account's own other book is on its own line of the panel; it never stands in for this list (docs/194).
      if(!v || !Array.isArray(v.agree) || !Array.isArray(v.disagree)) return null;
      const f=v.agree.filter(r=>r?.held===true).length, g=v.disagree.filter(r=>r?.held===true).length;
      return f+g ? (f-g)/(f+g) : null;
    },
    sidewatch:(s,a,x)=>{
      const v=x?.side;
      if(!v || v.ok!==true || typeof s.now!=='string' || v.day!==s.now.slice(0,10) ||
         v.expiry!=null && v.expiry!==s.w0 || !young(s,v.made,CALL.old.sidewatch)) return null;
      const w=a.side==='CE'?v.calls:v.puts;
      return w==='clear'?1:w==='away'?-1:w==='unsettled'?0:null;
    },
    premium:(s,a,x)=>{
      const v=x?.hold;
      if(!v || v.ok!==true || !Array.isArray(v.events) || typeof s.now!=='string' || v.day && v.day!==s.now.slice(0,10) ||
         v.expiry!=null && v.expiry!==s.w0 || !youngMinute(s,v.t,CALL.old.premium)) return null;
      const live=v.events.filter(e=>e && e.active), own=live.some(e=>e.side===a.side), opp=live.some(e=>e.side!==a.side);
      return own===opp ? (own?0:null) : (own?1:-1)*CALL.full.premium;
    },
    desks:(s,a,x)=>{
      const v=x?.card;
      if(!v || v.ready!==true || !Array.isArray(v.desks) ||
         !young(s,v.made,CALL.old.card) || !youngMinute(s,v.t,CALL.old.desks)) return null;
      let more=0,fewer=0,all=0;
      for(const d of v.desks) for(const r of d?.readings||[]){ all++; if(r?.verdict==='more')more++; else if(r?.verdict==='fewer')fewer++; }
      return all ? unit((fewer-more)/CALL.full.desks) : null;
    },
    lab:(s,a,x)=>{
      // The forecaster's own numbers for the next 2 minutes (1 when 2 is past the close), cut where its sentence is cut
      // (forecast_lab/core.py: LEAN_SD .15, clear from .35). Never its words.
      const p=x?.lab;
      if(!p || p.ok===false || p.stale || p.warm || !Array.isArray(p.path) || !young(s,p.t,x.labOld||CALL.old.lab)) return null;   // labOld: the recorder's copy from disk
      const w=p.path.find(r=>r?.h===120) || p.path.find(r=>r?.h===60);
      if(!w || !num(w.mu) || !num(w.sd) || w.sd<=0) return null;
      const z=w.mu/w.sd, size=Math.abs(z);
      return size<.15 ? 0 : (z>0===(a.side==='CE')?1:-1)*(size>=.35?1:CALL.full.lean);
    }
  };
  // Both lists are fixed by the frozen weights for this page/worker build.
  const callIds=Object.keys(CALL.weights),flatCallIds=callIds.filter(id=>!HELD_ONLY.has(id));
  // The total for the side of reading `a` (the held contract, or the candidate when flat).
  function callTotal(s,a,x) {
    const holding=!!s?.pos, rows=[];
    let sum=0,wsum=0,n=0,of=0;
    for(const id of holding?callIds:flatCallIds){
      const w=CALL.weights[id];
      if(!(w>=0)) continue;
      const counted=w>0;            // weight 0: the row is returned with its value and enters nothing
      if(counted){ of++; wsum+=w; }
      let v=null;
      try { v=CALL_READ[id](s,a,x||{}); } catch { v=null; }
      if(!num(v)) v=null; else { v=unit(v)||0; if(counted){ sum+=w*v; n++; } }
      rows.push({id,label:CALL_LABEL[id],x:v,weight:w});
    }
    const total=n ? 100*sum/wsum : null;
    return {total,n,of,holding,rows,denominator:wsum,...callState(total,n,holding)};
  }
  // How solid a total is, for the eye only (docs/194 3.1). Nothing here changes the total, its weights or its badge.
  // marks: one per counted reading, in the fixed order: 1 for, -1 against, 0 answered neither way, null no answer.
  // lo..hi: where the total would stand if every missing reading answered fully against or fully for.
  // thin: three or fewer readings take a side, however many answered.
  function callDepth(c) {
    const r=(c?.rows||[]).filter(x=>x.weight>0);
    if(!r.length) return null;
    const got=r.filter(x=>x.x!=null), sum=got.reduce((n,x)=>n+x.weight*x.x,0), all=r.reduce((n,x)=>n+x.weight,0);
    const miss=all-got.reduce((n,x)=>n+x.weight,0);
    const marks=r.map(x=>({id:x.id,label:x.label,way:x.x==null?null:x.x>.05?1:x.x<-.05?-1:0}));
    const up=marks.filter(m=>m.way===1).length, down=marks.filter(m=>m.way===-1).length;
    return {marks,up,down,neither:got.length-up-down,missing:r.length-got.length,thin:up+down<=3,
      lo:100*(sum-miss)/all,hi:100*(sum+miss)/all};
  }
  // The part of a move between two totals that comes only from readings leaving or joining. null when the same
  // readings answered both times, or when that part is under three points.
  function callMoved(a,b) {
    if(!a || !b || a.holding!==b.holding || !num(a.total) || !num(b.total)) return null;
    const had=new Map(a.rows.filter(x=>x.weight>0&&x.x!=null).map(x=>[x.id,x])), has=b.rows.filter(x=>x.weight>0&&x.x!=null);
    const both=has.filter(x=>had.has(x.id)), joined=has.filter(x=>!had.has(x.id)), left=[...had.values()].filter(x=>!has.some(y=>y.id===x.id));
    if(!joined.length && !left.length) return null;
    const w=b.denominator||both.reduce((n,x)=>n+x.weight,0);
    if(!w || a.denominator!==b.denominator) return null;
    const mean=pick=>100*both.reduce((n,x)=>n+x.weight*pick(x),0)/w;
    const by=mean(x=>had.get(x.id).x)-a.total + b.total-mean(x=>x.x);
    return Math.abs(by)>=3 ? {by,left:left.map(x=>x.label),joined:joined.map(x=>x.label)} : null;
  }
  // The printed total and each reading's part of it, in whole points that add up to it exactly.
  // A total that has not reached a line never prints as the line: +19.6 is +19. The model's total is untouched.
  function callShares(c) {
    const on=(c?.rows||[]).filter(r=>r.weight>0 && r.x!=null), all=c?.denominator||on.reduce((n,r)=>n+r.weight,0);
    if(!all || !num(c.total)) return {total:null,by:{}};
    let want=Math.round(c.total);
    if(c.total<CALL.take && want>=CALL.take) want=CALL.take-1;
    if(c.total>CALL.away && want<=CALL.away) want=CALL.away+1;
    // Round every part down, then give the points left over to the largest remainders.
    const p=on.map((r,i)=>{ const e=100*r.weight*r.x/all, f=Math.floor(e+1e-9), d=e-f; return {id:r.id,i,f,rest:d>1e-9?d:0}; });
    let left=want-p.reduce((n,q)=>n+q.f,0);
    for(const q of [...p].sort((a,b)=>b.rest-a.rest||a.f-b.f||a.i-b.i)) if(left>0){ q.f++; left--; }
    for(const q of [...p].sort((a,b)=>b.f-a.f||a.i-b.i)) if(left<0 && q.f>0){ q.f--; left++; }
    return {total:want+0,by:Object.fromEntries(p.map(q=>[q.id,q.f+0]))};
  }
  // One badge, three states. AGAINST while holding sells nothing: the exit rules decide.
  function callState(total,n,holding) {
    if(!(n>=CALL.min) || !num(total)) return {bucket:'none',badge:'TOO FEW ANSWERS',tone:'quiet'};
    return callWord(total>=CALL.take?'take':total<=CALL.away?'away':'cheaper',holding);
  }
  function callWord(bucket,holding) {
    const badge=holding ? {take:'HOLD',cheaper:'SPLIT',away:'AGAINST'}[bucket] :
      {take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}[bucket];
    return {bucket,badge,tone:{take:'plus',cheaper:'need',away:'minus'}[bucket]};
  }
  // Steadies the WORD only. The total, the count and the rows of `c` pass through untouched.
  // `prev` is the last {key,at,bucket,since}: `since` is when the total first stood past the line.
  // The word follows at once when the total is word_by past the line, else after word_s seconds.
  // `crossing` is the line being crossed while the word waits. Trade records keep the raw state (callMark).
  function steadyWord(prev,key,at,c) {
    if(!c || c.bucket==='none' || !num(c.total) || !num(at)) return {keep:prev||null,call:c||null};
    const raw=()=>({keep:{key,at,bucket:c.bucket,since:null},call:c});
    if(!prev || prev.key!==key || at<prev.at || at-prev.at>CALL.word_gap_s || prev.bucket===c.bucket) return raw();
    const order=['away','cheaper','take'], up=order.indexOf(c.bucket)>order.indexOf(prev.bucket);
    const line=up ? (prev.bucket==='away'?CALL.away:CALL.take) : (prev.bucket==='take'?CALL.take:CALL.away);
    const since=prev.since??at;
    if(Math.abs(c.total-line)>=CALL.word_by || at-since>=CALL.word_s) return raw();
    return {keep:{key,at,bucket:prev.bucket,since},call:{...c,...callWord(prev.bucket,c.holding),crossing:line}};
  }
  // What a stage record keeps: the version (it fixes the weights), the bucket, the rounded
  // total, the count, and every reading asked by id: its value from -1 to +1, null when it
  // was missing. Counted or not, so the weights can be judged later.
  function callMark(s,a) {
    try {
      const c=callTotal(s,a,window.apexPanelData);
      // Only this observer publication. Never reuse an earlier mark, even
      // when quotes share the same second, contract or position.
      const frame=window.observerInputs;
      if(window.evidenceObserver && frame?.state===s && s.pos)
        frame.heldCall={reading:a,panel:window.apexPanelData,value:c};
      const x={};
      for(const r of c.rows)x[r.id]=r.x==null?null:near(r.x,3);
      return {v:CALL.version,...(changedSwitches.length?{sw:turned()}:{}),b:c.bucket,
        total:num(c.total)?near(c.total,1):null,n:c.n,of:c.of,x};
    } catch { return null; }
  }
  // No flicker. `prev` is the last shown value {key,at,value}. A valid value
  // replaces it. An invalid one keeps the previous value for hold_s seconds,
  // only for the same key: a new contract, a fill or a sale changes the key.
  function steady(prev,key,at,value) {
    if(value!=null) return {keep:{key,at,value},value,age:0,held:false};
    if(prev && prev.key===key && num(at) && num(prev.at) && at>=prev.at && at-prev.at<=CALL.hold_s)
      return {keep:prev,value:prev.value,age:at-prev.at,held:true};
    return {keep:null,value:null,age:null,held:false};
  }
  // One exact purchase, one current estimate, one clearly dated prior observation.
  // The latter never supplies a live net, exit decision, score or account mark.
  // 28 and 31 Dec: on a healthy feed the bids carry stamps 3 to 5 s old. At 3 s the figure turned from live to past and back
  // about 20 times a minute (30 Dec's five trades). A bid that changed, shrank or was withdrawn still ends it at once, below.
  const SALE=Object.freeze({fresh_s:6});
  function saleLine(prev,s,pack,now,local,tick) {
    const p=s?.pos;
    if(!p || p.adjustment || p.unresolved || s.phase==='CLOSED' || s.feed==='DONE')
      return {keep:null,text:'',tone:'quiet',state:'flat',view:null};
    const key=JSON.stringify([p.key,p.t_in,p.qty,p.src,p.source_instance,p.trigger_t,p.fill_entry,p.buy_fee,p.fill_in,s.mode,s.now?.slice(0,10),s.w0]);
    const qty=p.qty,okQty=Number.isSafeInteger(qty)&&qty>0;
    const paid=okQty&&num(p.fill_entry)&&p.fill_entry>0&&num(p.buy_fee)&&p.buy_fee>=0?p.fill_entry*qty+p.buy_fee:null;
    const valid=paid!==null&&num(p.t_in)&&p.t_in>0&&p.fill_in!=='ltp'&&!p.unpriced&&p.true_fill!==false&&
      (!s.w0||(!p.expiry||p.expiry===s.w0)&&p.key==='NIFTY|OPT|'+s.w0+'|'+p.strike+'|'+p.rr);
    const same=valid && prev?.key===key;
    let full=same?prev.full:null, blocked=same?prev.blocked:0;
    let reason=same?prev.reason:'', seen=same?prev.seen:0, shown=same?prev.units:0;
    const live=valid && num(now) && !p.stale&&!p.mark_stale&&!s.blackout?.on&&(!s.feed||s.feed==='LIVE')&&s.phase!=='PRE'&&
      !(num(s.health?.lag_s)&&Math.abs(s.health.lag_s)>5)&&
      !(num(s.feed_age_ms)&&s.feed_age_ms>4500)&&!(num(s.engine_age_ms)&&s.engine_age_ms>4500);
    const pause=why=>{reason=why;};
    const partial=n=>Number.isSafeInteger(n)&&n>=0&&n<qty;
    function sample(q,stamp,direct=false){
      if(!q?.held || q.k!==p.strike+'|'+p.rr || q.qty!==qty || !live)return;
      const x=q.exit,r=q.result;
      const at=num(x?.quoteAt)&&num(x?.depthAt)?Math.min(x.quoteAt,x.depthAt):null;
      const asof=num(stamp)?stamp:at;
      if(!num(asof)||asof<seen||asof>now+.001||asof<p.t_in)return;
      // Keep the original age, only for the same verified full sale. A
      // repeat cannot revive a lost bid or supply an estimate on its own.
      if(direct&&full&&!reason&&num(q.repeatAvg)&&q.repeatAvg===full.avg&&
         q.repeatTop===full.top&&q.bid===full.bid&&q.depthAt===full.depthAt&&q.quoteAt>=full.quoteAt){
        seen=asof;
        return;
      }
      const leg=x?.verdict==='top'?x.top:x?.sweep, n=leg?.units??x?.top?.units??q.topUnits;
      const coherent=s.mode!=='live' || (num(r?.proceeds)&&r.proceeds>0&&num(r.sellFees)&&r.sellFees>=0&&
        Math.abs(r.proceeds-r.sellFees-r.debit-r.netRs)<.005 && num(leg?.avg)&&leg.avg>0&&
        Math.abs(r.proceeds/qty-leg.avg)<.001&&num(x.top?.price)&&r.proceeds/qty<=x.top.price+.011);
      const priced=coherent&&(x?.verdict==='top'||x?.verdict==='sweep')&&(x.qty==null||x.qty===qty)&&n===qty&&r?.basisKind==='account'&&!r.unpriced&&
        num(r.netRs)&&num(r.debit)&&Math.abs(r.debit-paid)<.02;
      if(num(at)&&(!direct||priced)){
        const newest=Math.max(x.quoteAt,x.depthAt);
        if(at<p.t_in || newest>now+.001 || num(stamp)&&newest>asof+.001)return;
      }
      if(full && num(at) && at<full.at && priced)return;
      if(!direct && full?.direct && num(at) && num(x?.depthAt) && x.depthAt<full.depthAt-.00005 &&
          x.quoteAt<=full.quoteAt+.00005)return;
      if(priced && num(at) && at>blocked && now-at<=SALE.fresh_s){
        const bid=x.top?.price??x.top?.avg;
        if(num(bid)&&(!(bid>0)||num(leg.avg)&&leg.avg>bid+.011))return;
        full={net:r.netRs,at,bid,top:x.top?.units,avg:leg.avg,quoteAt:x.quoteAt,depthAt:x.depthAt,
          fees:num(r.sellFees)?r.sellFees+p.buy_fee:null,est:p.fill_in!=='sweep',basis:x.verdict};
        if(direct)full.direct=true;
        seen=asof;shown=qty;reason='';
      }else if(!priced){
        // A local miss may simply mean this tab has no ladder. A separate
        // observer may have it. Never discard its matched, newer complete bid.
        if(!x && full){
          const moved=num(q.bid)&&num(full.bid)&&Math.abs(q.bid-full.bid)>.011;
          const shrank=num(q.topUnits)&&num(full.top)&&q.topUnits<full.top;
          if(!num(q.quoteAt)||q.quoteAt<full.quoteAt||!moved&&!shrank)return;
          blocked=Math.max(blocked,q.quoteAt-.00005);
        }
        if(!x && !full && shown>0 && !partial(n))return;
        seen=asof;shown=partial(n)?n:0;
        pause(shown?whole(shown)+' of '+whole(qty)+' visible':direct&&q.why?q.why:x?.verdict==='short'?'Depth short':'Awaiting full bids');
        if(direct)blocked=Math.max(blocked,Math.min(asof,q.quoteAt)-.00005);
        else if(num(at) && (x.verdict==='short'||x.verdict==='unknown'||!coherent))blocked=Math.max(blocked,at);
      }
    }
    // Older sources cannot replace a more recent observation. Local depth
    // needs no observer process, scoring calculation or extra subscription.
    sample(pack?.analysis?.queue,pack?.at);
    sample(local,s?.published_s);
    if(tick?.preview)sample(tick.preview,tick.sample,true);
    if(!valid)pause('Check purchase price');
    else if(!live){
      pause(s.blackout?.on?'Feed paused':'Price paused');
      if(num(s.published_s))blocked=Math.max(blocked,s.published_s);
    }
    if(full && tick && num(tick.time) && tick.time>=full.quoteAt-.00005){
      const changed=!num(tick.bid)||!num(tick.ask)||!(tick.bid>0)||tick.ask<tick.bid||
        num(full.bid)&&Math.abs(tick.bid-full.bid)>.011 || num(full.avg)&&tick.bid+.011<full.avg;
      const smaller=num(full.top)&&num(tick.bq)&&tick.bq<full.top;
      if(changed||smaller){
        blocked=Math.max(blocked,tick.time-.00005);
        shown=partial(tick.bq)?tick.bq:0;
        pause(changed?'Bid changed':whole(shown)+' of '+whole(qty)+' visible');
      }else if(num(tick.revised) && tick.revised>full.at+.00005){
        blocked=Math.max(blocked,tick.revised-.00005);
        pause('Awaiting new depth');
      }
    }
    const age=full&&num(now)?now-full.at:Infinity;
    if(full&&!reason&&(age<0||age>SALE.fresh_s||full.at<=blocked))pause('Depth out of date');
    const active=!!full && live && !reason;
    const net=active?full.net:null;
    const keep={key,full,blocked,seen,reason,units:shown,qty,net};
    const view={net,at:full?.at,units:shown,of:qty,ageMs:Number.isFinite(age)?Math.ceil(age*1000):null,
      state:active?'live':full?'old':'waiting',est:full?.est,reason,full};
    if(!full)return {keep,view,text:'Net if sold unknown · '+(reason||'Awaiting full bids'),tone:'need',state:shown?'short':'unknown'};
    const n=Math.round(full.net),amount=Math.abs(n);
    const money=(full.est?'~':'')+(n<0?'−':n>0?'+':'')+'₹'+
      (Number.isSafeInteger(amount)?whole(amount):amount.toLocaleString('en-IN'));
    const elapsed=Number.isFinite(age)&&age>=0?Math.round(age)+'s ago':'age unknown';
    const text=active?'Net if sold '+money+' · '+whole(qty)+'/'+whole(qty)+' units · '+elapsed:
      'Last full bid '+money+' · '+elapsed+' · '+reason;
    return {keep,view,text,tone:!active?'need':n>0?'plus':n<0?'minus':'quiet',state:active?'live':'old'};
  }
  // The switches standing on the recommended side, by name. Empty = the counting of before 25 Dec.
  const STANDS={SOLD_BOOKS_COUNT:true,CANCELLED_QUEUE_RULE:false,ANCHOR_BLOCKS_GRADE:true,LEVEL_HISTORY_REPAIR:false,REPEATED_OI_POLL_REPAIR:false};
  const changedSwitches=Object.keys(SWITCH).filter(k=>SWITCH[k]!==STANDS[k]);
  const turned=()=>changedSwitches.slice();
  // The six-row grade in words. "Mixed" read as a second verdict beside the one total (docs/194).
  const gradeWord=g=>g==='Mixed'?'No clear side':g;
  // The key a held value belongs to: the contract, the fill and the count of sales.
  const steadyKey=(s,a)=>JSON.stringify([s?.now?.slice(0,10),s?.w0,a?.strike,a?.side,
    s?.pos?[s.pos.key,s.pos.t_in]:null,Array.isArray(s?.trades)?s.trades.length:0,s?.trades?.[0]?.t_out??null]);
  // The account's own record of the call: for each state, trades entered while
  // it showed and how many ended up after charges. `reviews` is calc.review(s).
  // `counts` and `rows` hold this version's trades only. Every version found has its own
  // counts under `versions`. A record without a version is version 1.
  // Only a call read within FILL_LAG seconds of the purchase is counted. A first reading later
  // than that is listed under `late`, a trade with no call at all under `missing`.
  function callRecord(reviews) {
    const blank=()=>({take:[0,0],cheaper:[0,0],away:[0,0],none:[0,0]});
    const out=blank(), versions={[CALL.version]:out}, rows=[], late=[], missing=[];
    for(const r of Array.isArray(reviews)?reviews:[]){
      const t=r?.trade, st=r?.stages, c=st?.fill?.call, f=c?null:st?.first?.call;
      if(!t || r.held) continue;
      const money=t.true_fill?t.net_rs:t.pnl_rs;
      if(!num(money) || !num(t.t_in) || typeof t.key!=='string') continue;
      const id=t.key+'@'+t.t_in, won=money>0;
      if(!c){
        if(f && f.v===CALL.version && Object.hasOwn(out,f.b)) late.push({id,b:f.b,won,money,lag:st.first.lag??null});
        else missing.push({id,won,money});
        continue;
      }
      if(!Object.hasOwn(out,c.b)) continue;
      const v=c.v===undefined?1:c.v;
      if(!Number.isSafeInteger(v) || v<1) continue;
      const into=versions[v]??=blank();
      into[c.b][1]++; if(money>0) into[c.b][0]++;
      if(v===CALL.version) rows.push({id,b:c.b,won,total:c.total??null,money});
    }
    return {counts:out,rows,versions,late,missing};
  }

  function read(fn, s, side, aux) {
    try { return fn?.(s,side,aux) || {reason:'Source module or input missing.'}; }
    catch { return {reason:'Input processing failed on this update.'}; }
  }
  function shared(s, side, stockFrame) {
    const l=read(window.ApexLevels,s,side,{sideWatch:window.apexSideWatch,brief:stockFrame.brief,levelFrame:stockFrame.levelFrame});
    return {clock:s.now.slice(11),anchor:l.anchor || {reason:l.reason}, structure:l.structure || {reason:l.reason},
      stocks:read(window.ApexStocks,s,side,stockFrame)};
  }
  // 24 Dec: a reading below zero only means the laptop clock runs slow; down to -5 s the prices are still current.
  const validLag = s=>s.mode!=='live'||(valid(s.health?.lag_s)&&s.health.lag_s>=-5&&s.health.lag_s<=5);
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
  // On a wide publication, resolve all raw contract and token conflicts
  // once. This differs from the narrower flow map. A malformed row still
  // invalidates a matching token, and duplicate contracts stay ambiguous.
  const candidateLimit=16;
  function quoteIndex(rows) {
    const CE=new Map(),PE=new Map(),ids=new Map();
    for(let i=0;i<rows.length;i++){
      const row=rows[i];
      if(!row)continue;
      const side=row.rr==='CE'?CE:row.rr==='PE'?PE:null;
      // Only the candidate prefix needs an index. Look through the tail
      // for conflicts, including tokens on malformed and opposite rows.
      if(side){
        if(side.has(row.strike))side.set(row.strike,null);
        else if(i<candidateLimit)side.set(row.strike,row);
      }
      if(Number.isSafeInteger(row.id) && row.id>=0){
        const seen=ids.get(row.id);
        if(seen!==undefined && seen!==row)ids.set(row.id,null);
        else if(i<candidateLimit)ids.set(row.id,row);
      }
    }
    return {CE,PE,ids};
  }
  function evaluate(s, side, strike, base,display,flows,kept,brief,index,key,candidate) {
    // The presentation total is rounded to rupees. Use the same paise and
    // full lots as config.all_in_lots. Older publishers omit capital_exact.
    const pos=s.pos, lot=s.lot_size, book=s.book;
    const capital=book?.capital_exact===undefined ? book?.capital : book.capital_exact;
    // A duplicate invalidates the contract even when the two rows look
    // identical. Distinguish it from absence for the off-band held quote.
    let h=null, matched=false;
    // Held positions have one known token. Check its uniqueness alongside
    // the raw contract scan, including malformed and opposite-side rows.
    // A token mismatch still takes the original independent validation.
    const token=pos?.id;
    let tokenRow,conflict=false;
    // In the raw index null means ambiguous. The verified flow map also
    // uses null for out-of-band contracts, which still need the raw scan.
    const entry=index && (side==='CE'||side==='PE') && Number.isFinite(strike) ?
      index.uniqueHeroes ? candidate ?? (index.heroActive||index.heroes).get(strike+side) ?? undefined :
        index[side].get(strike) : undefined;
    const indexed=entry!==undefined;
    if(indexed){
      matched=true;
      h=entry;
    }else if(Array.isArray(s.heroes)){
      for(const row of s.heroes){
        if(token!==undefined && row?.id===token){
          if(tokenRow!==undefined && tokenRow!==row)conflict=true;
          tokenRow=row;
        }
        if(row?.rr!==side || row.strike!==strike)continue;
        if(matched){h=null;break;}
        h=row;matched=true;
      }
    }else if(s.heroes!=null){
      // Preserve the non-array path, including refusing malformed sources.
      const rows=s.heroes.filter(r=>r?.rr===side && r.strike===strike);
      matched=!!rows?.length;
      h=rows?.length===1?rows[0]:null;
    }
    if(h?.key!==undefined && key===undefined)key=contract(s,side,strike);
    const quote=h && (h.key===undefined || h.key===key) &&
      (h.expiry===undefined || h.expiry===s.w0) && (h.id===undefined ||
        Number.isSafeInteger(h.id) && h.id>=0 &&
        (indexed?!!index.uniqueHeroes || index.ids.get(h.id)===h:tokenRow===h && token===h.id ? !conflict :
          !s.heroes.some(r=>r!==h && r?.id===h.id))) ? h : null;
    const ask=quote?.ask, paise=Math.round(ask*100);
    const qty=pos ? pos.qty : valid(capital) && capital>0 && Number.isSafeInteger(lot) && lot>0 && valid(ask) && paise>0
      ? Math.floor(Math.abs(ask*100-paise)>1e-7 ? capital/(lot*ask) : Math.round(capital*100)/(lot*paise))*lot : null;
    const slim=!display;
    // scoredRow discards the unselected queue's facts. Keep its complete
    // price and size tests, diagnostics and proof for a later purchase.
    const f=read(flows,s,side,{strike, qty, slim, brief:!!brief,omitQueueFacts:slim && !!kept});
    const same=!pos || pos.rr===side && ['CE','PE'].includes(side) && !!s.w0 &&
      Number.isSafeInteger(pos.strike) && pos.strike>0 && pos.strike===strike &&
      pos.key===(key??contract(s,side,strike)) && (!pos.expiry||pos.expiry===s.w0);
    const matchedFlow=same && f.flow?.strike===strike;
    const unavailable=matchedFlow && f.position && f.sellers ? null :
      {reason:f.reason || 'The selected contract has no matching current quote.'};
    const carried=same&&pos&&!matched&&f.flow?.strike===strike&&f.flow.heldQuote;
    const heldQuote=carried&&carried.id===pos.id&&carried.key===pos.key?carried:null;
    const offBand=pos && !quote && !heldQuote && Math.abs(s.atm-strike)>100;
    const flow=offBand ? {reason:'Held strike outside ATM ±100. A separate depth estimate cannot qualify the live queue.'}
      : matchedFlow ? f.flow : unavailable;
    const holdReason=!pos ? '' :
      !same || !validOwner(s,pos) || !valid(pos.t_in) || pos.t_in<=0 || pos.t_in>s.published_s ||
      pos.trigger_t!=null && (!valid(pos.trigger_t) || pos.trigger_t<=0 || pos.trigger_t>pos.t_in) ||
      h && (!quote || !sameRow(pos.id,h.id)) ? 'Held identity does not match the current publication.' :
      pos.mark_stale ? 'The held mark is stale. A fresh mark is required for a LIVE score.' : '';
    const essential=!holdReason && !!(quote||heldQuote) && flow.essential===true && Number.isSafeInteger(qty) && qty>0;
    let anchor;
    try { anchor=base.anchor?.forStrike?.(strike,display,slim||!!brief) || base.anchor; }
    catch { anchor={reason:'Strike-specific anchor calculation failed.'}; }
    const result=assessRows({anchor,stocks:base.stocks,flow,position:same && f.position || unavailable,
      structure:base.structure,sellers:same && f.sellers || unavailable,side,strike,qty,s,base}, essential,
      anchor?.pending!==false || anchor?.value==null, kept, slim, true);
    // Unselected candidates are frozen numerically. Format their paragraphs
    // only if the corresponding trade actually arrives.
    // Only a displayed reading carries the drill-down tables.
    if(!slim)result.context=context(s);
    if(holdReason)result.holdReason=holdReason;
    if(quote)result.quoteId=quote.id;
    if(!holdReason && heldQuote){result.quoteId=heldQuote.id;result.heldQuote=heldQuote;}
    if(!holdReason && (quote||heldQuote) && flow.flowProof)result.flowProof=flow.flowProof;
    if(!slim && !brief && !(pos && window.observerInputs?.state===s && window.observerInputs.deferHeldText))
      result.text=describe(result);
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
    if(row.levelRoom!==undefined && !(Array.isArray(row.levelRoom)&&row.levelRoom.length===2 &&
       row.levelRoom.every(x=>x===null)) && !recordedDirection(row))return false;
    const [p,n,coverage]=row.split.reduce(([p,n,c],[x,y,z])=>[p+x,n+y,c+z],[0,0,0]);
    const result=verdict(p,n,coverage,row.essential,row.split[2][2]>0,row.pending,row.counter);
    let grade=result.grade;
    if(row.gradeVersion!==undefined || row.strictGrade!==undefined){
      if(row.gradeVersion!==2 || row.strictGrade!==result.grade)return false;
      const z=row.factors;
      grade=gradeSupport(z[0]??0,z[1]??0,z[2]??0,z[3]??0,z[4]??0,z[5]??0,
        row.split[4][2],result.coverage,result.score!==null).grade;
    }
    return grade===row.grade && (row.score===null ? result.score===null :
      valid(row.score)&&valid(result.score)&&Math.abs(row.score-result.score)<1e-8);
  }
  function create() {
    let scope='', frames=[], records=new Map(), active='', last=0, stream='', expiry=null;
    // docs/183 C-01. Counted so a test and the journal can see which path ran.
    const recovery={hard:0,soft:0,why:''};
    // docs/181 section 8. One write-once reading per stage of a held trade:
    // fill, verified (first number if initially unavailable), decision (the reading before an
    // exit was decided) and close (the last held reading). The pre-trigger
    // reading stays in `records`. A stage, once written, is never replaced;
    // a different later value from another source is kept beside it.
    let stages=new Map(), held=null, parked=new Map(), watermark=0, revision=0;
    // docs/183 C-01. Two different recoveries.
    //  reset(why)     a new day, mode, policy, expiry or a clock that ran
    //                 backwards: nothing earlier is compatible, wipe it all.
    //  interrupt(why) a reconnect, a counted gap, a blackout, a stale feed, a
    //                 paused guard or a long silence between publications:
    //                 the market went on. Each calculator drops whatever needs
    //                 an unbroken stream (open visits, queue comparisons,
    //                 return windows) and keeps dated, completed evidence that
    //                 still passes its own identity and age checks.
    // The pre-trigger frames always go: an entry may never be graded on a
    // reading from the far side of a break.
    function reset(why='') {
      last=0; frames=[]; recovery.hard++; recovery.why=why;
      watermark=0; stream=''; expiry=null;
      if(why==='clock' || why==='expiry' || why==='session'){
        active=''; records.clear(); stages.clear(); held=null; parked.clear();
      }
      for (const source of [window.ApexLevels,window.ApexStocks,window.ApexFlows]) {
        try { source?.reset?.(); } catch { /* advisory only */ }
      }
    }
    function interrupt(why='',at) {
      // docs/186 B1/E3: the cut is the last time the stream can vouch for. A paused
      // publication that follows the last one without a silence vouches up to itself.
      const edge=valid(at) && last && at>=last && at-last<=4.5 ? at : last;
      last=0; frames=[]; stream=''; recovery.soft++; recovery.why=why;
      // A completed stage survives a break. A transient sample cannot stand
      // in for an event beyond the last publication we can vouch for.
      const cut=h=>{const x=h?.seen.at(-1);if(x && x.cut==null){x.cut=Math.max(edge,x.at);x.cutWhy='publication break';}};
      cut(held); for(const h of parked.values())cut(h);
      for (const source of [window.ApexLevels,window.ApexStocks,window.ApexFlows]) {
        // A calculator without the softer recovery is wiped, as before.
        try { (source?.interrupt ?? source?.reset)?.call(source); } catch { /* advisory only */ }
      }
    }
    function switchSession(s) {
      const next='apex.evidence.v5.'+JSON.stringify([s.mode,s.champion,s.now.slice(0,10),
        s.conductor?.policy??null,[...(s.conductor?.features||[])].sort(),!!s.conductor?.fault]);
      if (scope===next) return;
      reset('session'); scope=next;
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
    // docs/183 C-03. `fill` is a reading taken within FILL_LAG seconds of the
    // fill; a first reading later than that is kept under its real name,
    // `first`, with how late it was. `decision` is the last reading at or
    // before the time the exit was decided; `close` the last held reading at
    // or before the sale, written only when the matching closed trade exists.
    const stageKinds=['fill','first','verified','decision','close'];
    const FILL_LAG=2, EVENT_AGE=5, SEEN=120, PARK_S=900;
    // Parenthesized function expressions let V8 prepare first-fill code
    // at setup. No function is called and no market state is created here.
    const shot=(function shot(r,s,sequence,worker) {
      // Keep independent arrays while visiting each source row just once.
      const votes=[],factors=[],quality=[],why=[];
      for(const x of r.rows){
        votes.push(portion(x));
        factors.push(x.quality?x.points:null);
        quality.push(valid(x.quality)?near(x.quality,4):0);
        why.push(x.quality?(x.scope||'').slice(0,48):(x.reason||'').slice(0,48));
      }
      return {at:r.at,clock:r.clock,sequence,worker,split:votes,net:r.net,lo:r.lo??null,hi:r.hi??null,coverage:r.coverage,levelRoom:[r.rows[4].remainingFor??null,r.rows[4].remainingAgainst??null],score:r.score,grade:r.grade,
        gradeVersion:r.gradeVersion,strictGrade:r.strictGrade,factors,quality,why,
        qty:r.qty??null,bidQty:r.bidQty??null,essential:r.essential===true,
        pending:r.pending===true,counter:r.counter===true,
        peers:r.context?.peers??null,controller:r.context?.controller?.plan??null,mark_stale:!!s.pos?.mark_stale,
        // docs/187 item 6: the one call as it stood at this reading. Display record only.
        call:callMark(s,r),
        capturedBy:window.evidenceObserver?'observer':'tab'};
    });
    const saveStages=(function saveStages(s) {
      revision++;
      if (s.mode!=='live') return;
      try { window.sessionStorage?.setItem(scope+'#stages',JSON.stringify([...stages])); } catch { /* memory only */ }
    });
    // The newest reading at or before an event. A reading after the event can
    // never explain it; none within EVENT_AGE seconds is recorded as a gap.
    function before(seen,t) {
      for(let i=seen.length-1;i>=0;i--) if(seen[i].at<=t) return seen[i];
      return null;
    }
    const origin=()=>window.evidenceObserver?'observer':'tab';
    function signalTime(t) {
      // Pressure's exit_trigger_t is signal + 1. Confirm the path with the
      // measured signal-to-sale delay before recovering the original signal.
      if(t.reason==='SUMMIT opposing pressure' && valid(t.pressure_delay) && t.pressure_delay>=1 &&
         valid(t.exit_trigger_t) && t.exit_trigger_t-1>=t.t_in &&
         Math.abs(t.t_out-t.pressure_delay-(t.exit_trigger_t-1))<.000051)return t.exit_trigger_t-1;
      return t.exit_trigger_t;
    }
    const bare=({cut,cutWhy,...x})=>x;
    function decide(st,seen,t,source,reason,trade) {
      if(st.decision || !valid(t) || t<=0) return false;
      const why=typeof reason==='string'?reason.slice(0,80):null;
      const sane=!trade || t>=trade.t_in && (!valid(trade.t_out) || t<=trade.t_out);
      const x=sane ? before(seen,t) : null, age=x ? t-x.at : null;
      // docs/186 B1: only a decision later than the cut is behind the break.
      const cut=x!=null && x.cut!=null && t>x.cut;
      // docs/186 B7: an eligibility time is not the signal, so it is not exact.
      st.decision=x && age<=EVENT_AGE && !cut ? {...bare(x),decision_t:t,age:Number(age.toFixed(3)),source,reason:why,exact:source!=='pressure eligibility'} :
        {gap:true,decision_t:t,source,reason:why,capturedBy:origin(),
          note:!sane?'decision time outside the trade':cut && age<=EVENT_AGE?x.cutWhy+' before decision':x?'nearest earlier reading '+Number(age.toFixed(1))+' s old':'no earlier reading of this trade'};
      if(source==='pressure signal')st.decision.eligible_t=trade.exit_trigger_t;
      return true;
    }
    // A trade that left the screen waits here for its closed row. Without one
    // nothing is finalised: a lost or unresolved position is not a close.
    function settle(s) {
      let changed=false;
      for(const [id,h] of parked) {
        const t=(s.trades||[]).find(x=>x && !x.adjustment && identity(x)===id);
        if(!t || !valid(t.t_out) || !valid(t.t_in) || t.t_out<t.t_in || t.t_out>s.published_s) {
          if(s.published_s-h.left>PARK_S) parked.delete(id);
          continue;
        }
        parked.delete(id);
        const st=stages.get(id);
        if(!st) continue;
        const trigger=signalTime(t);
        if(valid(trigger) && trigger<=s.published_s)
          changed=decide(st,h.seen,trigger,trigger!==t.exit_trigger_t?'pressure signal':
            t.reason==='SUMMIT opposing pressure'?'pressure eligibility':'closed trade',t.reason,t)||changed;
        // docs/186 B6: an earlier decision the closed row did not confirm is kept, and says so.
        if(valid(trigger) && st.decision && valid(st.decision.decision_t) && st.decision.decision_t!==trigger && !st.decision.superseded){
          st.decision={...st.decision,superseded:true}; changed=true;
        }
        if(!st.close) {
          const why=typeof t.reason==='string'?t.reason.slice(0,80):null;
          const x=before(h.seen,t.t_out), age=x ? t.t_out-x.at : null;
          // docs/186 B2: a sale at or before the cut was seen through.
          const broke=x!=null && x.cut!=null && t.t_out>x.cut;
          st.close=x && age<=EVENT_AGE && !broke ? {...bare(x),t_out:t.t_out,age:Number(age.toFixed(3)),reason:why} :
            {gap:true,t_out:t.t_out,reason:why,capturedBy:origin(),
              note:broke && age<=EVENT_AGE?x.cutWhy+' before sale':x?'last held reading '+Number(age.toFixed(1))+' s before the sale':'no held reading of this trade'};
          changed=true;
        }
      }
      return changed;
    }
    // Called once per fresh publication. `current` is this publication's
    // reading of the held contract, or null when flat.
    function stage(s,current,sequence,worker,confirmed) {
      const p=s.pos;
      const live=p && !p.adjustment && current && current.at===s.published_s &&
        current.side===p.rr && current.strike===p.strike ? confirmed : null;
      let changed=false;
      if(held && held.id!==live) {
        parked.set(held.id,{seen:held.seen,left:s.published_s});
        while(parked.size>4) parked.delete(parked.keys().next().value);
        held=null;
      }
      if(live) {
        let st=stages.get(live);
        if(!st){ st={}; stages.set(live,st); while(stages.size>32)stages.delete(stages.keys().next().value); }
        if(!held) {
          // The same trade may come back after an unverified spell.
          held={id:live,seen:parked.get(live)?.seen||[]};
          parked.delete(live);
        }
        const now=current.holdReason ? null : shot(current,s,sequence,worker);
        if(!now && held.seen.length && held.seen.at(-1).cut==null){
          const x=held.seen.at(-1); x.cut=s.published_s; x.cutWhy=p.mark_stale?'stale mark':'publication break';
        }
        if(now && !st.fill && !st.first) {
          const lag=Number((now.at-p.t_in).toFixed(3));
          if(now.at-p.t_in<=FILL_LAG) st.fill={...now,lag}; else st.first={...now,lag};
          changed=true;
        }
        // A fill often precedes a usable quote. Keep that first numeric observation
      // separate and never rewrite the original fill or pre-trigger record.
      if(now && now.score!=null && !st.verified && now.at>p.t_in &&
         (st.fill||st.first)?.score==null){
        st.verified={...now,lag:Number((now.at-p.t_in).toFixed(3))};
        changed=true;
      }
      if(now)held.seen.push(now);
        if(held.seen.length>SEEN) held.seen.shift();
        // An exit waiting for its fill is published on the open position as
        // pending.since. That is the decision time; the reading that explains
        // it is the last one at or before it, never this later one.
        const since=p.pending && typeof p.pending==='object' ? p.pending.since : null;
        if(valid(since) && since<=s.published_s) changed=decide(st,held.seen,since,'pending exit',p.pending.reason,p)||changed;
        else if(valid(p.exit_trigger_t) && p.exit_trigger_t<=s.published_s) changed=decide(st,held.seen,p.exit_trigger_t,'open position',null,p)||changed;
      }
      if(parked.size) changed=settle(s)||changed;
      if(changed) saveStages(s);
    }
    // Resolve pre-trigger observations by event time. A delayed observer
    // cannot displace a fresher tab record. Retain the original if corrected.
    const record=(function record(id,row) {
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
    });
    const persist=(function persist(s) {
      if (s.mode==='live') {
        try { window.sessionStorage?.setItem(scope,JSON.stringify([...records])); } catch { /* memory only */ }
      }
    });
    const pin=(function pin(s,p,confirmed) {
      const id=confirmed??identity(p);
      if (id===active) return;
      const t=p.trigger_t;
      if (confirmed===undefined && !matchesFill(s,p)) return;
      const f=frames.findLast(frame=>frame.at<=t && t-frame.at<=1.25 && frame.data.has(p.key));
      const r=f?.data.get(p.key);
      // Compact closed-trade summaries omit row IDs. A current position
      // must also match the observed row in this uninterrupted stream.
      if (!r || r.side!==p.rr || r.strike!==p.strike ||
          (p===s.pos || p.id!==undefined) && !sameRow(p.id,r.quoteId)) return;
      const {at,clock,score,grade,coverage,qty}=r;
      const text=r.text??describe(r);
      const factors=r.rows.map(({points,quality})=>quality?points:null);
      if(record(id,{at,clock,score,grade,text,coverage,qty,factors,split:split(r.rows),lead:t-at,levelRoom:[r.rows[4].remainingFor??null,r.rows[4].remainingAgainst??null],
          gradeVersion:r.gradeVersion,strictGrade:r.strictGrade,essential:r.essential,pending:r.pending,counter:r.counter,
        capturedBy:window.evidenceObserver?'observer':'tab'}))persist(s);
    });
    function finish(s) {
      if(!valid(s.published_s)||s.published_s<=0||typeof s.now!=='string')return;
      switchSession(s);
      if(s.published_s<watermark || expiry!==null && s.w0!==expiry)return;
      // Only settle an identified closed row. No fresh market reading.
      if(held || parked.size)stage(s,null);
    }
    // True while no trade is held or waiting for its sale, so a flat publication cannot
    // write a trade stage.
    const idle=()=>!held && !parked.size;
    // `brief` is the observer's: the caller throws this reading away (the second publication
    // of a flat second). Every history advances and the pre-trigger frame is kept exactly as
    // always; only the tables and paragraphs nobody will read are not built. The context and
    // the two records a paragraph quotes stay, so a trade that arrives next gets the same text.
    function next(s,side,selected,sequence,worker,brief=false) {
      switchSession(s);
      const now=s.published_s, pos=s.pos;
      if(valid(now) && now>0){
        if(expiry!==null && s.w0!==expiry)reset('expiry');
        else if(now<watermark)reset('clock');
        watermark=now;
      }
      if(s.phase==='CLOSED' || s.feed==='DONE')finish(s);
      if (!valid(now) || now<=0 || s.blackout?.on || !validLag(s) || s.conductor?.inputs?.paused ||
          pos?.unresolved || pos?.adjustment || pos?.stale || s.phase==='CLOSED' ||
          s.mode==='live' && s.feed!=='LIVE') {
        // Market continuity is lost, the day is not. Idempotent while it lasts.
        if(last!==0 || !recovery.soft && !recovery.hard) interrupt('paused',now);
        const a=assess({},false,true);
        return {current:{...a,side:pos?.rr||side,strike:pos?.strike??selected??s.atm,
          text:'Market data unavailable. Waiting for a fresh observation.'},other:null,reviews:nextReviews(s)};
      }
      const key=[s.reconnects,s.blackout?.gaps_today].join('/');
      if (last && now-last>4.5) interrupt('gap');
      else if (stream && key!==stream) interrupt('stream');
      stream=key; expiry=s.w0;
      const fresh=now!==last;
      last=now;
      // One publication, one validated fill identity for pinning, stage
      // capture and the detached review. Never carry validity over to the
      // next quote. Even an invalid position keeps the original active key.
      let confirmed=null;
      if(pos && !pos.adjustment){
        const id=identity(pos);
        if(matchesFill(s,pos)){
          confirmed=id;
          if(frames.length)pin(s,pos,id);
        }
        active=id;
      }else active='';
      if (fresh && frames.length) {
        let n=0;
        for (const t of s.trades || []) {
          if(t.adjustment)continue;
          // The oldest retained publication must be at or before the
          // trigger. Count older trades toward the same three-row limit
          // without rebuilding identities and scanning impossible frames.
          if(valid(t.trigger_t) && t.trigger_t>=frames[0].at)pin(s,t);
          if(++n===3)break;
        }
      }
      const focus=pos?.rr || side;
      const strike=pos?.strike ?? selected ?? s.atm;
      // Flat publications share weighted rows across candidates. A held
      // publication has only one contract, so no row is reused.
      const stockFrame={brief:!!brief,levelFrame:!pos?{}:null}, kept=pos?null:new Map();
      const base=shared(s,focus,stockFrame);
      // Prepare once for both sides and every possible pre-trigger contract.
      let flows=window.ApexFlows;
      try {
        if(flows?.prepare){
          const batch=flows.prepare(s);
          flows=(_,rr,aux)=>batch(rr,aux);
        }
      }catch{flows=null;}
      // A complete flow identity check proves contract and token uniqueness
      // across this immutable publication. Use its active quotes for in-band
      // readings and the raw row for each candidate, even outside that band.
      // On any uncertainty keep the independent scans, including the tail.
      const frame=window.observerInputs;
      const index=frame?.state===s && frame.uniqueHeroes && frame.uniqueHeroes===s.heroes && frame.heroes ? frame :
        !pos && fresh && Array.isArray(s.heroes) && s.heroes.length>candidateLimit ? quoteIndex(s.heroes) : null;
      const current=evaluate(s,focus,strike,base,true,flows,kept,brief,index);
      let other=null;
      if (!pos) {
        const opp=focus==='CE'?'PE':'CE', otherBase=shared(s,opp,stockFrame);
        // Keep a display matrix for each ATM side in observer snapshots.
        other=evaluate(s,opp,s.atm,otherBase,!!window.evidenceObserver,flows,kept,brief,index);
        if(!other.text && !brief)other.text=describe(other);
        if (fresh) {
          const data=new Map();
          const candidates=(s.heroes || []).slice(0,candidateLimit);
          // These exact source rows are sufficient for a later pre-signal
          // vector. Every candidate's first matching quote is in this prefix.
          if(window.observerInputs?.state===s)window.observerInputs.candidateRows=candidates;
          for (const h of candidates) {
            if (!['CE','PE'].includes(h?.rr) || !valid(h.strike)) continue;
            const view=h.rr===focus ? current : other;
            // Only visible readings need a copy of the two anchor tables.
            // A complete identity check already compared every supplied
            // key with this contract. Derive absent or unverified keys here.
            const key=index?.uniqueHeroes && h.key!=null ? h.key : contract(s,h.rr,h.strike);
            const r=h.strike===view.strike ? view : evaluate(s,h.rr,h.strike,h.rr===focus ? base : otherBase,false,flows,kept,undefined,index,key,h);
            data.set(key,r);
          }
          frames.push({at:now,data});
        }
      }
      // Clock reversals reset the history above. Expired rows therefore
      // form a prefix, and the exact five-second boundary stays eligible.
      if(pos)frames.length=0;
      else{
        let drop=Math.max(0,frames.length-192);
        while(drop<frames.length && now-frames[drop].at>5)drop++;
        if(drop===1)frames.shift();
        else if(drop>1)frames=frames.slice(drop);
      }
      if (fresh) { try { stage(s,pos?current:null,sequence,worker,confirmed); } catch { /* the reading itself is unaffected */ } }
      const reviews=nextReviews(s,confirmed);
      // The journal already evaluated the contracts in this publication.
      // A repeated paint must never borrow a candidate from another instant.
      const newest=frames.at(-1);
      return {current,other,reviews,candidates:!pos && newest?.at===now ? newest.data : null};
    }
    const oneReview=(function oneReview(s,trade,id=matchesFill(s,trade)?identity(trade):null) {
      return {trade,entry:id===null?undefined:records.get(id),held:trade===s.pos,
        stages:id===null?undefined:stages.get(id)};
    });
    function nextReviews(s,confirmed) {
      // The detached sampler and its evidence row read only the open
      // review. Keep the full journal, pinning and sale processing above.
      if(window.evidenceObserver && window.observerInputs?.state===s)
        return s.pos && !s.pos.adjustment?[oneReview(s,s.pos,confirmed)]:[];
      return review(s);
    }
    function review(s) {
      switchSession(s);
      return [...(s.pos && !s.pos.adjustment?[s.pos]:[]),...(s.trades||[]).filter(t=>t && !t.adjustment).slice(0,25)]
        .map(trade=>oneReview(s,trade));
    }
    function journal(){ return {scope,entries:[...records],stages:[...stages]}; }
    // Another source's stages fill only what this one lacks. A stage that is
    // already written is immutable; a different value is noted beside it once.
    // New stages carry the same unrounded support, opposition and covered
    // budgets as entries. Legacy stages had only rounded quality and no
    // overlap. Their conflict grade cannot be independently reconstructed.
    function balanced(row){
      return Array.isArray(row.split) && row.split.length===6 &&
        row.split.every((parts,i)=>Array.isArray(parts)&&parts.length===3&&
          parts.every(v=>valid(v)&&v>=0)&&parts[2]<=owners[i][2]+1e-8&&parts[0]+parts[1]<=parts[2]+1e-8&&
          (parts[2]===0 ? row.factors[i]===null :
            valid(row.factors[i])&&Math.abs(parts[0]-parts[1]-row.factors[i])<1e-8)) &&
        Math.abs(row.split.reduce((n,v)=>n+v[2],0)-row.coverage)<1e-8 && consistent(row);
    }
    function reconciles(x){
      if(Math.abs(x.factors.reduce((n,v)=>n+(v??0),0)-x.net)>1e-8 ||
         x.score!==null && (!valid(x.score)||Math.abs(x.score-x.net)>1e-8) ||
         !Array.isArray(x.quality)||x.quality.length!==6||
         !x.quality.every((q,i)=>valid(q)&&q>=0&&q<=1&&
           (x.factors[i]===null?q===0:Math.abs(x.factors[i])<=owners[i][2]*(q+.000051))))return false;
      if(x.split!==undefined)return balanced(x) &&
        x.split.every((v,i)=>Math.abs(v[2]/owners[i][2]-x.quality[i])<=.000051);
      if(x.gradeVersion!==undefined||x.strictGrade!==undefined)return false;
      const qualified=x.coverage>=75 && x.essential===true && x.factors[2]!==null;
      return Math.abs(x.quality.reduce((n,q,i)=>n+q*owners[i][2],0)-x.coverage)<=.0051 &&
        // docs/186 B3: without a split the grade must still be possible for its net and coverage.
        (qualified ? x.score!==null && (x.grade==='Mixed' || x.grade==='Well supported' && x.net-(100-x.coverage)>=35 ||
            x.grade==='Poorly supported' && x.net+(100-x.coverage)<=-35) :
          x.score===null && x.grade==='Insufficient evidence');
    }
    function mergeStages(s,list) {
      let changed=false;
      if(!Array.isArray(list)) return false;
      for(const item of list.slice(-32)) {
        if(!Array.isArray(item) || typeof item[0]!=='string' || !item[1] || typeof item[1]!=='object') continue;
        let id;
        try{id=JSON.parse(item[0]);}catch{continue;}
        if(!Array.isArray(id)||id.length!==4||typeof id[0]!=='string'||!id[0].startsWith('NIFTY|OPT|'+s.w0+'|')||
           !valid(id[1])||id[1]>s.published_s||!valid(id[3])||id[3]<=0||id[3]>id[1]) continue;
        const sale=(s.trades||[]).find(t=>t&&!t.adjustment&&identity(t)===item[0]);
        let st=stages.get(item[0]);
        // A held reading cannot predate its own fill, and every one of the six
        // contributions must fit its budget. A gap marker carries no reading.
        const reading=x=>valid(x.at) && x.at<=s.published_s && x.at>=id[1] && Array.isArray(x.factors) && x.factors.length===6 &&
          x.factors.every((v,i)=>v===null || valid(v) && Math.abs(v)<=owners[i][2]+1e-8) &&
          valid(x.coverage) && x.coverage>=0 && x.coverage<=100 && valid(x.net) && Math.abs(x.net)<=x.coverage+1e-8 &&
          typeof x.clock==='string' && /^(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$/.test(x.clock) && reconciles(x) && size(x.qty) && size(x.bidQty) &&
          (x.sequence===undefined || Number.isSafeInteger(x.sequence) && x.sequence>0 && x.sequence%2===0);
        // docs/186 B3: the extras of a restored record are checked too.
        const size=v=>v==null || Number.isSafeInteger(v) && v>=0 && v<=1e7;
        const sources=['pending exit','open position','closed trade','pressure signal','pressure eligibility'];
        const sig6=x=>JSON.stringify([x.at,x.net,x.coverage,x.score??null,x.grade??null,x.gradeVersion,x.strictGrade,x.factors,x.bidQty??null,x.qty??null,x.peers??null,x.decision_t,x.t_out,x.split,x.levelRoom]);
        for(const kind of stageKinds) {
          const x=item[1][kind];
          if(!x || typeof x!=='object' || !['tab','observer'].includes(x.capturedBy)) continue;
          const event=kind==='decision'?x.decision_t:kind==='close'?x.t_out:null;
          if(kind==='decision'||kind==='close'){
            if(!valid(event)||event>s.published_s||event<id[1]||
               valid(sale?.t_out) && (event>sale.t_out||kind==='close' && event!==sale.t_out)||
               kind==='decision' && (x.source!==undefined && !sources.includes(x.source) ||
                 x.eligible_t!==undefined && !(x.source==='pressure signal' && valid(x.eligible_t) && Math.abs(x.eligible_t-event-1)<1e-6)))continue;
          }
          // docs/186 B6: a decision the closed row did not confirm fills an empty slot only, marked.
          const old=kind==='decision' && valid(sale?.exit_trigger_t) && event!==signalTime(sale);
          if(old){
            if(st?.[kind] || x.gap!==true && (x.mark_stale || !reading(x) || !valid(x.age)||x.age<0||x.at>event||event-x.at>EVENT_AGE||Math.abs(event-x.at-x.age)>.000501))continue;
            if(x.gap===true && (x.at!==undefined||x.factors!==undefined))continue;
            if(!st){ st={}; stages.set(item[0],st); }
            st[kind]={...x,superseded:true}; changed=true;
            continue;
          }
          if(x.gap===true) {
            if(event===null||x.at!==undefined||x.factors!==undefined)continue;
            if(!st){ st={}; stages.set(item[0],st); }
            if(!st[kind]){ st[kind]=x; changed=true; }
            continue;
          }
          if(x.mark_stale || !reading(x) || valid(sale?.t_out)&&x.at>sale.t_out)continue;
          const lag=x.at-id[1];
          if(event===null){
            if(!valid(x.lag)||x.lag<0||Math.abs(lag-x.lag)>.000501||
               (kind==='verified' ? x.score==null || lag<=0 || !(st?.fill||st?.first) ||
              (st.fill||st.first).score!=null || x.at<=(st.fill||st.first).at :
              (kind==='fill')!==(lag<=FILL_LAG)))continue;
          }else if(!valid(x.age)||x.age<0||x.at>event||event-x.at>EVENT_AGE||
            Math.abs(event-x.at-x.age)>.000501)continue;
          if(!st){ st={}; stages.set(item[0],st); }
          if(!st[kind]){ st[kind]=x; changed=true; }
          // A gap is the absence of a reading: the other source may supply one.
          else if(st[kind].gap){ st[kind]={...x,wasGap:st[kind].capturedBy}; changed=true; }
          // The original is never replaced. A different version is kept beside it, once per source.
          else if(sig6(st[kind])!==sig6(x) && !(st[kind].also||[]).some(v=>v.capturedBy===x.capturedBy)) {
            // A peer-only disagreement must retain both peer sets. Drop
            // nested revisions so alternative records cannot grow recursively.
            const {also:ignored,...alternate}=x;
            st[kind]={...st[kind],also:[...(st[kind].also||[]),alternate].slice(0,2)};
            changed=true;
          }
        }
        // A restart can occur between the last held observation and the
        // sale. Preserve the known stage and explicitly mark missing reads.
        if(st && (st.fill||st.first) && !st.close && !parked.has(item[0]) && held?.id!==item[0]){
          parked.set(item[0],{seen:[],left:s.published_s});
          while(parked.size>4)parked.delete(parked.keys().next().value);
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
        if(!balanced(row))continue;
        if(record(key,row))changed=true;
      }
      if(changed && save)persist(s);
    }
    return {next,idle,reset,interrupt,finish,review,journal,merge,stageRevision:()=>revision,recovery:()=>({...recovery})};
  }
  // Public DataGuard labels only. Never forward arbitrary exception text.
  function guardCause(why){
    if(typeof why==='string' && why.length<=72 && !/[\r\n]/.test(why)) {
      if(/^(?:starting|feed not live|feed has no futures quote|engine paused \d{1,6} s|feed silent: no quote on any instrument for \d{1,6} s|feed stale: futures quote \d{1,6} s old)$/.test(why))return why;
      if(why==='implausible futures jump'||/^implausible futures jump to \d{1,10}\.\d$/.test(why))return 'implausible futures jump';
    }
    return 'waiting for clean inputs';
  }
  window.ApexEvidence={CALL,SWITCH,turned,gradeWord,supportText,directionWord,setupWord,setupNote,gradeChecks,recordedDirection,callTotal,callShares,callDepth,callMoved,callState,callRecord,steady,steadyWord,saleLine,SALE,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
})();
