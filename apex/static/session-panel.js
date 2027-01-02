// Session evidence is read-only. A missing or late observer can never pause LIVE.
(() => {
  'use strict';
  const el=id=>document.getElementById('session'+id), ok=Number.isFinite;
  const host=el('Evidence');
  if(!host)return;
  // K4-5: the exchange's CE and PE are CALL and PUT in every table and note of this panel.
  const plain=x=>String(x??'—').replace(/(\d)(?=(?:CE|PE)(?![A-Za-z]))/g,'$1 ').replace(/(^|[^A-Za-z])(CE|PE)(?![A-Za-z])/g,(m,a,rr)=>a+(rr==='CE'?'CALL':'PUT'));
  const esc=x=>plain(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const fmt=(n,places=2)=>ok(n)?String(+n.toFixed(places)):'—';
  const pct=x=>ok(x)?fmt(x,1)+'%':'—';
  const clock=t=>ok(t)&&t>0&&t<1e11?new Date((t+19800)*1000).toISOString().slice(11,19):'—';
  const signed=n=>ok(n)?(n>0?'+':'')+fmt(n):'—';
  const rs=n=>ok(n)?(n>0?'+':n<0?'−':'')+'₹'+Math.abs(Math.round(n)).toLocaleString('en-IN'):'₹—';
  const leg=k=>String(k||'—').replaceAll('|',' ');
  const note=x=>'<p>'+esc(x)+'</p>';
  const fill=(e,value)=>{if(e&&e._body!==value){e.innerHTML=value;e._body=value;}};
  const table=(title,head,rows)=>'<div class="sessionTable" tabindex="0"><table><caption>'+esc(title)+
    '</caption><thead><tr>'+head.map(h=>'<th scope="col">'+esc(h)+'</th>').join('')+'</tr></thead><tbody>'+
    rows.map(row=>'<tr>'+row.map(v=>'<td>'+esc(v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
  function identity(s){
    const p=s.pos;
    return JSON.stringify([s.mode,s.now.slice(0,10),s.w0,s.atm,s.reconnects,s.blackout?.gaps_today,
      p?.key,p?.t_in,p?.trigger_t,p?.src,p?.qty,s.trades?.[0]?.t_in,s.book?.capital,s.feed,!!s.blackout?.on,
      p?.entry,s.book?.capital_exact,s.book?.funded_cash,!!p?.unresolved,!!s.conductor?.inputs?.paused,!!p?.mark_stale]);
  }

  let merged=null,mergedAt=0,saved=null,busy=false,due=-Infinity,fail=false;
  // The page's own stream can run late (a busy laptop, 25 Dec: 0.8 to 3.8 s), so a good reply can be AHEAD of the page. It is
  // early, not wrong. One waits here until the page's own publication reaches its second, and is checked again then;
  // nothing reads it before. Until then no other is asked for: a page that stays late would push out each one in turn.
  const LEAD_S=5, LEAD_MS=6000; let early=null;
  function settle(s){
    if(!early || !(s.published_s>=early.p.at))return;
    const {p,header,runtime}=early;early=null;
    if(validSnapshot(s,p,0)){saved=p;fail=false;return;}
    fail=true;window.DashboardHealth?.receive(header,null,'Observer response invalid',runtime);
  }
  const session=(s,p)=>p?.version===1 && p.day===s.now.slice(0,10) && ok(p.at) &&
    p.journal?.scope===('apex.evidence.v5.'+JSON.stringify([s.mode,s.champion,
      p.day,s.conductor?.policy??null,[...(s.conductor?.features||[])].sort(),!!s.conductor?.fault]));
  const same=(s,p)=>session(s,p) && p.at<=s.published_s;
  // Validate once per response before it can replace the last trustworthy
  // clock, chart, entry journal or availability totals. Each reference has
  // its own denominator. A flat second may also have a held observation.
  const count=n=>Number.isSafeInteger(n)&&n>=0;
  function series(c){
    if(!c||!count(c.expected)||!count(c.n)||c.n>c.expected||!count(c.paused)||c.paused>c.n)return false;
    const valid=c.n-c.paused;
    return [c.full,c.depth,c.complete].every(n=>count(n)&&n<=valid) && c.full<=c.depth &&
      Array.isArray(c.factors)&&c.factors.length===6&&c.factors.every(n=>count(n)&&n<=valid&&n>=c.complete);
  }
  function validSnapshot(s,p,elapsed){
    if(!session(s,p)||!ok(s.published_s)||!Array.isArray(p.journal.entries)||!Array.isArray(p.candidates)||
       typeof p.tx!=='string'||p.at===s.published_s && p.tx!==identity(s))return false;
    // The HTTP response can lead the socket. Compare to gateway time plus
    // monotonic transit, never the browser's wall clock. Selection still
    // requires a matching publication, contract and book. Up to LEAD_S the
    // page is late, not the reply wrong: load() makes it wait for its second.
    const gateway=s.gateway_time_s??s.published_s;
    if(!ok(gateway)||p.at>gateway+elapsed/1000+LEAD_S)return false;
    const d=p.analysis,c=d?.counts,h=p.health;
    const terminal=d?.terminal===true && d.paused===true && (s.phase==='CLOSED'||s.feed==='DONE');
    const sec=terminal?c?.last:Math.floor(p.at);
    if(!count(sec)||sec>Math.floor(p.at))return false;
    const open=Date.parse(p.day+'T09:15:00+05:30')/1000;
    // An append or stat error can leave an intact atomic snapshot. Only
    // accept null when the writer explicitly reports that failed detail row.
    const detailFailed=h?.bytes===null && h.detailLogged===false &&
      count(h.detailFailures) && h.detailFailures>0;
    if(!h||![h.starts,h.skipped,h.failures].every(count)||(!count(h.bytes)&&!detailFailed)||
       !series(c)||!c.n||c.last!==sec||!count(c.first)||c.first>sec||c.open!==open||
       c.first<open-2||sec>=open+86400||c.n>sec-c.first+1||
       c.expected!==Math.max(c.n,sec-open+1)||c.missing!==c.expected-c.n||
       !['CE','PE','held'].every(k=>series(c.byReference?.[k]))||
       (c.fill!=null&&!series(c.fill))||
       (c.flatStrikes!=null&&(!Array.isArray(c.flatStrikes)||c.flatStrikes.length>12||
         !c.flatStrikes.every(r=>series(r?.CE)&&series(r.PE)))))return false;
    return d.paused===true || (d.paused==null||d.paused===false) &&
      [d.rows,d.warnings,d.distress].every(Array.isArray);
  }
  function load(s,calc,notify){
    if(!calc||!s.now)return;
    settle(s);
    if(same(s,saved) && (saved!==merged || s.published_s<mergedAt)){calc.merge(s,saved.journal);merged=saved;mergedAt=s.published_s;}
    if(busy || performance.now()<due || early && performance.now()-early.since<LEAD_MS || document.hidden)return;
    const started=performance.now(),abort=new AbortController(),timeout=setTimeout(()=>abort.abort(),2400);
    busy=true;due=started+920;
    let header='',runtime='',problem='';
    fetch('/api/evidence',{signal:abort.signal,cache:'no-store'}).then(r=>{
      header=r.headers?.get?.('X-Apex-Build')||'';
      runtime=r.headers?.get?.('X-Apex-Observer')||'';
      if(!r.ok || header!=='171.1')throw Error('Observer or build unavailable');
      problem='Observer response invalid';
      return r.json();
    }).then(p=>{
      const elapsed=performance.now()-started;
      if(abort.signal.aborted||elapsed<0||elapsed>=2400)throw Error(problem='Observer timeout');
      if(p?.build!==header||!validSnapshot(s,p,elapsed))throw Error(problem);
      const last=early?.p||saved;
      if(last && last.day===p.day && p.at<last.at)throw Error(problem='Observer clock regressed');
      window.DashboardHealth?.receive(header,p,'',runtime);
      fail=false;
      if(p.at>s.published_s){early={p,header,runtime,since:performance.now()};return;}
      saved=p;early=null;
      if(same(s,p) && (s.feed==='DONE'||s.phase==='CLOSED')){
        try{calc.merge(s,p.journal);notify?.();}catch{ /* keep the tab result */ }
      }
      else if(p.at===s.published_s && typeof notify==='function') {
        // Reject a delayed or mismatched reply in the presenter. A paint
        // failure is independent of transport health.
        try{notify(p);}catch{ /* keep the tab result */ }
      }
    }).catch(()=>{
      fail=true;early=null;
      const reason=abort.signal.aborted?'Observer timeout':problem||'Observer '+(runtime&&runtime!=='running'?runtime:'unavailable');
      window.DashboardHealth?.receive(header,null,reason,runtime);
    }).finally(()=>{clearTimeout(timeout);busy=false;});
  }
  // This is the only exception to equal essential flags. It fills a missing
  // history window, never a missing current price, size or contract.
  function warmTarget(s,x,a){
    const cold=a.flowProof, warm=x.flowProof;
    if(s.mode!=='live'||s.feed!=='LIVE'||s.blackout?.on||
       !Number.isSafeInteger(s.reconnects)||s.reconnects<0||
       !Number.isSafeInteger(s.blackout?.gaps_today)||s.blackout.gaps_today<0||
       x.at!==s.published_s||a.at!==x.at||!ok(x.at)||
       x.side!==a.side||x.strike!==a.strike||x.qty!==a.qty||x.bidQty!==a.bidQty||
       !Number.isSafeInteger(a.qty)||a.qty<=0||!Number.isSafeInteger(a.bidQty)||
       // docs/187 item 8: under the sweep size test a top bid of one unit or more is enough.
       (a.sizeBasis==='sweep'&&x.sizeBasis==='sweep'?a.bidQty<1:a.bidQty<a.qty)||
       x.essential!==true||a.essential!==false||x.flowReady!==true||a.flowReady!==false||
       cold?.v!==1||warm?.v!==1||cold.baseline!==null||!ok(warm.baseline)||
       warm.baseline<=0||x.at-warm.baseline<10||x.at-warm.baseline>11.01||
       a.rows[2].quality!==0||x.rows[2].quality<.4||x.coverage<=a.coverage||
       a.rows.some((r,i)=>r.quality>x.rows[i].quality))return false;
    const p=s.pos;
    if(p && (p.unresolved||p.adjustment||p.rr!==x.side||p.strike!==x.strike||p.qty!==x.qty||
       p.key!=='NIFTY|OPT|'+s.w0+'|'+x.strike+'|'+x.side || !p.src ||
       !ok(p.t_in)||!ok(p.trigger_t)||p.trigger_t<=0||p.trigger_t>p.t_in||p.t_in>x.at))return false;
    // The local proof comes from the live target's validated, unambiguous
    // current row. Publication identity already checks expiry, generation,
    // fill, capital and source. Both endpoints must agree field for field.
    const l=cold.current,r=warm.current;
    return Array.isArray(l)&&Array.isArray(r)&&l.length===14&&r.length===14&&
      l.every((v,i)=>ok(v)&&v===r[i]);
  }
  // Validate the transmitted arithmetic with the same pure model, without
  // advancing any history. Each of the six owners must appear exactly once.
  function reconciled(x) {
    if(!x || !Array.isArray(x.rows) || x.rows.length!==6 ||
        !['essential','pending','flowReady','counter'].every(k=>typeof x[k]==='boolean') ||
        x.essential && (!x.flowReady || !Number.isSafeInteger(x.qty) || x.qty<=0 ||
          !Number.isSafeInteger(x.bidQty) || (x.sizeBasis==='sweep'?x.bidQty<1:x.bidQty<x.qty)))return false;
    const raw=Object.fromEntries(x.rows.map(r=>[r.id,r]));
    const result=window.ApexEvidence.assess(raw,x.essential,x.pending);
    const sameNumber=(a,b)=>a===b || ok(a)&&ok(b)&&Math.abs(a-b)<1e-8;
    if(!result.rows.every((r,i)=>{
      const z=x.rows[i];
      return z.id===r.id && z.label===r.label && z.budget===r.budget &&
        z.value===r.value && z.quality===r.quality &&
        sameNumber(z.overlap,r.overlap) && sameNumber(z.points,r.points);
    }))return false;
    // Confirmation is held on the summary, not repeated on each row.
    if(x.counter && (!x.rows[0].quality || !x.net))return false;
    const strict=x.counter && result.score!==null ? 'Mixed' : result.strictGrade;
    const grade=x.gradeVersion===2?result.grade:strict;
    if(x.gradeVersion!==undefined || x.strictGrade!==undefined || x.support!==undefined){
      const v=x.support,t=result.support;
      if(x.gradeVersion!==2 || x.strictGrade!==strict || !t || !v || v.grade!==grade ||
         v.driver!==t.driver || v.clear!==t.clear ||
         !['without','adverse','missing'].every(k=>sameNumber(v[k],t[k])))return false;
    }
    if(x.direction!==undefined && (x.direction!==result.direction ||
      !sameNumber(x.directionLo,result.directionLo) || !sameNumber(x.directionHi,result.directionHi)))return false;
    return x.grade===grade && x.contested===result.contested && x.robust===result.robust &&
      ['p','n','net','coverage','lo','hi','conflict','score'].every(k=>sameNumber(x[k],result[k]));
  }
  function losesEvidence(x,a) {
    // Keep whole readings. Do not splice independent histories or choose a
    // result on the sign of its score. A richer warm observer may still win.
    return a.score!=null && x.score==null || x.coverage<=a.coverage &&
      x.rows.some((r,i)=>!r.quality && a.rows[i].quality>0);
  }
  function candidateMap(list,at,contract,local) {
    if(list.length>16)return null;
    const map=new Map();
    for(const pair of list){
      if(!Array.isArray(pair)||pair.length!==2)return null;
      const [k,r]=pair;
      if(map.has(k)||r?.at!==at||!['CE','PE'].includes(r.side)||
         !Number.isSafeInteger(r.strike)||r.strike<=0||k!==contract(r.strike,r.side)||
         !reconciled(r))return null;
      const candidate=local?.get(k);
      if(candidate && (r.qty!==candidate.qty || r.bidQty!==candidate.bidQty))return null;
      map.set(k,r);
    }
    return map;
  }
  function mayUseObserver(s){
    if(s.mode!=='live'||s.feed!=='LIVE'||s.phase==='CLOSED'||s.blackout?.on||
       s.conductor?.inputs?.paused||!window.ApexEvidence.validLag(s))return false;
    const p=s.pos;
    // The published row id may legitimately move. The dated key and the
    // actual fill must agree even when the position is outside the ATM band.
    return !p || !p.unresolved&&!p.adjustment&&!p.stale&&!p.mark_stale&&['CE','PE'].includes(p.rr)&&
      Number.isSafeInteger(p.qty)&&p.qty>0&&Number.isSafeInteger(p.strike)&&p.strike>0&&
      p.key==='NIFTY|OPT|'+s.w0+'|'+p.strike+'|'+p.rr&&(!p.expiry||p.expiry===s.w0)&&
      ok(p.t_in)&&p.t_in>0&&p.t_in<=s.published_s&&
      (p.trigger_t==null||ok(p.trigger_t)&&p.trigger_t>0&&p.trigger_t<=p.t_in);
  }
  function choose(s,f,calc){
    try{
      const p=saved;
      if(fail || !same(s,p)||!mayUseObserver(s)||identity(s)!==p.tx||p.analysis?.paused||!p.analysis?.counts||
          s.published_s-p.at>4.5||!Array.isArray(p.candidates))return f;   // context only; a score still needs the exact stamp
      // A historical snapshot may supply research context. Never let it
      // overwrite a newer quote, bid-size gate, grade or contract matrix.
      // An exact observer response can arrive between socket events. Resolve
      // its independent entry journal before deciding which current view wins.
      if(p.at===s.published_s && p!==merged && (p.journal.entries?.length||p.journal.stages?.length) && f.reviews?.length){
        calc.merge(s,p.journal);
        merged=p;mergedAt=s.published_s;
        const reviews=calc.review(s);
        if(p.journal.stages?.length || reviews.some((r,i)=>r.entry!==f.reviews[i]?.entry))f={...f,reviews};
      }
      const context={...f,pack:p};
      if(p.at!==s.published_s)return context;
      const key=(k,r)=>'NIFTY|OPT|'+s.w0+'|'+k+'|'+r;
      const map=candidateMap(p.candidates,p.at,key,f.candidates);
      if(!map || s.pos&&map.size || !s.pos&&p.held!=null)return f;
      const a=f.current,other=a.side==='CE'?'PE':'CE';
      let x=s.pos?p.held:map.get(key(a.strike,a.side));
      const y=s.pos?null:map.get(key(s.atm,other));
      const matches=(x,a)=>x&&a&&x.at===p.at&&x.side===a.side&&x.strike===a.strike&&
        x.qty===a.qty&&x.bidQty===a.bidQty&&(x.essential===a.essential||warmTarget(s,x,a));
      if(!matches(x,a)||!s.pos&&!matches(y,f.other)||s.pos&&!reconciled(x))return f;
      if(losesEvidence(x,a)||!s.pos&&losesEvidence(y,f.other))return context;
      const atm=map.get(key(s.atm,a.side));
      if(!x.rows[0].matrix && atm?.at===p.at && atm.rows[0].matrix){
        const matrix={...atm.rows[0].matrix,selected:x.strike+' '+x.side};
        x={...x,rows:[{...x.rows[0],matrix,items:[...new Set([...atm.rows[0].items,...x.rows[0].items])]},...x.rows.slice(1)]};
      }
      if(a.rows[0]?.matrix&&!x.rows[0]?.matrix)return context;
      // docs/183 H-03. The observer follows ATM while flat, so its reading of
      // any other strike is compact: six numbers, no detail tables, no
      // paragraph. Never splice its score onto this tab's explanation. If the
      // numbers agree, the tab's complete reading stays. If the observer has a
      // different history, show its numbers and say the detail is absent.
      const rich=r=>!!r.context||r.rows.some(q=>q.facts);
      if(rich(a)&&!rich(x)){
        const near=(m,n)=>m===n||ok(m)&&ok(n)&&Math.abs(m-n)<1e-6;
        const sameFactors=x.rows.every((r,i)=>r.id===a.rows[i].id &&
          ['quality','points','overlap','value'].every(k=>near(r[k],a.rows[i][k])));
        if(sameFactors && x.pending===a.pending && x.counter===a.counter &&
           near(x.score,a.score)&&near(x.net,a.net)&&near(x.coverage,a.coverage)&&x.grade===a.grade)return context;
        x={...x,provenance:'observer',detailMissing:true,text:null};
      }
      if(!x.text)x={...x,text:window.ApexEvidence.describe(x)};
      return {current:x,other:y,reviews:calc.review(s),candidates:s.pos?null:map,
        sessionStamp:p.at,pack:p};
    }catch{return f;}
  }
  const names=['AVWAP','Nifty 50','Queue','OI','S/R','Wing IV'];
  const ratio=(n,m)=>ok(m)&&m>0&&ok(n)?pct(100*n/m):'untested';
  // One line and six cells, the same height whatever arrives, so nothing under it moves. The sentences are in the last fold.
  function pulse(from,why){
    const f=from?.[1],p=f?.pack,c=p?.analysis.counts;
    const bucket=!p?null:p.held?c.fill:c.byReference?.[f.current.side],of=bucket?.expected??bucket?.n;
    return '<small>'+esc(p?'Snapshot of '+clock(p.at)+' IST · how often each reading was there '+
      (p.held?'since the buy':'today, for the nearest '+(f.current.side==='CE'?'call':'put')):why)+'</small>'+
      '<div class="sessionRates">'+names.map((k,i)=>'<span>'+k+' <b>'+(p?ratio(bucket?.factors?.[i],of):'–')+'</b></span>').join('')+'</div>';
  }
  function remarks(from){
    const f=from?.[1],p=f?.pack;
    if(!p)return {n:0,html:''};
    const {analysis:d,health:h}=p,warn=d.warnings||[];
    let out=note('Snapshot of '+clock(p.at)+' IST');
    if(warn.length)out+='<div class="sessionWarn">'+warn.map(x=>note(String(x).replace(/(₹[\d,]+)\.\d+/g,'$1'))).join('')+'</div>';      // whole rupees
    if(h.failures||h.skipped||h.capped)out+=note(h.skipped+' dashboard publications skipped · '+h.failures+' observer errors'+(h.capped?' · daily recording limit reached':'')+'. See Availability.');
    if(d.comparison?.covered>0){
      const m=d.comparison;
      out+=note((p.held?'Held contract':'ATM call')+' · 1m balance change '+signed(m.changed)+
        ' pts. At equal factor budgets '+signed(m.shared)+' pts, budget change '+signed(m.mix)+
        ' pts. Instrument overlap is unknown.');
    }
    if(d.peak)out+=note('Best observed full-size bid sweep ₹'+fmt(d.peak.price)+' at '+clock(d.peak.at)+' IST · net '+rs(d.peak.netRs)+' · '+(d.peak.basis||'basis not stated')+(ok(d.peak.sourceRs)?' · at the signal price before charges '+rs(d.peak.sourceRs):'')+'.');
    const active=d.rows.find(r=>r.k===f.current.strike+'|'+f.current.side);
    if(active?.why)out+=note(leg(active.k)+' · '+active.why);
    if(d.opinion)out+=note(d.opinion);
    if(d.distress?.length)out+=note('Premium up through the prior ask while OI fell · '+d.distress.map(x=>leg(x.k)+' ('+signed(x.oi)+
      (Number.isSafeInteger(x.checks)&&Number.isSafeInteger(x.of)?' · '+x.checks+'/'+x.of+' covering checks'+(x.cover?' · '+x.cover:''):'')+')').join(', ')+
      '. Covering is one reading consistent with this. The seller is unknown.');
    return {n:warn.length,html:out};
  }
  function Room(d,f){
    const rows=d.rows.slice().sort((a,b)=>(a.rank||99)-(b.rank||99)||a.k.localeCompare(b.k));
    const needs=(r,i)=>r.needs?fmt(r.needs[i][1],1)+' / '+fmt(r.needs[i][2],1):'—';
    let out=note('Prices, grades and ranks are those of the snapshot. The live card has the current bid.');
    out+=table('Five-minute scenarios at '+clock(f.pack.at)+' IST · modelled % after charges',
      ['Rank','Contract','Units','Top bid qty','Buy ₹','Sell ₹','Net ₹','Net %','Room pts','IV flat','IV −1','Limit','Reason'],
      rows.map(r=>[r.rank,leg(r.k)+(r.offBand?' · outside band':''),r.q,r.topQty,fmt(r.buy),fmt(r.bid),signed(r.netRs),pct(r.netPct),fmt(r.room),pct(r.base),pct(r.adverse),r.binding,r.why]));
    // docs/183 C-02: a held row says which price it is measured from, and
    // shows the rule-price figure beside the account figure, never merged.
    const own=rows.find(r=>['account','source','unknown'].includes(r.basisKind));
    if(own)out+=note('Held trade money · '+(own.basisKind==='account'?'account fill':own.basisKind==='source'?'estimate on the signal price':'account fill not published')+
      ' · net '+rs(own.netRs)+(ok(own.proceedsNet)?' · sale proceeds after sell charges ₹'+fmt(own.proceedsNet,0)+' (not profit)':'')+
      (ok(own.sourceRs)?' · at the signal price before charges '+rs(own.sourceRs):'')+(own.unpriced?' · the buy had no quote':'')+' · '+(own.basis||'')+'.');
    out+=table('Quote evidence and affordability · quantities below are separate estimates',
      ['Contract','Quote IST','Depth IST','Valid through','Cash basis','Affordable units','Carried units','Cost %'],
      rows.map(r=>[leg(r.k),clock(r.quoteAt),clock(r.depthAt),clock(r.validUntil),r.cashBasis,r.fundedQty,r.carriedQty,pct(r.friction)]));
    out+=table('Required favourable futures points · flat IV / IV down one point',['Contract','Net +10%','Net +20%','Net +30%'],
      rows.map(r=>[leg(r.k),...([0,1,2].map(i=>needs(r,i)))]));
    // docs/181 idea 6: when no ranking exists, say why and still show the cost to a target.
    if(d.rank&&typeof d.rank.reason==='string')out+=note('No ranking · '+d.rank.reason+
      (Array.isArray(d.rank.why)&&d.rank.why.length?' · '+d.rank.why.slice(0,6).map(x=>x[0]+(x[1]>1?' ×'+x[1]:'')).join(' · '):''));
    if(Array.isArray(d.cost)&&d.cost.length){
      const need=(r,i)=>Array.isArray(r.needs)&&r.needs[i]?fmt(r.needs[i][1],1)+' / '+fmt(r.needs[i][2],1):'—';
      out+=table('Cost to a target without a grade · '+(typeof d.costBasis==='string'?d.costBasis:'displayed quotes'),
        ['Contract','Units','Buy ₹','Bid ₹','Now %','Net +10%','Net +20%','Net +30%','Limit'],
        d.cost.slice(0,12).map(r=>[leg(r.k)+(r.held?' · held':''),r.qty,fmt(r.buy),fmt(r.bid),pct(r.nowPct),need(r,0),need(r,1),need(r,2),r.why]));
    }
    out+=note('Held rows use the paper fill and quantity. Net is the estimated bid sweep less that fill and modelled charges. The separately funded ledger can differ. Flat rows walk the displayed asks and bids at the full estimated quantity. A second observation can differ. Projections apply local delta, capped gamma, elapsed theta and vega to the observed exit bid. Room ends at a tested barrier. Targets ignore barriers and stop at 200 points. These are sensitivities, with no estimated hit probability.');
    if(d.peak){
      const before=f.reviews.find(r=>r.held)?.entry?.factors;
      out+=table('Weighted points at separate observations',['Factor','Pre-trigger','Best bid','Current','From best bid'],
        f.current.rows.map((r,i)=>{const x=r.quality?r.points:null,y=d.peak.points[i];return [r.label,signed(before?.[i]),signed(y),signed(x),signed(ok(x)&&ok(y)?x-y:null)];}));
    }
    if(d.ledger.length)out+=table('Supplementary exits · first observed aligned book within five seconds of decision · no cash carry',
      ['Account','Decision IST','Contract','Units','Depth delay s','Quote delay s','Observed delay s','Sell ₹','Net ₹','Coverage'],
      d.ledger.slice().reverse().map(v=>[v.book,clock(v.decision),leg(v.k),v.qty,fmt(v.stamp-v.decision),fmt(v.quoteAt-v.decision),fmt(v.observedAt-v.decision),fmt(v.price),signed(v.net),v.reason||'Observed depth estimate']));
    return out;
  }
  function Zones(d,f){
    const edge=d.series.at(-1)?.[0]??0;
    const x=t=>Math.round(720*(1-(edge-t)/1800));
    const path=(col,colour)=>{
      let p='',last=null,previous=null;
      for(const [t,a,b,,support,resistance,generation] of d.series){
        const identity=JSON.stringify([generation,col!==2?support:null,col!==1?resistance:null]);
        if(identity!==previous)last=null;
        previous=identity;
        const value=col===1?a:col===2?b:ok(a)&&ok(b)?a-b:null;
        if(!ok(value)){last=null;continue;}
        p+=(last!==null&&t-last<=5?'L':'M')+x(t)+' '+(108-value)+'h.5';last=t;
      }
      return p?'<path d="'+p+'" stroke="'+colour+'" fill="none" stroke-width="2"/>':'';
    };
    const trace='<svg viewBox="0 0 720 216" role="img" aria-label="Support, resistance and their signed difference. Vertical lines mark entries.">'+
      '<path d="M0 8H720M0 108H720M0 208H720" stroke="#73849a" opacity=".45"/>'+
      d.markers.filter(t=>t>=edge-1800).map(t=>'<path stroke="#efd188" stroke-dasharray="4 4" d="M'+Math.min(719,x(t))+' 0v216"/>').join('')+
      path(1,'#60dcb0')+path(2,'#ff8a89')+path(3,'#89beff')+'</svg>';
    const zone=z=>z?fmt(z.level)+' · '+z.strength+'/100 · '+z.count+'×':'—';
    return note('Five-second samples · green support · red resistance · blue support minus resistance · gold entry. Scale +100 to −100. A break marks a missing reaction, new level or reset.')+trace+
      note(clock(edge-1800)+' – '+clock(edge)+' IST')+
      table('Levels · strength · confirmed reactions',['Instrument','Last','Support','Resistance'],
      [...Object.entries(f.current.rows[4].reactions||{}).map(([k,v])=>({k,...v})),...d.market.markets.filter(r=>r.k!=='NIFTY|FUT')]
        .map(r=>[leg(r.k),fmt(r.price),zone(r.support),zone(r.resistance)]));
  }
  function Breadth(d){
    const r=d.market.stocks;
    return note(r.filter(z=>ok(z.px)).length+' fresh independent candles. These averages weight one-second cash closes by reported volume from the first accepted bar in the connection. A reconnect starts a new anchor. Only the separate constituent factor scores returns.')+
      table('Cash context · one row per symbol',['Name','Sector','Weight','Price','Anchor','From IST','Gap','S','R','Accepted','Longest gap s','Gaps','Last rejection'],
        r.slice().sort((a,b)=>b.w-a.w).map(z=>[z.sym,z.sector,fmt(z.w,4),fmt(z.px),fmt(z.line),clock(z.from),pct(z.gap),z.s,z.r,
          z.health?.[0],fmt(z.health?.[1]),z.health?.[2],z.health?.[3]]));
  }
  function Queue(d){
    const m=d.micro;
    const q=d.queue,x=q?.exit,word={top:'Top bid takes all',sweep:'Visible bids take all',short:'Visible bids fall short',unknown:'Not known'};
    const exitRow=(name,r)=>r?[name,r.units,fmt(r.avg),signed(r.gross),fmt(r.fees),signed(r.net),r.left]:[name,null,null,null,null,null,null];
    // docs/183 H-06: volume given to this price, or the shared-group words when it cannot be split.
    const given=p=>p.cls==='shared'||p.kind==='shared'?(p.words||'shared · allocation unknown'):ok(p.attributed)?fmt(p.attributed,0)+(p.execution?' · '+p.execution:''):(p.execution||null);
    const event=p=>p?[clock(p.at),(p.side?'Ask ':'Bid ')+fmt(p.mark),p.cls||p.kind,signed(p.size),ok(p.rel)?fmt(p.rel,1)+'×':null,
      ok(p.explained)?pct(100*p.explained):null,given(p),p.confidence+(p.rateOnly?' · averaged rates only':''),p.state,ok(p.age)?fmt(p.age,0)+'s':null]:null;
    let lead='';
    if(q){
      lead+=note('Full-quantity exit · '+leg(q.k)+' · '+(q.qty??'—')+' units'+(q.held?' held':' estimated')+(q.offBand?' · outside the ATM band':'')+
        ' · '+(word[x?.verdict]||'Not known')+(x?.why?' · '+x.why:'')+(q.gate==='Top bid only'?' · the grade’s size test stays top bid only.':
        q.gate==='Full visible quantity'?' · The grade requires visible bids for the full quantity. A short or unknown exit fails the size check.':
        ' · A verified bid qualifies the quote. Full exit depth is checked separately.'));
      if(x&&(x.top||x.sweep))lead+=table('Selling the full quantity now · '+(x.source||'source unknown')+' · '+(x.levels??'—')+' levels · quote '+clock(x.quoteAt),
        ['Basis','Units','Avg ₹','Gross ₹','Charges ₹','Net ₹','Left unfilled'],
        [exitRow('Top bid only',x.top),exitRow('Sweep of visible bids',x.sweep),['Given up against top price',null,null,signed(ok(x.walk)?-x.walk:null),null,null,x.unfilled]]);
      if(q.strongest)lead+=table('Strongest tracked level · this contract',['IST','Level','Class','Δ qty','× level avg','Volume explains','Volume given','Confidence','State','Age'],[event(q.strongest)]);
      if(Array.isArray(q.events)&&q.events.length)lead+=table('Tracked price levels · last 15 seconds · one row per price',
        ['IST','Level','Class','Δ qty','× level avg','Volume explains','Volume given','Confidence','State','Age'],q.events.slice(0,8).map(event));
      const r0=q.result;
      if(r0)lead+=note('Result if the full quantity is sold at the displayed bids · net '+rs(r0.netRs)+' · '+(r0.basis||'basis not stated')+(ok(r0.sourceRs)?' · at the signal price before charges '+rs(r0.sourceRs):'')+(r0.why?' · '+r0.why:'')+'.');
      const im=q.impact;
      if(im)lead+=note('Square-root impact · a what-if, coefficient assumed (Y = '+(im.Y??'—')+') · '+
        (ok(im.perUnit)?'₹'+fmt(im.perUnit)+' per unit, ₹'+fmt(im.total,0)+' in all ('+pct(im.pctOfBid)+' of the bid) · order is '+pct(ok(im.share)?100*im.share:null)+' of projected volume · observed ladder cost ₹'+fmt(im.observedWalk,0)+'.':
          'not available · '+(im.why||'inputs missing')+'.')+(im.caution?' '+im.caution:''));
      if(Array.isArray(q.models)&&q.models.length)lead+=table('Six execution models · status and evidence · no score credit',
        ['Model','Status','Value','Unit','Samples','Needs','Evidence'],q.models.slice(0,6).map(r=>[r.name,r.status,ok(r.value)?fmt(r.value,3):null,r.unit,r.n,r.need,r.evidence]));
    }
    return lead+note('Each displayed price is followed across updates for 15 seconds. Classes: aggression (volume and signed prints explain the loss), absorption (hit and held), replenishment, withdrawal (size left with little or no volume), repriced, build, unknown. Volume is the contract’s total for the interval and is spent once: when several prices lost size on less volume than their combined loss, they are shown as one shared event with the split unknown. Buy and sell rates are ten-second averages, not exact for the interval. Order counts are orders, not participants. A class is a reading consistent with the changes. It cannot prove a fill or count people.')+
      table('Displayed queues · up to five levels · events last 15 seconds',['Contract','Bid / ask','Orders B / A','Size skew','Event','Δ qty','Δ top orders','Δ depth orders','Defences','Volume in interval','Δ mid'],
        d.books.flatMap(r=>(r.pulses?.length?r.pulses:[r.pulse]).map(p=>[leg(r.k),fmt(r.bid)+' / '+fmt(r.ask),r.orders.join(' / '),pct(r.skew),
          p?clock(p.at)+' '+(p.side?'Ask ':'Bid ')+p.kind+' @ '+fmt(p.mark):null,signed(p?.size),signed(p?.delta),signed(p?.depthDelta),p?.defences,p?p.traded?'Yes':'No':null,signed(p?.move)])))+
      note('Nifty futures · 90 seconds · Roll spread '+fmt(m.roll,3)+' ('+fmt(m.rollPairs,0)+' adjacent pairs) · signed-volume slope '+fmt(m.lambda,3)+' pts / 1,000 units ('+m.paired+' pairs'+(ok(m.lambdaR2)?', R² '+fmt(m.lambdaR2,2):'')+') · on midpoint change '+fmt(m.lambdaMid,3)+' ('+(m.midPairs??'—')+' pairs'+(ok(m.lambdaMidR2)?', R² '+fmt(m.lambdaMidR2,2):'')+')'+
        [m.rollWhy,m.lambdaWhy,m.lambdaMidWhy].filter(x=>typeof x==='string').map(x=>' · '+x).join('')+'. Sampled proxies require 20 observations and a valid covariance or variance. No score credit.');
  }
  // docs/181 idea 4: each field-OI change read with its own premium. Display only.
  function writerRows(d){
    if(!Array.isArray(d.writers)||!d.writers.length)return '';
    return table('Open interest with its own premium · last minute · '+d.writers.length+' of '+(d.writersSeen??d.writers.length)+' changes',
      ['Contract','Δ OI','Δ OI %','Δ premium ₹','Through','Reading','Covering checks','Covering','Volume','Futures pts'],
      d.writers.slice(0,12).map(x=>[leg(x.k),signed(x.oi),pct(x.pct),signed(x.mid),x.through?'prior '+x.through:null,x.cls,
        Number.isSafeInteger(x.checks)?x.checks+'/'+x.of:null,x.cover,x.volume,signed(x.move)]))+
      note(typeof d.oiBasis==='string'?d.oiBasis:'Display only.');
  }
  function Risk(d){
    const z=d.stress;
    const labels=[...new Set([d.weekly,d.next,d.monthly].filter(Boolean))];
    return note('Matched call and put observations in ±500 points. Changes use the same strike and expiry 60–63 seconds earlier. The next and monthly dates can coincide. Missing legs stay blank.')+
      table('Open interest by expiry',['Date','Call OI','Put OI','Pairs now','Matched pairs','Δ CE','Δ PE','Largest change'],
        labels.map(day=>{const r=d.terms.find(x=>x.expiry===day);return [day,r?.ce,r?.pe,r?.pairs,r?.matched,signed(r?.dc),signed(r?.dp),r?.max?r.max.k+' '+r.max.rr+' '+signed(r.max.d):null];}))+
      (d.matched.shifts.length?table('Opposing OI changes · possible rolls only',['Strike','Further expiry','Front Δ','Further Δ'],
        d.matched.shifts.map(x=>[leg(x.k),x.far,signed(x.front),signed(x.back)])):note('No matched near decline and further increase observed.'))+
      (d.matched.calendars.length?table('Short front, long further · change in close-out mark over about a minute',['Strike','Further expiry','₹ per unit'],
        d.matched.calendars.map(x=>[leg(x.k),x.far,signed(x.change)])):note('Calendar needs two matched, fresh maturities at both endpoints.'))+
      table('Hypothetical seller P&L · ₹ per unit · five minutes · IV +1 point',
        ['Structure at '+z.at,...z.shifts.map(x=>signed(x)+' pts')],z.result.map(r=>[r.name,...r.pnl.map(signed)]))+
      (ok(z.moved)?note('Futures moved '+signed(z.moved)+' pts in the last minute. '+(Array.isArray(z.exposed)&&ok(z.column)?
        (z.exposed.length?'If that extends to '+signed(z.column)+' pts these templates lose · '+z.exposed.slice(0,12).join(', ')+'.':'No template loses if that extends to '+signed(z.column)+' pts.'):
        'Under 5 pts · no template is singled out.')+' '+(typeof z.basis==='string'?z.basis:'')):'')+
      writerRows(d)+
      note('Scenario marks omit friction and changes in skew. Credit spreads and the butterfly use 50-point wings. The condor sells ±50 and buys ±100. Ratios buy one ATM and sell two 50 points out. The hedged straddle offsets initial delta once. No inference of actual positions, intent or forced exits.');
  }
  const pollNames={side_watch:'Side watch',trade_card:'Trade card',money_map:'OI money map',premium_hold:'Premium held up',
    shadow_books:'Shadow books',nifty_breadth:'Nifty 50',indicators:'Indicators',agreement:'Book agreement',forecast_lab:'Forecast Lab',agree:'Book agreement'};
  function polls(){
    const stats=Object.entries(window.apexPanelPolls||{});
    if(!stats.length)return '';
    return table('Dashboard file requests since this tab opened · delivery only',
      ['Panel','Received','Requests','Delivery','Last attempt','Last file time','Status','Render errors'],
      stats.map(([k,v])=>[pollNames[k]||k.replaceAll("_"," "),v.received,v.tries,pct(100*v.received/v.tries),clock(v.last),clock(v.stamp),v.status,v.errors]))+
      note('Delivery is separate from market freshness. Trade-only panels can be inactive while flat. The agreement file changes on events.');
  }
  function activity(s){
    const rows=s.conductor?.parallel||[];
    if(!Array.isArray(rows)||!rows.length)return '';
    const counts=(r,keys)=>[r?.book,...keys.map(k=>r?.activity?(r.activity[k]??0):null)];
    return table('Entry events since start · readings and decisions are distinct',
      ['Account','Model reads','Eligible','Declined','Eligible fallback','Protected override','Blocked upstream','Displaced'],
      rows.map(r=>counts(r,['entry_model','entry_eligible','entry_declined','entry_eligible_fallback','entry_protected_override','entry_blocked','entry_displaced'])))+
      table('Exit events since start · only a recorded fill is a pressure exit',
      ['Account','Plan owned','Opposing turn','Armed','Filled','Expired','Superseded'],
      rows.map(r=>counts(r,['plan_owned','opposing_turn','pressure_armed','pressure_filled','pressure_expired','pressure_superseded'])))+
      note('Displaced proposals are not evaluated. A model reading alone does not establish a changed entry or a profit.');
  }
  function Health(d,f,s){
    if(!d)return note('Observer history unavailable. Showing file delivery and independently published account activity.')+polls()+activity(s);
    const c=d.counts,span=c.expected??c.last-c.first+1,h=f.pack.health,o=d.observer,sys=s.conductor?.inputs;
    const active=Object.entries(sys?.activity||{}).map(([event,count])=>[event,count]);
    const n=d.market.stocks.filter(r=>ok(r.px)).length;
    const series=[['Flat ATM CE',c.byReference?.CE],['Flat ATM PE',c.byReference?.PE],
      ['All held observations',c.byReference?.held],['This fill',c.fill]];
    for(const episode of (c.flatStrikes||[]).slice(-12).reverse()){
      for(const rr of ['CE','PE'])
        series.push(['Flat '+episode.strike+' '+rr+' from '+clock(episode.start),episode[rr]]);
    }
    const wanted=d.desiredKeys||[];
    return polls()+note('Observer since '+clock(c.first)+' IST · '+span+' expected session seconds through '+clock(f.pack.at)+'. CE and PE share flat seconds. A partial input counts as available. Grade requires 75/100 and full-size flow.')+
      table('Session clock · flat ATM call and held observations',['Measure','Seconds','Share'],
        [['Sampled',c.n],['Invalid',c.paused],['All six present',c.complete],['Full-size top bid & flow',c.depth],['Qualified score',c.full],
         ['Missing seconds',Math.max(0,span-c.n)]].map(([k,v])=>[k,v,ratio(v,span)]))+
      table('Availability by reference · rolling ATM above the latest 12 strike intervals. A fill and a flat reading can share one second.',
        ['Series','Expected','Sampled','Invalid','All six','Qualified',...names],
        series.map(([k,r])=>[k,r?.expected,r?.n,r?.paused,r?.complete,ratio(r?.full,r?.expected),
          ...names.map((_,i)=>ratio(r?.factors?.[i],r?.expected))]))+
      note('Observer launches '+h.starts+' · skipped publications '+h.skipped+' · observer errors '+h.failures+' · journal '+
        (h.bytes===null?'size unknown · detail log write failed':fmt(h.bytes/1048576,1)+' / 192 MiB')+
        '. Publication gaps measure observer sampling only. They cannot count lost broker ticks.')+
      note('Cash stream · '+(o.status||'No status')+' · '+n+'/50 recent · '+(o.attempts??'—')+' connections attempted · largest interval '+fmt(o.delay)+'s · last report '+clock(o.made)+' IST · '+d.route+' anchors.')+
      (o.stats?table('Candle checks',['Status','Count'],Object.entries(o.stats)):'')+
      note('Eight premiums with depth · '+wanted.filter(k=>d.books.some(b=>b.k===k)).length+'/8 · futures '+
        (d.books.some(b=>b.k==='NIFTY|FUT')?'present':'missing')+'. Missing · '+
        (wanted.length?wanted.filter(k=>!d.books.some(b=>b.k===k)).map(leg).join(', ')||'none':'desired roles unavailable'))+
      note('Primary recorder '+(s.health?.rec_state===1?'running':s.health?.rec_state===-1?'stopped':'unverified')+
        ' · backlog '+fmt(s.health?.rec_backlog,0)+' · dropped '+fmt(s.health?.rec_dropped,0)+
        ' · packet errors '+fmt(s.health?.packet_errors,0)+'. These counters cannot measure packets never delivered upstream.')+
      note('Turn book '+(sys?.turn_busy?'occupied for '+fmt(sys.turn_held_s,0)+'s':sys?.turn_busy===false?'flat':'unknown')+
        ' · entry path history '+fmt(sys?.history_s,0)+' / '+fmt(sys?.required_s,0)+'s · engine step '+fmt(s.loop_ms)+' ms.')+
      (active.length?table('Conductor events since start',['Event','Count'],active):note('No conductor event counters received.'))+activity(s);
  }
  function Watch(d){
    const keys=d.desiredKeys||[];
    return (d.pivots.length?table('Nearest prominent option swings · ranked by prominence and proximity',['Contract','Swing','Confirmed','Anchor','Gap','Break'],
      d.pivots.map(p=>[leg(p.k),p.t+' '+p.kind,p.known,fmt(p.level),signed(p.gap),p.broke?'Yes':'No'])):note('Waiting for a confirmed premium pivot.'))+
      (d.common.length?d.common.map(p=>table('From futures '+p.kind+' at '+p.start+' · confirmed '+p.known,['Contract','Common-time AVWAP'],
        keys.map(k=>[leg(k),ok(p.lines[k])?fmt(p.lines[k]):'Missing matched endpoint']))).join(''):
        note('Common-time AVWAP awaits a confirmed futures pivot and matching option history.'));
  }
  const panels={Room,Zones,Breadth,Queue,Risk,Health,Watch};
  // docs/194: the folds keep their places and their last picture, however long the wait, while the day, the expiry and the
  // trade are the same. The time of the snapshot stands above them and in every body. One slow or refused answer of the
  // observer turns several publications away (25 Dec, busy laptop: 2 to 57 s), so up to CALM seconds nothing on the page changes;
  // then the one label says OLD or PAUSED with the time. Another trade empties them at once, except the two that do not
  // depend on a trade. This is the drawing only: what the total may read is decided in choose() and insights.js.
  const CALM=10, MARKET=['Breadth','Risk'], day=s=>JSON.stringify([s?.now?.slice(0,10),s?.w0]);
  const owner=s=>JSON.stringify([day(s),s?.pos?[s.pos.key,s.pos.t_in]:null]);
  let kept=null, who=null, now=null, reason='', late='', timer=0;      // kept: the newest snapshot. who: the trade on the page
  const mine=id=>!!kept&&!!who&&(MARKET.includes(id)?kept.day===who.day:kept.id===who.id);
  const extra=el('Notes')||(()=>{                                       // the sentences, last so that opening it moves nothing
    try{const e=document.createElement('details');e.id='sessionNotes';e.innerHTML='<summary>Warnings and notes<span></span></summary><div></div>';host.append(e);return e;}
    catch{return null;}
  })();
  function detail(id){
    const e=el(id);if(!e)return;
    const watch=id==='Watch',body=watch?e:e.lastElementChild,from=mine(id)?kept.from:id==='Health'?now:null;
    if(!from){fill(body,note(reason));return;}
    if(!(watch?e.parentElement.open:e.open))return;
    const [s,f]=from;
    try{fill(body,(f.pack?note('Snapshot of '+clock(f.pack.at)+' IST'+(late?' · '+late:'')):'')+panels[id](f.pack?.analysis,f,s));}
    catch{fill(body,note('Detail unavailable for this snapshot.'));}
  }
  for(const id of Object.keys(panels)){
    const e=el(id);
    (id==='Watch'?e?.parentElement:e)?.addEventListener('toggle',()=>detail(id));
  }
  function draw(state,why,word){
    host.hidden=false;
    for(const id of Object.keys(panels)){const e=el(id);if(e?.hidden)e.hidden=false;detail(id);}
    const from=mine('Room')?kept.from:null,r=remarks(from),label=extra?.querySelector?.('summary span');
    fill(el('Pulse'),pulse(from,why));
    fill(extra?.lastElementChild,r.html||note(why||'Nothing yet.'));fill(label,r.n?r.n+(r.n===1?' warning':' warnings'):'');
    window.PanelState?.set(host,state,{id:who.id,at:from?kept.at:undefined,max:Infinity,why,word});
  }
  function rest(state,why,s){
    clearTimeout(timer);
    who={id:owner(s),day:day(s)};reason=why;
    const over=state==='none'||state==='failed';
    if(over)kept=null;
    const left=mine('Room')?CALM-(performance.now()-kept.born)/1000:0;
    if(left>0){timer=setTimeout(()=>rest(state,why,s),left*1000+20);timer?.unref?.();return;}
    now=s?[s,{}]:null;late=state==='paused'?'paused since':'no usable reading since';      // the reason is the label's tooltip
    draw(state,why,s?.phase==='CLOSED'||s?.feed==='DONE'?'session closed':undefined);
  }
  function clear(state='waiting',why='Waiting for the next reading.',s=null){rest(state,why,s);}
  function paint(s,f){
    try{
      if(s.mode!=='live'){rest('none','Live sessions only.',s);return;}
      if(!f.pack||!mayUseObserver(s)){
        rest('old',s.pos?.mark_stale?'The held option has no fresh price.':fail?'No usable reading since.':'Waiting for a snapshot of '+(s.pos?'this trade.':'this minute.'),s);
        return;
      }
      const id=owner(s),p=kept?.from[1];
      if(!late && kept?.id===id && who?.id===id && p.pack===f.pack && p.sessionStamp===f.sessionStamp &&
         p.current.at===f.current.at && p.current.side===f.current.side && p.current.strike===f.current.strike)return;
      clearTimeout(timer);
      who={id,day:day(s)};late='';now=[s,f];
      kept={...who,at:f.pack.at,born:performance.now()-1000*Math.max(0,s.published_s-f.pack.at),from:now};
      draw('live','');
    }catch{rest('failed','This panel could not be drawn.',s);}
  }
  try{rest('waiting','Waiting for the first snapshot.',null);}catch{ /* the first paint draws it */ }
  function backupCharts(s) {
    const p=saved,a=p?.chartInput,t=s.published_s;
    if(fail || !a || p.build!=='171.1' || s.mode!=='live' || s.feed!=='LIVE' ||
       s.blackout?.on || s.conductor?.inputs?.paused || p.analysis?.paused ||
       !ok(t) || !same(s,p) || !ok(a.made) || a.made<=0 || a.made>p.at ||
       t-a.made>3.5 || t-p.at>2.2 || a.expiry!==s.w0 || a.day!==p.day ||
       !Number.isSafeInteger(a.generation) || a.generation!==s.reconnects ||
       !Number.isSafeInteger(a.gaps) || a.gaps!==s.blackout?.gaps_today ||
       !a.marks || !a.options || !a.future)return null;
    return {day:p.day,made:a.made,anchors:a,stream:'backup'};
  }
  function dayExtremes(s){
    const x=saved?.extremes;
    return x && same(s,saved) && x.last<=saved.at ? x : null;
  }
  function dayHistory(s){
    const x=saved?.srHistory;
    return x && same(s,saved) && x.last<=saved.at ? x : null;
  }
  function dayInterrupted(s){
    const h=saved?.health;
    return !!(h && same(s,saved) && (h.skipped>0 || h.gaps>0 || h.ageRejected>0 || h.restoreFailures>0));
  }
  function paper(s,x,ranking){
    // An older raw book had no ranking field. Never substitute it for the weighted one.
    return x?.v===1 && (x.ranking===ranking || ranking==='raw' && x.ranking===undefined) &&
      same(s,saved) && x.day===saved.day && x.at===saved.at ? x : null;
  }
  const dayPaper=s=>paper(s,saved?.srPaper,'raw');
  const dayPaperWeighted=s=>paper(s,saved?.srPaperWeighted,'weighted');
  const dayPaperCoverage=s=>saved?.srObserver && same(s,saved) && saved.srObserver.lastAt===saved.at ? saved.srObserver : null;
  const dayLevelBooks=s=>{
    if(!saved || !same(s,saved))return null;
    const pick=k=>{const x=saved[k];return x?.v===1 && x.book===k && x.day===saved.day && x.at===saved.at ? x : null;};
    return {srLevel:pick('srLevel'),srAgree:pick('srAgree'),srTrap:pick('srTrap')};
  };
  function dayPremium(s){
    if(!saved||!same(s,saved)||saved.premium?.day!==saved.day||saved.premium.at!==saved.at)return null;
    const o=saved.opportunity;
    const forward=o?.day===saved.day&&(o.at===saved.at||o.at<saved.at&&(o.ended||o.disabled))?o:null;
    const z=saved.studies;
    const studies=z?.day===saved.day&&(z.at===saved.at||z.at<saved.at&&(z.ended||z.disabled))?z:null;
    return {...saved.premium,forward,studies,expansion:paper(s,saved.labExpansion,'expansion'),
      continuation:paper(s,saved.labContinuation,'continuation'),protection:paper(s,saved.labProtection,'protection')};
  }
  window.SessionPanel={load,choose,paint,clear,backupCharts,dayExtremes,dayHistory,dayInterrupted,dayPaper,dayPaperWeighted,dayPaperCoverage,dayLevelBooks,dayPremium};
})();
