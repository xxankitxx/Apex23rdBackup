// Visible outside the collapsible LIVE area. The normal page clock drives this
// log. No polling, extra sockets, screenshots or trading payloads.
(() => {
  'use strict';
  const build='171.1', $=id=>document.getElementById(id), status=$('proofStatus');
  if(!status)return;
  const finite=Number.isFinite, key='apex.visible.v1', savedLimit=32;
  const labels=['AVWAP','Nifty 50','Queue','OI','Levels','Wing IV'];
  const cardTitles=['AVWAP','Nifty 50','Queue change','Open interest','Support & resistance','Seller pressure · wing IV proxy'];
  const names=['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'];
  const clock=t=>finite(t)&&t>0&&t<1e11?new Date((t+19800)*1000).toISOString().slice(11,19):'—';
  const frac=(a,b)=>b?a+'/'+b:'untested';
  let current=null,gateway='',observer=null,runtime="",issue='',epoch='',lastWrite=0,lastSample=-1;
  let wrongSince=0;
  let pending=false,previous='',fallback=false,records=new Map();
  const receipts=new WeakMap();
  function safe(fn){
    return (...args)=>{try{return fn(...args);}catch{
      status.textContent='Dashboard diagnostics failed · check score and account panels independently.';
    }};
  }
  // docs/194 row 16: the tab's own memory ends with the tab. The day's counts are also kept in the browser, with those
  // of the day before, so the fold still shows them the next morning. `standing`: the word on the card and since when.
  const dayKey='apex.visible.days.v1', whole=x=>Array.isArray(x)&&typeof x[0]==='string'&&Array.isArray(x[1]);
  const sound=x=>Array.isArray(x) && typeof x[0]==='string' && x[1]?.fullBoxCheck===true && Array.isArray(x[1].firstNumber) && x[1].firstNumber.length===6 && !!x[1].flags;
  let before=null, standing=null;
  function flush(){
    if(!epoch)return;
    const today=[epoch,[...records]];
    try{sessionStorage.setItem(key,JSON.stringify(today));lastWrite=Date.now();}
    catch{fallback=true;}
    try{localStorage.setItem(dayKey,JSON.stringify({today,before}));}catch{ /* this tab only, as before */ }
  }
  function day(d){
    if(epoch===d)return;
    epoch=d; records.clear();buckets.clear();previousView=null;before=null;
    let rows=null;
    try{
      const [date,saved]=JSON.parse(sessionStorage.getItem(key)||'[]');
      if(date===epoch && Array.isArray(saved))rows=saved;
    }catch{fallback=true;}
    try{
      const kept=JSON.parse(localStorage.getItem(dayKey)||'null'), older=x=>whole(x)&&x[0]<epoch?[x[0],x[1].filter(sound).slice(-savedLimit)]:null;
      if(whole(kept?.today) && kept.today[0]===epoch)rows??=kept.today[1];
      before=older(kept?.today)||older(kept?.before);
    }catch{ /* nothing kept */ }
    if(rows) for(const x of rows.slice(-savedLimit)) if(sound(x))records.set(x[0],x[1]);
  }
  function modules(){
    const requirements=[['app.js',window.ApexPeers],['insights.js',window.ApexInsights],
      ['held.js',window.showHeldEvidence],['insight-model.js',window.ApexEvidence],
      ['insight-levels.js',window.ApexLevels],['insight-extremes.js',window.ApexExtremes],['insight-stocks.js',window.ApexStocks],
      ['insight-flows.js',window.ApexFlows],['panel-state.js',window.PanelState],['session-panel.js',window.SessionPanel],['panels.js',window.syncTradePanels]];
    const missing=requirements.filter(([,v])=>!v).map(([n])=>n);
    for(const name of ['style','panel-state','insights','twins','session-panel']){
      const sheet=document.querySelector('link[href="/static/'+name+'.css"]');
      if(!sheet?.sheet||sheet.disabled)missing.push(name+'.css');
    }
    return missing;
  }
  function report(s,frame,reason='',original=false){
    if(!s?.now)return;
    const p=s.pos,a=frame?.current,t=s.published_s;
    const dayKey=s.now.slice(0,10);
    day(dayKey);
    const word1=x=>x==='CE'?'CALL':x==='PE'?'PUT':'', label=p?'Held '+p.strike+' '+word1(p.rr)+' · '+clock(p.t_in):'Flat '+(a?.strike||s.atm||'—')+' '+word1(a?.side);
    const id=JSON.stringify([s.mode,s.champion,s.conductor?.policy,s.w0,p?.key,p?.t_in,p?.trigger_t,p?.src,p?'':a?.side,p?'':a?.strike]);
    const changed=current?.id!==id||current.day!==dayKey;
    const newFrame=changed||current?.t!==t;
    const rows=a?.rows||[], mask=rows.map(r=>finite(r.quality)&&r.quality>0&&finite(r.value)?1:0).join('');
    // A pause can preserve the last flat/pending record. It cannot confirm
    // a current account state. Local scorer failures are independent.
    const blocked=s.mode==='live'&&(s.feed!=='LIVE'||!!s.blackout?.on||!!s.conductor?.inputs?.paused||
      !!p?.unresolved||!!p?.adjustment||!!p?.stale||s.health?.lag_s>5||!finite(t)||t<=0);
    const roster=blocked?null:window.ApexPeers?.flatStatus?.(s);
    const state=[reason,original,blocked,mask,a?.grade,$('peerBooks')?.dataset.state,roster?.status].join('|');
    const receipt=newFrame ? (receipts.get(s)??Date.now()/1000) : current.receipt;
    const age=newFrame ? (finite(s.gateway_time_s)?Math.max(0,s.gateway_time_s-t):0):current.age;
    const firstProblem=rows.filter(r=>!r.quality).map(r=>r.label+' · '+String(r.reason||r.detail||'waiting').slice(0,94));
    const source=frame?.sessionStamp?'Observer':'Tab';
    const end=Date.parse(dayKey+'T'+(s.expiry_close||s.fo_close||'15:45')+':00+05:30')/1000-1;
    const sig=window.ApexEvidence?.sig, prior=frame?.reviews?.find(r=>r.held)?.entry?.factors;
    const expected=rows.map((r,i)=>({label:r.label,value:sig(r.value),
      // held.js writes words for this one row (docs/187 item 8): expect the same words, or every quiet second is a false alarm
      points:r.id==='sellers'&&!r.quality?'no data':r.id==='sellers'&&typeof r.value==='number'&&Math.abs(r.value)<.005?window.heldSellerWord?.(r)||'quiet':sig(r.quality?r.points:null),prior:sig(prior?.[i])}));
    const word=window.ApexEvidence?.gradeWord||(g=>g);
    // Mirrors insights.js exactly: a thin covered budget is stated in words, with no headline number.
    const thin=finite(window.ApexEvidence?.THIN)?window.ApexEvidence.THIN:25;
    const headline=!a?'':a.score!=null?a.grade:a.coverage>=thin?'Points so far · no score yet':
      a.coverage>0?'Too little evidence · '+sig(a.net)+' on '+(finite(a.coverage)?Number(a.coverage.toFixed(1)):'—')+' of 100 points':'Awaiting inputs';
    const amount=!a||!a.coverage?'':a.score!=null?sig(a.score):a.coverage>=thin?sig(a.net):'';
    const contract=a?(a.strike??'—')+' '+(a.side==='CE'?'CALL':a.side==='PE'?'PUT':'—')+' · '+(p?.mark_stale?'Held · stale mark':p?'Held':'Estimate')+' · '+(a.qty??'—')+' units':'';
    current={expected,headline,amount,contract,publication:s,end,id,label,day:dayKey,mode:s.mode,receipt,age,t,clock:s.now.slice(11),holding:!!p,
      blocked,activity:s.conductor?.inputs?.activity,roster,
      closed:s.feed==='DONE'||s.phase==='CLOSED',reason,original,mask,source,state,
      computed:rows.length===6&&a.at===t&&(!p||a.strike===p.strike&&a.side===p.rr&&a.qty===p.qty),
      qualified:finite(a?.score)&&!p?.mark_stale,
      reviewed:!!frame?.reviews?.some(x=>x.held&&x.entry),
      // K4-5: why the six rows give no score, in plain words. It read "Coverage 42.00/75", "Need fresh queue pair".
      missing:firstProblem,gate:!a?'':a.score!=null?'six rows: '+word(a.grade):
        p?.mark_stale?'six rows: no score, the held price is old':a.holdReason?'six rows: no score, the held trade is not verified':
        a.coverage<75?'six rows: no score yet, '+(a.coverage>=74.995?'just under 75':Math.floor(a.coverage*10)/10)+' of the 75 points needed':
        !a.flowReady?'six rows: no score yet, waiting for order changes':!a.essential?'six rows: no score yet, too few bids for the whole quantity':'six rows: no score yet'};
    const force=changed||state!==previous;
    previous=state;
    if(force || lastSample!==Math.floor(Date.now()/1000))schedule();
  }
  function schedule(){
    if(pending)return;
    if(document.hidden){sample();return;}
    // Measuring all boxes in the price paint forced synchronous layout.
    // Let the frame present before auditing it. A visibility transition
    // supersedes a pending sample and must not get counted twice.
    const ticket=pending={};
    requestAnimationFrame(()=>{
      if(pending!==ticket)return;
      const check=()=>{if(pending===ticket)sample();};
      if(current?.holding && window.setTimeout)window.setTimeout(check,0);
      else check();
    });
  }
  function shown(n){
    if(!n || n.closest('[hidden]'))return false;
    if(n.checkVisibility)return n.checkVisibility({visibilityProperty:true,opacityProperty:true});
    return n.getClientRects().length>0;
  }
  // A one-pixel intersection with a container cannot verify its children.
  // Check all relevant text boxes together, once at the existing DOM sample.
  function visibleArea(){
    const bar=document.querySelector('header.bar')?.getBoundingClientRect?.();
    const top=Math.max(0,bar?.bottom||0),width=window.innerWidth,height=window.innerHeight;
    return n=>{
      if(!finite(width)||!finite(height)||!n?.getBoundingClientRect)return null;
      const r=n.getBoundingClientRect();
      return r.width>0 && r.height>0 && r.left>=0 && r.right<=width && r.top>=top && r.bottom<=height;
    };
  }
  function observerState(c){
    const o=observer;
    if(!o || !c || o.day!==c.day)return 'Observer waiting';
    if(o.at>c.t)return 'Observer ahead of display · awaiting matching publication';
    const end=c.closed&&finite(c.end)?Math.min(c.t,c.end):c.t;
    const tail=Math.max(0,Math.floor(end)-Math.floor(o.at));
    return 'Observer '+clock(o.at)+' · '+(o.error?'last known · '+o.error:o.paused?'paused':tail>2?'stalled '+tail+'s':'received')+
      ' · '+o.samples+'/'+(o.expected+tail)+' sampled · '+o.invalid+' invalid · '+(o.missing+tail)+
      ' missing through latest market publication'+(tail?' ('+tail+' since snapshot)':'');
  }
  // A correctly rendered row of dashes is a real observation. A missed
  // check or failed paint cannot establish that all six inputs were absent.
  // Finalize only after the second ends. Never combine partial masks to
  // certify a simultaneous six, grade or peer comparison.
  const buckets=new Map();
  let previousView=null;
  function finishSeconds(sec){
    for(const [r,b] of buckets){
      if(b.at>=sec)continue;
      buckets.delete(r);
      const d=r.numeric??={last:-1,checked:0,empty:0,unverified:0,six:0,joint:0,
        per:Array(6).fill(0),blankRun:0,longest:0,unknown:0};
      if(b.at<=d.last)continue;
      d.checked++;
      d.unknown+=b.unknown;
      if(!b.rendered)d.unverified++;
      else if(!b.any)d.empty++;
      if(b.six)d.six++;
      if(b.joint)d.joint++;
      for(let i=0;i<6;i++)if(b.any&(1<<i))d.per[i]++;
      d.blankRun=b.rendered&&!b.any?(b.at===d.last+1?d.blankRun+1:1):0;
      d.longest=Math.max(d.longest,d.blankRun);
      d.last=b.at;
    }
  }
  function markSecond(r,sec,eligible,painted,mask,joint){
    if(!eligible){previousView=null;return;}
    let b=buckets.get(r);
    if(!b){
      // Only bracket intervals across two visible checks of the same
      // reference. A different selection or a hidden tab breaks the link.
      const unknown=previousView===r&&r.numeric?.last>=0?Math.max(0,sec-r.numeric.last-1):0;
      b={at:sec,unknown,rendered:false,any:0,six:false,joint:false};
      if(buckets.size<savedLimit)buckets.set(r,b);
    }
    previousView=r;
    if(!painted || b.at!==sec || !/^[01]{6}$/.test(mask))return;
    b.rendered=true;
    for(let i=0;i<6;i++)if(mask[i]==='1')b.any|=1<<i;
    if(mask==='111111'){
      b.six=true;
      if(joint)b.joint=true;
    }
  }
  function availability(r){
    const d=r.numeric;
    if(!d?.checked)return '  ·  awaiting a completed check second';
    return '\nCompleted expanded-view checks · '+d.checked+'s · six together '+d.six+
      's · all six blank '+d.empty+'s · longest fully blank '+d.longest+
      's · render unverified '+d.unverified+'s · unchecked between samples '+d.unknown+
      's'+(r.held?' · six + grade + peers together in view '+d.joint+'s':'')+
      '\nNumeric in a verified render · '+labels.map((x,i)=>x+' '+frac(d.per[i],d.checked)).join(' / ');
  }
  function guardNote(r){
    const reason=r.failure?.reason, at=r.failure?.at;
    if(!finite(at)||at<=0||at>=1e11||typeof reason!=='string'||!reason.startsWith('Scores paused · data guard · '))return '';
    const label=window.ApexEvidence?.guardCause?.(reason.split(' · ')[2]);
    return label?'\nLast interruption recorded · '+clock(at)+' IST · data guard · '+label:'';
  }
  // Per visible purchase. This counts updates of the actual amount nodes.
  // No measurements of geometry, persistence or extra timers in this path.
  let counterId=null, marks=null;
  function quoteMark(s,bid,delay){
    if(document.hidden||current?.publication!==s||!current.holding||!finite(delay)||delay<0)return;
    if(counterId!==current.id){
      counterId=current.id;
      marks=records.get(counterId)?.cashMarks || {updates:0,full:0,past:0,maxDelay:0,maxAge:0};
    }
    marks.updates++;
    marks.maxDelay=Math.max(marks.maxDelay,Math.ceil(delay));
    if(finite(bid?.rs)){
      marks.full++;
      if(finite(bid.ageMs))marks.maxAge=Math.max(marks.maxAge,Math.ceil(bid.ageMs));
    }else if(bid?.historical)marks.past++;
  }
  function markNote(r){
    const m=r.cashMarks;
    return m?.updates?'\nLIVE price updates in this tab · '+m.updates+' · full bids '+m.full+
      ' · dated bids '+m.past+' · price only '+(m.updates-m.full-m.past)+
      ' · maximum gateway sample to page update '+m.maxDelay+' ms · oldest live bid input '+(m.full?m.maxAge+' ms':'unknown')+
      '. Includes browser delivery and writing the number. Excludes screen refresh.':'';
  }
  function describe(r){
    return r.label+'  ·  first render check '+clock(r.firstCheck)+'  ·  first qualified check '+clock(r.gradeCheck)+
      '  ·  rendered '+frac(r.visible,r.eligible)+'  ·  all values in viewport '+frac(r.viewport,r.visible)+'  ·  six numeric '+frac(r.complete,r.eligible)+
      '  ·  qualified '+frac(r.qualified,r.eligible)+(r.held?
        '  ·  held cells '+frac(r.heldCells||0,r.peerEligible)+'  ·  complete peers '+frac(r.peers,r.peerEligible)+'  ·  first peer check '+clock(r.peerCheck)+'  ·  pre-trigger '+(r.matched?'captured':'unverified'):'')+
      (r.held?'  ·  complete peers in viewport '+frac(r.peerView||0,r.peerEligible)+
        '  ·  six + grade + peers in viewport '+frac(r.allView||0,r.peerEligible):'')+
      '  ·  longest display gap '+r.longest+'s'+'\nOne call, checked word for word · right on screen '+(r.call||0)+'s · of these no call yet '+(r.noCall||0)+'s · in viewport '+(r.callView||0)+'s · word changed '+(r.words||0)+' time'+(r.words===1?'':'s')+(r.dwell!=null?' · shortest '+r.dwell+'s':'')+availability(r)+guardNote(r)+markNote(r);
  }
  const sample=safe(()=>{
    pending=false;
    const now=Date.now()/1000,sec=Math.floor(now),c=current;
    lastSample=sec;
    finishSeconds(sec);
    if(!c||c.closed||c.mode!=='live')previousView=null;
    const missing=modules(),focus=!document.hidden;
    // The live card stands outside every fold: it is checked whether the scores below are open, folded or put away.
    const live=$('liveCard'), tucked=n=>!!n?.closest?.('details:not([open])');
    const original=!live&&(c?.original||$('liveEvidence')?.hidden);
    const collapsed=!live&&!$('marketEvidence')?.open;
    const hidden=original||collapsed;
    const reason=!focus?'tab hidden':original?'original view':collapsed?'scores collapsed':'';
    const age=c&&finite(c.t)?Math.max(0,c.age+now-c.receipt):null;
    const expired=c?.mode==='live'&&!c.closed&&(age===null||age>4.5||!!issue||!!c.blocked);
    const problem=missing.length?'Missing '+missing.join(', '):issue||c?.reason||
      (expired?'Publication stale':gateway&&gateway!==build?'Build mismatch · gateway '+gateway:'');
    // K4-6: with the live card in the page `hidden` is never true, so this button never came. It comes while the six rows
    // are put away ("Use original view" in the Panels list), and brings them back.
    const link=$('recoverScores');
    link.hidden=!(c&&(hidden||c.original)&&window.ApexInsights);
    const main=$('liveProof');
    const lines=['Dashboard '+build+' · gateway '+(gateway||'unverified')+' · observer '+(runtime||'unverified')+' · '+(missing.length?'Missing '+missing.join(', '):'Required modules loaded')];
    const obs=observerState(c);
    lines.push(obs);
    let health=problem||reason||(!c?'Waiting for market updates':c.gate);
    if(!c){
      status.textContent=health;main.dataset.warning=String(!!problem);
      $('proofBody').textContent=lines.join('\n');return;
    }
    const peer=$('peerBooks'), cards=names.map(id=>$(id)?.querySelector('summary b'));
    const titles=names.map(id=>$(id)?.querySelector('summary span'));
    const readout=$('insReadout')?.querySelector('.ins-metrics > div');
    const measure=readout?.querySelector('b'),grade=readout?.querySelector('strong'),contract=readout?.querySelector('small');
    const inDom=c.computed && cards.every((n,i)=>n?.textContent.trim()===c.expected[i].value) &&
      titles.every((n,i)=>n?.textContent.trim()===cardTitles[i]) &&
      grade?.textContent.trim()===c.headline && contract?.textContent.trim()===c.contract &&
      (c.amount ? measure?.textContent.trim()===c.amount : !measure);
    const scoreParts=[readout,contract,grade,...(c.amount?[measure]:[]),...titles,...cards];
    // 23 Dec (docs/187 item 6): with the six rows folded away, the one total and its
    // call are what must be on screen. An open fold is checked row by row as before.
    const call=live, folded=$('insDetails')?.open===false||!!live&&(!$('marketEvidence')?.open||tucked($('marketEvidence'))||!!$('liveEvidence')?.hidden);
    // Right words, right number, right contract, each part visible. A badge alone proves nothing.
    const part=q=>call?.querySelector?.(q), txt=n=>n?.textContent?.trim()??'';
    // With the card: the page's own view() says what must stand there (insights.js), marked by three data-live names.
    let v=null; try{ v=live?window.ApexInsights?.view?.():null; }catch{ /* no view: nothing can be verified */ }
    const mine=v&&v.held===c.holding&&(!c.holding||v.key!==null&&v.strike===c.publication.pos.strike&&v.side===c.publication.pos.rr);
    // The card says what its number is: now, before (an earlier total, dated there: at the sale, or this trade's own last
    // one) or none. Before and none are not compared, unless the held trade has a current score: then it must be on show.
    const says=part('.lc')?.getAttribute?.('data-shows')||'', due=mine&&c.holding&&v.state==='live'&&finite(v.total);
    const earlier=says==='before'&&!due&&shown(call);
    // Only an explicit, visible flat-card wait can be healthy. A missing number for a trade is still a fault.
    const wait=part('.lc')?.dataset?.waiting;
    const planned=folded && !c.holding && !c.closed && !expired && !problem && says==='none' && shown(call) &&
      (wait==='open' && c.publication.now?.slice(11,16)<'09:15' ||
       wait==='answers' && mine && (v.state==='waiting' || v.state==='live' && v.answered<(window.ApexEvidence?.CALL?.min??3)));
    const want=!mine||!due&&(says==='before'||says==='none')?null:{none:v.answered<(window.ApexEvidence?.CALL?.min??3),badge:v.word,value:v.shown,
      count:v.answered+' of '+v.possible,leg:v.strike+' '+(v.side==='CE'?'CALL':'PUT')};
    const callParts=['[data-live="word"]','[data-live="total"]','[data-live="leg"]'].map(part);
    // docs/194 row 179: the heading must carry the complete name of the book that holds the trade (book-names.js).
    const src=c.holding?c.publication.pos.src||c.publication.conductor?.src:null, head=part('.lc-name');
    let book=null; try{book=src&&head?window.ApexBooks?.name?.(src)??null:null;}catch{ /* no table of names: not compared */ }
    const nameRight=!book||txt(head)===book;
    const callRight=!!want && nameRight && txt(callParts[0])===want.badge && txt(callParts[1])===want.value && txt(callParts[2]).toUpperCase().includes(want.leg);
    // The card is drawn a moment after the view changes: only a difference that lasts is a wrong card.
    if(nameRight&&(callRight||!want)||!shown(call))wrongSince=0;else wrongSince=wrongSince||now;
    const wrong=wrongSince>0&&now-wrongSince>=1.5;
    const callShown=folded && c.computed && shown(call) && callRight && callParts.every(n=>shown(n)||live&&n===callParts[0]&&want.badge==='');
    const painted=focus&&!hidden&&!expired&&(folded?callShown:inDom&&scoreParts.every(shown));
    const cells=c.holding?[...$('heldcard').querySelectorAll(':scope > div > b')]:[];
    const heldShown=!c.holding || !!live&&tucked($('heldcard')) || !expired && c.computed && shown($('heldcard')) && cells.length===6 &&
      cells.every((n,i)=>{
        const label=n.parentElement.querySelector('small'),prior=n.parentElement.querySelector('span');
        return shown(n)&&shown(label)&&shown(prior)&&n.textContent===c.expected[i].points&&
          label.textContent===c.expected[i].label&&prior.textContent===c.expected[i].prior;
      });
    const peers=peer?.dataset.state||'inactive';
    const peerFolded=!!live&&tucked(peer);
    const peerParts=peers==='complete'?[...peer.querySelectorAll('small,strong,span')]:[];
    const peerShown=focus&&!original&&!expired&&shown(peer) && (peers!=='complete' ||
      window.ApexPeers?.matches?.(c.publication)===true && peerParts.length>0 && peerParts.every(shown));
    const inside=focus&&(painted||peerShown)?visibleArea():()=>null;
    const onScreen=painted && (folded?callParts.every(n=>inside(n)===true):scoreParts.every(n=>inside(n)===true));
    const peerOnScreen=peerShown && inside(peer)===true && peerParts.every(n=>inside(n)===true);
    const statusText=!focus?'tab hidden':wrong?(nameRight?'WRONG CALL ON SCREEN':'WRONG BOOK NAME ON SCREEN'):reason||(!painted?planned?(wait==='open'?'market not open yet':'waiting for the first answers'):earlier?(c.holding?'earlier score shown, dated':'last trade on the card'):'waiting for score display':
      !heldShown?'held changes unavailable':onScreen===false?'scores below or above viewport':
      folded?(want.none?'no call yet · '+want.count+' readings':'total and call shown')+' · six rows folded':'score rows rendered');
    if(!problem&&focus&&!hidden&&(wrong||!painted||!heldShown))health=statusText;
    // K4-5: "Peers complete" in plain words. The states are the strip's own (app.js): complete, partial, paused, unavailable, inactive.
    const booksWord={complete:'other books compared',partial:'other books partly compared',paused:'other books: comparison paused'};
    const peerStatus=c.closed?'Session ended':expired?'other books not checked now':
      c.holding?(peerFolded||peerShown)&&booksWord[peers]||'other books not compared':c.roster?.status||'Flat · no other books to compare';
    if(!expired&&!c.closed&&!c.holding&&c.roster)lines.push(c.roster.detail);
    const staleObserver=observer?.day===c.day&&finite(observer.at)&&c.t-observer.at>4.5;   // it writes about every 2 s: one late write is not a fault
    const observation=observer?.error||(!observer||observer.day!==c.day?'Observer waiting':
      observer.at>c.t?'Observer ahead':staleObserver?'Observer stale':observer.paused?'Observer paused':'');
    status.textContent=[c.clock+' IST','data '+(age===null?'age not known':age.toFixed(1)+' s old'),
      health,peerStatus,observation].filter(Boolean).join(' · ');
    main.dataset.warning=String(!!problem||wrong||!!observation||(!hidden&&!painted&&!earlier&&!planned)||c.holding&&(!peerShown&&!peerFolded||peers!=='complete'));
    lines.push((expired?'Last report · ':'')+c.label+' · '+statusText+' · '+(inDom?'text verified':folded?'six rows folded, not drawn':'text unavailable')+
      ' · scores in viewport '+String(onScreen)+' · peers in viewport '+String(peerOnScreen));
    lines.push('Source '+clock(c.t)+' · six rows read by the '+(c.source==='Observer'?'observer':'tab')+' · tab receipt '+clock(c.receipt)+' · render check '+clock(now)+' IST');
    // docs/183 V-01. The newer parts of the reading, counted from the page
    // itself: drawn, visible and inside the viewport are three separate
    // facts. A report only. It changes no status and no warning.
    try{
      const box=$('insReadout'),all=(root,q)=>root?.querySelectorAll?[...root.querySelectorAll(q)]:[];
      const seen=list=>list.filter(shown).length, within=list=>focus?list.filter(n=>inside(n)===true).length:0;
      const dial=all(box,'.ins-dials > span'),para=all(box,'p'),facts=all(document,'.ins-facts table'),
        stages=all($('insHistory'),'.ins-stages span');
      const part=(label,list)=>label+' '+list.length+' drawn / '+seen(list)+' visible / '+within(list)+' in viewport';
      lines.push([part('Three badges',dial),part('Paragraph lines',para),part('Detail tables',facts),
        part('Trade-stage readings',stages)].join(' · '));
    }catch{lines.push('Badges, paragraph, detail tables and trade stages · not measurable in this view');}
    const n=c.activity;
    if(n && !issue && !expired)lines.push('Since launch · Entry '+(n.entry_eligible||0)+' eligible / '+(n.entry_declined||0)+
      ' declined · '+(n.entry_eligible_fallback||0)+' eligible fallback · Plan '+(n.plan_owned||0)+
      ' assigned · Pressure '+(n.opposing_turn||0)+' signals / '+(n.pressure_filled||0)+' fills');
    if(c.missing.length)lines.push('Waiting on '+c.missing.join(' / '));
    if(c.mode==='live' && finite(c.t) && !c.closed){
      const r=records.get(c.id)||{label:c.label,held:c.holding,fullBoxCheck:true,flags:{},firstNumber:Array(6).fill(null),
        eligible:0,visible:0,qualified:0,complete:0,peerEligible:0,peers:0,longest:0,viewport:0};
      if(c.holding && counterId===c.id)r.cashMarks=marks;
      const eligible=focus&&!hidden;
      // Folded rows are worked out, not seen: they never count as six numbers on screen.
      markSecond(r,sec,eligible&&!folded,painted,c.mask,
        c.holding&&c.qualified&&onScreen&&peerOnScreen&&peers==='complete');
      if(eligible && r.slot!==sec){r.slot=sec;r.eligible++;}
      if(c.holding&&focus&&!original&&r.peerSlot!==sec){r.peerSlot=sec;r.peerEligible++;}
      if(c.holding&&focus&&!original&&heldShown&&r.cellSlot!==sec){r.cellSlot=sec;r.heldCells=(r.heldCells||0)+1;}
      if(painted){
        r.firstShown??=c.t;r.firstCheck??=now;
        if(r.paint!==sec){r.paint=sec;r.visible++;}
        if(onScreen===true&&r.view!==sec){r.view=sec;r.viewport++;}
        if(folded){
          if(r.callAt!==sec){r.callAt=sec;r.call=(r.call||0)+1;if(want.none)r.noCall=(r.noCall||0)+1;if(onScreen===true)r.callView=(r.callView||0)+1;}
        }else{
        c.mask.split('').forEach((v,i)=>{if(v==='1')r.firstNumber[i]??=now;});
        if(c.mask==='111111'&&r.all!==sec){r.all=sec;r.complete++;}
        if(c.qualified&&r.grade!==sec){r.grade=sec;r.qualified++;r.firstGrade??=c.t;r.gradeCheck??=now;}
        }
        if(r.gap!=null)r.recovered=c.t;
      }
      if(eligible&&!painted&&!planned){r.gap??=sec;r.longest=Math.max(r.longest,sec-r.gap+1);}
      else r.gap=null;
      // docs/194 rows 45 and 160: how long a word stood on the card before the next one, the shortest for this trade.
      // Looked at about once a second, and only while it stayed in sight: a word out of sight is not measured across the gap.
      const said=focus&&shown(call)&&shown(callParts[0])?txt(callParts[0]):'';
      if(!said||standing?.id!==c.id)standing=said?{id:c.id,word:said,at:now}:null;
      else if(standing.word!==said){
        const stood=Math.round(10*(now-standing.at))/10;
        r.words=(r.words||0)+1;r.dwell=r.dwell==null?stood:Math.min(r.dwell,stood);
        standing={id:c.id,word:said,at:now};
      }
      if(c.holding&&peerShown&&peers==='complete'&&r.group!==sec){
        r.group=sec;r.peers++;r.firstPeers??=c.t;r.peerCheck??=now;
      }
      if(c.holding&&peerOnScreen&&peers==='complete'){
        if(r.peerViewSlot!==sec){r.peerViewSlot=sec;r.peerView=(r.peerView||0)+1;}
        if(!folded&&onScreen&&c.mask==='111111'&&c.qualified&&r.allViewSlot!==sec){
          r.allViewSlot=sec;r.allView=(r.allView||0)+1;
        }
      }
      if(c.reviewed)r.matched=true;
      const state=problem?'failed':reason||(!painted?'not rendered':'rendered');
      if(r.phase!==state){r.phase=state;r.flags[state]=(r.flags[state]||0)+1;}
      r.last={source:c.t,receipt:c.receipt,checked:now,state,mask:c.mask,gate:c.gate};
      if(problem)r.failure={at:c.t,reason:problem.slice(0,100)};
      if(c.missing.length)r.missing=c.missing.slice(0,6);
      const fresh=!records.has(c.id);
      records.set(c.id,r);
      while(records.size>savedLimit)records.delete(records.keys().next().value);
      if(fresh||Date.now()-lastWrite>5000)flush();
      lines.push('First numerical display · '+labels.map((n,i)=>n+' '+clock(r.firstNumber[i])).join(' / '));
      lines.push('Sampled foreground seconds with evidence view expanded. Peer checks also run while scores are collapsed. Viewport checks require the full boxes below the header. A joint pass requires the same sample. This tab retains up to 32 references.'+(fallback?' Storage disabled.':''));
      lines.push(describe(r),...[...records.values()].reverse().filter(x=>x!==r&&x.held).map(describe));
    }
    if(c.closed){
      lines.push('Session closed · final display checks',...[...records.values()].reverse().map(describe));
    }
    if(before?.[1].length)lines.push('The day before · '+before[0],...before[1].map(x=>describe(x[1])).reverse());
    if($('proofDetails').open)$('proofBody').textContent=lines.join('\n');
  });
  window.DashboardHealth={
    report:safe(report),build,quoteMark,
    received:safe(s=>receipts.set(s,Date.now()/1000)),
    tick:safe(message=>{
      if(issue!==message||Math.floor(Date.now()/1000)!==lastSample){issue=message;schedule();}
    }),
    receive:safe((header,p,error,worker)=>{
      const recovering=observer?.error||gateway!==build;
      runtime=String(worker||'unverified').slice(0,28);
      // A timeout has no version evidence. Only a received, different
      // build identifier can justify a mismatch warning.
      gateway=typeof header==='string'?header.trim().slice(0,32):'';
      const c=p?.analysis?.counts;
      if(!error){
        if(!c||!finite(p.at)||p.at<=0||p.at>=1e11||
           ![c.n,c.expected,c.paused].every(n=>Number.isSafeInteger(n)&&n>=0)||
           c.paused>c.n||c.n>c.expected)error='Observer response invalid';
        else observer={day:p.day,at:p.at,paused:p.analysis.paused,samples:c.n,
          expected:c.expected,invalid:c.paused,missing:c.expected-c.n};
      }
      if(error)observer={...observer,error};
      if(error||gateway!==build||recovering)schedule();
    })
  };
  $('recoverScores').addEventListener('click',()=>window.ApexInsights?.show());
  $('proofDetails').addEventListener('toggle',schedule);
  document.addEventListener('visibilitychange',()=>{pending=false;schedule();if(document.hidden)flush();});
  window.addEventListener('pagehide',flush);
  window.addEventListener('DOMContentLoaded',safe(()=>{
    if(typeof IntersectionObserver==='function'){
      const io=new IntersectionObserver(schedule);
      for(const name of ['insFactors','peerBooks','heldcard'])if($(name))io.observe($(name));
    }
    schedule();
  }));
})();
