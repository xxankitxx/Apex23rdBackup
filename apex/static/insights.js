// Live panel extension. The optional breadth poll belongs to panels.js.
(() => {
  'use strict';
  const el=id=>document.getElementById(id), model=window.ApexEvidence;
  const host=el('liveEvidence'), peers=el('peerBooks'), main=el('marketEvidence'), watch=el('insWatch');
  const nav=el('liveJump'), choice=el('insStrike'), review=el('insReview');
  const fold=el('insDetails');
  if (!host || !main || !nav) return;
  let calc=null;
  try {calc=model?.create();} catch { /* comparison can operate independently */ }
  // K4-5: the exchange's CE and PE are CALL and PUT in every text this file prints ("25450PE bid" reads "25450 PUT bid").
  const plain=x=>String(x??'').replace(/(\d)(?=(?:CE|PE)(?![A-Za-z]))/g,'$1 ').replace(/(^|[^A-Za-z])(CE|PE)(?![A-Za-z])/g,(m,a,rr)=>a+(rr==='CE'?'CALL':'PUT'));
  const esc=x=>plain(x).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const tone=v=>v>0?'plus':v<0?'minus':'quiet';
  const number=n=>Number.isFinite(n)?Number(n.toFixed(1)):'—';
  const sig=n=>model.sig(n), pct=n=>model.pct(n);
  // Below this covered weight a balance is stated in words, never as a headline number.
  const thin=Number.isFinite(model?.THIN)?model.THIN:25;
  // Rounded coverage must not imply that a still-missing threshold was met.
  const leg=(k,rr)=>esc(k??'—')+' '+(rr==='CE'?'CALL':rr==='PE'?'PUT':'—');
  const covered=n=>!Number.isFinite(n)?'—':n<75&&n>=74.995?'&lt;75%':
    n<100&&n>=99.995?'&lt;100%':n>0&&n<.005?'&lt;0.01%':pct(n);
  const tag=(n,text=sig(n))=>`<b class="ins-${tone(n)}">${esc(text)}</b>`;
  const commentary=t=>String(t).split('\n').map(line=>'<p>'+esc(line)+'</p>').join('');
  const name=k=>typeof REF_BOOK!=='undefined' && Object.hasOwn(REF_BOOK,k) ? REF_BOOK[k] : k;
  const set=(target,html)=>{ if (target._html!==html) {target.innerHTML=html;target._html=html;} };
  const text=(target,str)=>{ if(target.textContent!==str) target.textContent=str; };
  let state=null, frame=null, own=null, side='CE', strike=null, paused=false, classic=false, lastScope='';
  let lastStamp=null, arrived=0, menuKey='';
  let painted=-Infinity,queued=null,paintKey='';
  // The sale line lives outside the score host: a pause or the original view never hides it, its age just grows.
  const saleBox=el('saleLine'); let sale=null, saleClock=null, saleFrame=null, bidPreview=null, saleView=null;
  // Seconds on the market clock: the last publication's own time plus the time since it came.
  const clockNow=()=>saleClock?saleClock.t+(performance.now()-saleClock.p)/1000:NaN;
  function bidNow(s){
    const t=clockNow(),received=window.ApexTrade?.marketTime?.(s,Date.now());
    return Number.isFinite(received)?Math.max(t,received):t;
  }
  function saleTick(direct=null) {
    if(!model?.saleLine) return;
    const s=state, held=s?.mode==='live' && !!s.pos && s.phase!=='CLOSED' && s.feed!=='DONE';
    // Cache the slower publication check. A held tick revalues this one
    // position without fetching a snapshot or rebuilding any scores.
    if(saleFrame!==s){
      saleFrame=s;bidPreview=null;
      if(held)try{bidPreview=window.ApexHeldSale?.(s);}catch{/* the published sale remains independent */}
    }
    let now=held?bidNow(s):NaN;
    // Date.now() is millisecond-quantised and the state and price sockets
    // can straddle its boundary. Use the actual packet sample as a lower
    // bound only for that rounding error. Neither book stamp can exceed it.
    if(direct && direct.sample>now && direct.sample-now<=.002)now=direct.sample;
    if(direct)direct.preview=window.ApexHeldSale?.(s,direct,direct.book,direct.sample,now);
    const v=model.saleLine(sale,held?s:null,held&&!direct?frame?.pack:null,now,direct?null:bidPreview,
      held?direct||window.ApexTrade?.bidSample?.(s.pos):null);
    sale=v.keep;
    saleView=v.view;
    if(saleBox){
      saleBox.hidden=!held;
      text(saleBox,v.text);
      if(saleBox.dataset.tone!==v.tone) saleBox.dataset.tone=v.tone;
    }
    return saleView;
  }
  function tickSale(s,tick,book,sample){
    if(s!==state||!s?.pos||!tick||!book||!Number.isFinite(sample))return null;
    return saleTick({...tick,book,sample});
  }
  function currentSale(s){
    if(s!==state||s!==saleFrame||!s?.pos||!saleView)return null;
    return {...saleView,ageMs:Number.isFinite(saleView.at)?Math.ceil(1000*(bidNow(s)-saleView.at)):null};
  }
  const setting='apex.marketEvidence.hidden';
  try {classic=localStorage.getItem(setting)==='1';} catch { /* private window */ }
  function heldStrip(snapshot) {
    try { window.showHeldEvidence?.(snapshot); }
    catch (err) {
      const strip=el('heldcard');
      if(strip) strip.hidden=true;
      console.warn('Held evidence unavailable',err);
    }
  }

  // Fixed nodes preserve keyboard focus and open disclosures through every tick.
  const factors=['AVWAP','Nifty 50','Queue change','Open interest','Support & resistance','Seller pressure · wing IV proxy'];
  const ids=['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'];
  const cards=ids.map((id,i)=>{
    const node=document.createElement('details');
    node.id=id;
    node.innerHTML=`<summary><span>${factors[i]}</span><b>—</b><small></small>${i>2?'<em class="ins-fig"></em>':''}</summary><div></div>`;
    el('insFactors').appendChild(node);
    node.addEventListener('toggle',()=>{if(node.open && frame) detail(node,frame.current.rows[i]);});
    return node;
  });

  function hidePeers(keep=false) {
    // A pause keeps the books of the same purchase on screen, marked as paused (app.js); anything else takes them away.
    try { const p=window.ApexPeers; if(keep && p?.pause) p.pause(state); else p?.hide(); }
    catch { if(peers) peers.hidden=true; }
  }
  function bookRows(s) {
    try { window.ApexPeers?.show(s); }
    catch { hidePeers(); }
  }
  function proof(reason=''){
    window.DashboardHealth?.report(state,frame,reason,classic);
  }

  // One series per source. Prefer the full observer session (it runs with
  // the tab closed). Never splice extrema from incompatible chart histories.
  let srLocal=window.ApexExtremes?.create(), srSaved=window.ApexExtremes?.create();
  let srScope='',srRef=null,srShown='',srData=null;
  const srPrice=n=>Number.isFinite(n)?n.toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2}):'Unavailable';
  // Keep a complete five-change sequence per source. The observer survives a
  // closed tab. Never graft points from the other chart history into its rows.
  const srTab=window.ApexSRHistory?.create(), srObserver=window.ApexSRHistory?.create();
  const srShelf='apex.sr.ranked.v3';
  let recentScope='', recentRef=null, recentWritten=0, recentStored=null;
  function saveRecentSR(force=false){
    const snap=srTab?.snapshot();
    if(!snap || snap===recentStored || !force && snap.last-recentWritten<5)return;
    recentWritten=snap.last;
    try {sessionStorage.setItem(srShelf,JSON.stringify(snap));recentStored=snap;} catch { /* private tab */ }
  }
  function recentLevels(s,a){
    if(!srTab || !window.ApexSRView || !Number.isFinite(s?.published_s) || typeof s.now!=='string')return;
    const t=s.published_s, k=[s.mode,s.now.slice(0,10),s.w0].join('/');
    if(k!==recentScope){
      recentScope=k;recentRef=recentStored=null;recentWritten=0;
      srTab.reset();srObserver.reset();
      try{
        const raw=sessionStorage.getItem(srShelf);
        if(raw&&raw.length<16000)srTab.restore(JSON.parse(raw),s);
      }catch{ /* wait for a new reading */ }
    }
    if(a)srTab.observe(s,a);
    const x=window.SessionPanel?.dayHistory?.(s);
    if(x && x!==recentRef){
      // An observer that restarted without its ranks is still the newer source: start again from it.
      if(!srObserver.restore(x,s) && x.last>(srObserver.snapshot()?.last??0)){srObserver.reset();srObserver.restore(x,s);}
      recentRef=x;
    }
    const saved=srObserver.snapshot(), here=srTab.snapshot();
    const wall=clockNow(), now=Number.isFinite(wall)?Math.max(wall,t):t;
    const h=s.now.slice(11,19), cashDone=h>='15:30:00', extended=window.ApexSRHistory.extended(s);
    const ended=s.phase==='CLOSED'||s.feed==='DONE'||cashDone&&!extended;
    const local=here?.last<=t?here:null;
    // Compare observation clocks, not the arrival order of polling responses.
    const useObserver=saved?.last<=t && (!local || saved.last>local.last);
    const pick=useObserver?saved:local, last=pick?.last;
    // The last confirmed publication and the first occurrence of a value
    // have different clocks. An unrelated tick must not refresh either.
    const heldBack=paused||s.blackout?.on||s.conductor?.inputs?.paused||
      s.mode==='live'&&(s.feed!=='LIVE'||s.phase!=='CTS'&&!extended);
    const kind=ended?'closed':h<'09:15:00'?'waiting':heldBack?'paused':!pick?'waiting':now-last>5?'old':'live';
    const reason=ended?'Session closed · showing the last confirmed readings':h<'09:15:00'?'Starts after 09:15 IST':
      heldBack?'Waiting for fresh market data':!pick?'Waiting for a verified S/R reading':
      kind==='old'?'No new S/R reading in five seconds':cashDone?'Cash closed · derivatives only':'';
    // A newly opened tab may have only one score. Preserve the full session
    // observer's ranks, as for the two daily extremes, even if the tab leads it.
    const ranked=saved?.last<=t?saved:local;
    const archive=!!ranked&&ranked===saved;
    window.ApexSRView.render({rows:pick?.rows||[],support:ranked?.support,resistance:ranked?.resistance,
      supportPoints:ranked?.supportPoints,resistancePoints:ranked?.resistancePoints,
      quality:pick?.quality,last,now,state:kind,reason,frozen:h>='15:00:00',
      rankSource:archive?(t-ranked.last>5?'Observer · last update '+new Date((ranked.last+19800)*1000).toISOString().slice(11,19):'Observer'):ranked?'This tab only':'',
      partial:archive&&window.SessionPanel?.dayInterrupted?.(s),
      source:useObserver?'Observer':local?'This tab':''});
    if(a && !useObserver)saveRecentSR();
  }
  function dayLevels(s,a){
    try{
      if(window.ApexSRPaperView && s?.mode==='live' && Number.isFinite(s.published_s)){
        const wall=clockNow(), panel=window.SessionPanel;
        window.ApexSRPaperView.render(panel?.dayPaper?.(s),
          Number.isFinite(wall)?Math.max(wall,s.published_s):s.published_s,s.phase==='CLOSED'||s.feed==='DONE',
          panel?.dayPaperWeighted?.(s),panel?.dayInterrupted?.(s),panel?.dayPaperCoverage?.(s),panel?.dayLevelBooks?.(s),
          panel?.dayPremium?.(s));
      }
    }catch{ /* the ranking and live account remain independent */ }
    try{recentLevels(s,a);}catch{ /* an optional display cannot suppress the daily records */ }
    const target=el('srDay');
    if(!target || !srLocal || typeof s?.now!=='string')return;
    const key=[s.mode,s.now.slice(0,10),s.w0].join('/');
    if(srScope!==key){
      srScope=key;srRef=srData=null;srShown='';
      srLocal.reset();srSaved.reset();
    }
    const t=s.published_s;
    if(a)srLocal.observe(s,a);
    const x=window.SessionPanel?.dayExtremes?.(s);
    if(x && x!==srRef){srSaved.restore(x,s);srRef=x;}
    const archive=srSaved.snapshot(), local=srLocal.snapshot();
    const use=archive && archive.last<=t;
    const r=srData=use?archive:local&&local.last<=t?local:null;
    const h=s.now.slice(11,19);
    const stage=h>='15:00:00'?'Frozen at 15:00':h<'09:15:00'?'Starts after 09:15':
      s.feed==='DONE'||s.phase==='CLOSED'?'Session closed':paused?'Paused':'Today';
    // A saved record must not look like continuous monitoring after a restart.
    // Clock offset is a diagnostic, never permission to accept an unseen price.
    const ahead=s.mode==='live'&&Number.isFinite(s.health?.lag_s)&&s.health.lag_s< -1 &&
      Number.isFinite(s.fut_trade_stamp_s)&&s.fut_trade_stamp_s>t;
    const active=h>='09:15:00'&&h<'15:00:00'&&s.phase!=='CLOSED'&&s.feed!=='DONE';
    const issue=!active?'':s.blackout?.on?'Data guard paused · waiting for fresh inputs':
      ahead?'Exchange timestamps ahead · check Windows clock sync. Some prices may be withheld.':
      paused?'Monitoring paused · records retained':
      r&&t-r.last>5?'No new measured S/R score in over 5 seconds · showing earlier records':'';
    const mark=[stage,issue,!!use,r?.first,r?.high.at,r?.low.at,r?.high.value,r?.low.value,
      r?.high.spot,r?.high.fut,r?.low.spot,r?.low.fut,
      Math.floor(r?.last||0)].join('/');
    if(srShown===mark)return;
    srShown=mark;
    const at=t=>new Date(Math.floor(t*1000)+19800000).toISOString().slice(11,19);
    const span=r?(use?'Observer':'This tab only')+' · '+at(r.first)+' – '+at(r.last):'09:15 – 15:00 IST';
    const cell=(label,n)=>`<span><small>${label}</small><strong>${n}</strong></span>`;
    const row=(name,p)=>`<div class="sr-event">${cell(name+' · '+(p.quality*100).toFixed(1)+'% covered',tag(p.value,(p.value>0?'+':'')+p.value.toFixed(2)))}${cell('Time · IST',esc(p.clock))}${cell('Nifty spot',srPrice(p.spot))}${cell('Futures',srPrice(p.fut))}</div>`;
    set(target,`<div class="sr-head"><strong>Support &amp; resistance · daily high and low</strong><span>${stage} · ${span}</span></div>`+
      (r?`<div class="sr-events">${row('Highest',r.high)}${row('Lowest',r.low)}</div>`+
        '<div class="sr-key">All measured scores, including below 20% coverage · + bullish, − bearish · first occurrence · after 09:15 and before 15:00 IST'+
        (Number.isFinite(r.high.spot)&&Number.isFinite(r.low.spot)?'':' · Unavailable spot = no verified spot at capture')+'</div>':
        `<div class="sr-key">${h>='15:00:00'?'No eligible readings recorded':'Waiting for the first tested level'} · only observed scores count</div>`)+
      (issue?'<div class="sr-key"><strong class="ins-need">'+esc(issue)+'</strong></div>':''));
  }
  function signalSummary(a){
    const target=el('insSignal');
    if(!target || !a || !model.directionWord)return;
    const d=model.dials(a), show=a.coverage>=thin;
    const field=(k,val,sub,tone='quiet')=>`<div><small>${esc(k)}</small><strong class="ins-${tone}">${esc(val)}</strong><span>${esc(sub)}</span></div>`;
    const range=show&&Number.isFinite(a.directionLo)?'Range '+sig(a.directionLo)+' to '+sig(a.directionHi):'Waiting for coverage';
    const depth=a.exitVerdict, exit=depth==='top'?'Top bid covers all':depth==='sweep'?'Full depth shown':depth==='short'?'Depth short':'Full depth unknown';
    const verdict=a.score!=null?a.grade:'Withheld';
    const v=a.support;
    const note=a.score==null?(a.coverage<75?'Needs 75 covered':!a.rows?.[2]?.quality?'Waiting for queue':'Check quote, flow and size'):
      verdict==='Mixed'&&v?(!v.clear?'Votes disagree':v.without<35&&v.driver?'Depends on '+v.driver:'Missing evidence matters'):
      a.rows?.[0]?.setup?.state==='opposite'?'Opposite setup':a.counter?'Chart conflicts':a.pending?'Setup pending':'';
    set(target,field('Direction · '+a.strike+' '+a.side,model.directionWord(a)+(show?'  '+sig(a.net):''),range,
      a.direction==='for'?'plus':a.direction==='against'?'minus':'quiet')+
      field('Evidence',a.gradeVersion===2?verdict:number(a.coverage)+' of 100',
        a.gradeVersion===2?number(a.coverage)+' of 100 covered'+(note?' · '+note:''):'Strict grade · '+verdict,
        verdict==='Well supported'?'plus':verdict==='Poorly supported'?'minus':'quiet')+
      field('AVWAP setup',model.setupWord(a),model.setupNote(a),
        a.counter?'need':a.pending?'quiet':a.rows[0].confirmation===-1?'minus':'plus')+
      field('Exit depth',exit,d[2].text.replace(/^Exit · /,''),d[2].tone));
  }
  function labels(v,kept) {
    // docs/187 item 8: a score that was valid up to 5 s ago stays, with its age once over 2 s.
    const reading=v.score!=null ? tag(v.score)+' · '+esc(v.grade==='Mixed'&&model.directionWord?model.directionWord(v):model.gradeWord(v.grade)) :
      kept?.value ? tag(kept.value.score)+' · '+esc(model.gradeWord(kept.value.grade))+(kept.value.from?' · read in the background':'')+aged(kept.age) :
      v.coverage>=thin ? `<b class="ins-partial">${sig(v.net)} pts</b> · no score yet` :
      v.coverage>0 ? '· Too little evidence' : '· Awaiting inputs';
    return `${esc(v.strike??'—')} ${v.side==='CE'?'Call':'Put'} ${reading}`;
  }

  // ---- One total and one call (docs/187 item 6). Display only. -------------
  const callCfg=model?.CALL||{hold_s:5,age_s:2,take:20,away:-20,min:3};
  const aged=age=>Number.isFinite(age)&&age>callCfg.age_s?` <i class="ins-aged">${Math.max(1,Math.round(age))}s ago</i>`:'';
  let keepScore=null, live={score:null};
  const whole=n=>Number.isFinite(n)?(Math.round(n)>0?'+':Math.round(n)<0?'−':'')+Math.abs(Math.round(n)):'—';
  // The call's own record. One versioned key; one row per account trade, so a
  // reload or a second tab can never count a trade twice.
  // The key carries the call's version, so the all-days record never mixes two versions; an old one stays unused.
  const recordKey='apex.liveCall.v'+(model?.CALL?.version||1)+(model?.turned?.().length?'.'+model.turned().join('.'):'');
  // Every row keeps the version of the call it was taken under (none saved = version 1). Only this version's trades are
  // counted: a changed weight is a different call.
  const callVersion=callCfg.version||1;
  let ledgerRows=null, ledgerSig='', ledgerLine=null;
  function recordLoad() {
    if(ledgerRows) return ledgerRows;
    ledgerRows={};
    try {
      const saved=JSON.parse(localStorage.getItem(recordKey)||'null');
      if(saved?.v===1 && saved.trades && typeof saved.trades==='object')
        for(const [id,r] of Object.entries(saved.trades).slice(-4000))
          if(r && typeof r.d==='string' && ['take','cheaper','away','none','missing'].includes(r.b) && (r.w===0||r.w===1)) ledgerRows[id]={d:r.d,b:r.b,w:r.w,v:Number.isSafeInteger(r.v)&&r.v>0?r.v:1,
            ...(Number.isFinite(r.m)?{m:r.m}:{}),...(r.k==='late'||r.k==='missing'?{k:r.k}:{})};
    } catch { /* private window: this session only */ }
    return ledgerRows;
  }
  function recordUpdate(s,reviews) {
    const rows=recordLoad();
    if(s?.mode!=='live' || typeof s.now!=='string' || !model?.callRecord) return rows;
    let found;
    // k: none = the call within 2 s of the purchase, 'late' = first seen later, 'missing' = no call kept. Only the first counts.
    try {
      const all=model.callRecord(reviews);
      found=[...all.rows,...(all.late||[]).map(r=>({...r,k:'late'})),...(all.missing||[]).map(r=>({...r,b:'missing',k:'missing'}))];
    } catch { return rows; }
    const day=s.now.slice(0,10), sig=day+JSON.stringify(found);
    if(sig===ledgerSig) return rows;
    ledgerSig=sig;
    let changed=false;
    for(const r of found){
      let old=rows[r.id];
      const w=r.won?1:0, rank=k=>k==='missing'?0:k==='late'?1:2;
      // The purchase's own call may arrive after a late one (the observer's file). It takes the place; never the reverse.
      if(old?.k && rank(r.k)>rank(old.k)) old=undefined;
      // 23 Dec review: the call first recorded for a trade stands; a later, differently-informed reading (the observer
      // has fewer readings than this page) must not rewrite which call the trade was taken under. Only the result settles.
      if(!old){ rows[r.id]={d:day,b:r.b,w,v:callVersion}; changed=true; }
      else if(old.w!==w){ old.w=w; changed=true; }
      const row=rows[r.id];
      if(!old && r.k) row.k=r.k;
      if(Number.isFinite(r.money) && row.m!==r.money){ row.m=r.money; changed=true; }
    }
    if(changed){
      ledgerLine=null;
      try { localStorage.setItem(recordKey,JSON.stringify({v:1,trades:rows})); } catch { /* memory only */ }
    }
    return rows;
  }
  const rupees=n=>(n>0?'+':n<0?'−':'')+'₹'+Math.abs(Math.round(n)).toLocaleString('en-IN');
  function recordLine(s) {
    const rows=recordUpdate(s,frame?.reviews), day=typeof s?.now==='string'?s.now.slice(0,10):'';
    // Settlements, late upgrades and newly known money invalidate the
    // summary in recordUpdate. A date change also changes today's counts.
    if(ledgerLine?.day===day)return ledgerLine.html;
    const trades=Object.values(rows);
    const sum=only=>{
      const c={take:[0,0],cheaper:[0,0],away:[0,0]};
      for(const r of trades) if(c[r.b] && !r.k && r.v===callVersion && (!only || r.d===day)){ c[r.b][1]++; c[r.b][0]+=r.w; }
      return c;
    };
    // Money beside the wins: a high share of small wins can still lose. Shown only when every counted trade has its money.
    const WORD={take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}, paid=['take','cheaper','away'].map(b=>{
      const x=trades.filter(r=>r.b===b && !r.k && r.v===callVersion);
      return [b,x.length && x.every(r=>Number.isFinite(r.m)) ? x.map(r=>r.m) : null];
    }).filter(q=>q[1]);
    const cash=paid.map(([b,x])=>WORD[b]+' '+rupees(x.reduce((n,m)=>n+m,0))).join(' · ');
    // docs/194 row 78: a sum hides its losses. How many trades of each word lost, their average and the worst one.
    const lost=paid.map(([b,x])=>[b,x.filter(m=>m<0)]).filter(q=>q[1].length).map(([b,l])=>WORD[b]+' '+l.length+', '+
      (l.length>1?'average '+rupees(l.reduce((n,m)=>n+m,0)/l.length)+', worst '+rupees(Math.min(...l)):rupees(l[0]))).join(' · ');
    const mine=trades.filter(r=>r.v===callVersion), late=mine.filter(r=>r.k==='late').length, none=mine.filter(r=>r.k==='missing'||!r.k&&r.b==='none').length;
    const left=[late?late+' first read late':'',none?none+' without a call':''].filter(Boolean).join(' · ');
    const older=trades.length-mine.length;
    const all=sum(false), today=sum(true), n=c=>c.take[1]+c.cheaper[1]+c.away[1];
    const say=c=>`TAKE ${c.take[0]} won of ${c.take[1]} · NO CLEAR LEAD ${c.cheaper[0]} won of ${c.cheaper[1]} · STAY AWAY ${c.away[0]} won of ${c.away[1]}`;
    const html=`<div class="ins-call-record" title="Account trades entered while the call showed each state, and how many ended up after charges. The state is the call within 2 seconds of the purchase. It never decided a trade. Kept in this browser."><small>Its own record</small>`+
      `<span>${say(all)}</span>${cash?`<span>after charges · ${cash}</span>`:''}${lost?`<span>losing trades · ${lost}</span>`:''}<span class="ins-call-today">today · ${say(today)}</span>`+
      (n(all)<20?`<em>${n(all)?'Only '+n(all)+' trade'+(n(all)===1?'':'s')+' counted':'No trade counted yet'} · the call is unproven</em>`:'')+(left?`<span class="ins-call-today">not counted: ${left}</span>`:'')+(older?`<span class="ins-call-today">${older} under an older version of the call, not counted here</span>`:'')+'</div>';
    ledgerLine={day,html};
    return html;
  }
  // The six-row score in the fold: a valid one stays, with its age, while the next is momentarily missing.
  function steadyNow() {
    live={score:null};
    if(!frame || !state || !model?.steady) return;
    const a=frame.current, at=Number.isFinite(a.at)?a.at:state.published_s, key=model.steadyKey(state,a), six=a.score==null?memory.get(key)?.six:null;
    live.score=model.steady(keepScore,key,at,a.score!=null?{score:a.score,grade:a.grade,coverage:a.coverage}:
      six?.score!=null?{score:six.score,grade:six.grade,coverage:six.coverage,from:'observer'}:null);
    keepScore=live.score.keep;
    if(!live.score.held && live.score.value?.from) live.score.age=at-six.at;
  }
  // ---- What the live card draws: view() and the event `apex:view` -----------------------------------------------
  // One memory for each option looked at: contract, fill and number of sales. An answer is never carried to another.
  // In it a figure stays with its age; it is never blanked and never shown as new.
  const NINE=[['evidence','Market evidence','Price levels, stocks and orders'],['forecast','Option forecast','What this option is likely to do next'],
    ['conditions','Market push','Nifty, banks and big stocks'],['sidenow','Day direction','The day so far'],
    ['books','Other books','What the other books took'],['sidewatch','Option chart','The two option charts'],
    ['premium','Option holding up','Which side has active near-the-money premiums holding above decay'],
    ['desks','Past patterns','How often similar past trades lost compared with usual'],
    ['lab','Next 2 minutes','Near-term Nifty direction relative to forecast uncertainty']];
  const NOT_FLAT=new Set(['conditions','books','desks']), OLD_S=60, LINE_S=5, LIGHT_S=10, MOVED_S=10;
  const memory=new Map(); let pick=null, told='', fault=false, shownAt=null, awaySince=null, nearMap=null;
  const one=n=>Number.isFinite(n)?Math.round(n*10)/10+0:null, words={take:'for',cheaper:'split',away:'against'};
  // Explain the reader's decision at the time it was counted, not whichever
  // side file arrived afterwards. Hints never create an answer or alter points.
  function tileHint(s,id,x,a,six) {
    const data=window.apexPanelData;
    // Use the same reading and population as CALL_READ. These sentences are
    // attached to the sampled value, never recomputed from a newer side file.
    const sentence=t=>[null,t], side=a.side==='CE'?'CALL':'PUT';
    if(id==='evidence'){
      const v=six||a;
      if(!Number.isFinite(v.coverage))return null;
      if(x==null)return v.coverage<thin?sentence('Only '+one(v.coverage)+'% of the market checks are covered. The score needs '+thin+'%.'):null;
      if(!Number.isFinite(v.net))return null;
      const labels={anchor:'AVWAP',stocks:'Nifty stocks',flow:'order flow',position:'open interest',structure:'support and resistance',sellers:'seller pressure'};
      let lead=null;
      for(const r of v.rows||[]) if(r?.quality>0 && Number.isFinite(r.points) && Math.abs(r.points)>Math.abs(lead?.points||0))lead=r;
      const driver=lead && labels[lead.id] && one(lead.points)!==0?', led by '+labels[lead.id]+' ('+sig(lead.points)+')':'';
      return sentence('The six market checks net '+sig(v.net)+' points on '+one(v.coverage)+'% coverage'+driver+'.');
    }
    if(id==='forecast'){
      if(x==null)return sentence('There is no current premium forecast for this strike and expiry.');
      const f=s.forecast;
      const match=(list,tags)=>Array.isArray(list)?list.find(r=>r?.side===a.side && r.strike===a.strike && tags.includes(r.tag)):null;
      const r=match(f?.rows,['held','exe'])||match(f?.near,['near']);
      if(!Number.isFinite(r?.up) || !Number.isFinite(r?.down) || r.up<0 || r.down<0 || r.up+r.down>1.0001)return null;
      const bar=Number.isFinite(f.barrier_pct)&&f.barrier_pct>0 ? f.barrier_pct+'% ':'';
      const span=Number.isFinite(f.horizon_s)&&f.horizon_s>0 ? ' over '+(f.horizon_s%60===0?f.horizon_s/60+' min':f.horizon_s+' s'):'';
      return sentence('For the '+a.strike+' '+side+span+', the model gives '+one(r.up*100)+'% for the '+bar+'gain first and '+one(r.down*100)+'% for the '+bar+'loss first.');
    }
    if(id==='conditions'){
      const list=s.voice?.hold?.cond?.readings;
      if(x==null || !Array.isArray(list) || !list.length)return sentence('The market checks for this trade have no current reading.');
      const yes=list.filter(r=>r?.dir>0).length, no=list.filter(r=>r?.dir<0).length;
      return sentence('Market pressure on the '+side+' comes from '+yes+' checks in favour, '+no+' against and '+(list.length-yes-no)+' neutral.');
    }
    if(id==='sidenow'){
      const d=s.voice?.now;
      if(x==null)return sentence('The session direction reading is missing or out of date.');
      if(x===0)return sentence('The session trend gives neither side an advantage.');
      if(!['CE','PE'].includes(d?.side) || !Number.isFinite(d.score))return null;
      return sentence('The session trend favours '+(d.side==='CE'?'calls':'puts')+' with strength '+one(Math.min(4,Math.abs(d.score)))+' out of 4.');
    }
    if(id==='books'){
      if(x==null)return sentence('No current book comparison supplies a directional vote.');
      const all=model.SWITCH?.SOLD_BOOKS_COUNT===true, v=data?.agree;
      if(Array.isArray(v?.agree) && Array.isArray(v?.disagree) && v.agree.length+v.disagree.length){
        const size=list=>all?list.length:list.filter(r=>r?.held===true).length;
        return [all?'Wider set incl. sold':'Wider set · open',
          'Book comparisons show '+size(v.agree)+' on the same side and '+size(v.disagree)+' opposite'+
          (all?', including any that already sold.':' among positions still open.')];
      }
      const peers=a.context?.peers?.rows;
      if(!all || !Array.isArray(peers))return null;
      return ['Conductor only','Conductor peers show '+peers.filter(r=>r.state==='for').length+' on the same side and '+peers.filter(r=>r.state==='against').length+' opposite.'];
    }
    if(id==='sidewatch'){
      if(x==null)return sentence('The paired option charts have no current signal for this expiry.');
      const leg=(q,label)=>(Number.isFinite(q?.strike)?q.strike+' ':'')+label;
      const pair=leg(data?.side?.call,'CALL')+' and '+leg(data?.side?.put,'PUT');
      return sentence('Against yesterday’s opening AVWAP, the '+pair+' charts '+(x===0?'disagree':(x>0?'support':'oppose')+' the '+side)+'.');
    }
    if(id==='premium'){
      const h=data?.hold;
      if(x==null){
        if(!h?.ok || !Array.isArray(h.events)) return ['Check missing','No usable premium scan.'];
        if(h.day && h.day!==s.now?.slice(0,10) || h.expiry!=null && h.expiry!==s.w0)
          return ['Other session','Day or expiry does not match.'];
        const minute=t=>{const m=/^(\d\d):(\d\d)/.exec(t||'');return m?60*Number(m[1])+Number(m[2]):NaN;};
        if(Math.abs(minute(h.t)-minute(s.now?.slice(11))) * 60>callCfg.old.premium)
          return ['Scan too old','Premium scan outside the freshness window.'];
        return ['No active flag','No active event on either side. This check contributes no points and no weight.'];
      }
      const label=x===0?'Both sides':x>0?'Same side':'Other side';
      return [label,'The scan covers nearby strikes. Both sides active gives a neutral vote.'];
    }
    if(id==='desks'){
      if(x==null) return ['Awaiting card','No current, ready trade card with readings.'];
      let plus=0,minus=0,n=0;
      for(const d of data?.card?.desks||[]) for(const r of d?.readings||[]){
        n++; if(r?.verdict==='fewer') plus++; else if(r?.verdict==='more') minus++;
      }
      return [plus || minus ? plus+' fewer · '+minus+' more':'No clear edge',
        'Of '+n+' pattern checks, '+plus+' showed fewer losses than usual and '+minus+' more. Equal counts give zero.'];
    }
    if(id==='lab'){
      if(x==null) return ['Awaiting path','No fresh forecast with a usable mean and uncertainty.'];
      const path=data?.lab?.path, r=path?.find(v=>v?.h===120)||path?.find(v=>v?.h===60);
      if(!Number.isFinite(r?.mu) || !(r.sd>0)) return null;
      const horizon=r.h===120?'2m':'1m';
      return [horizon+' · '+(x===0?'No lean':r.mu>0?'Nifty up':'Nifty down'),
        'Nifty '+horizon+' forecast '+(r.mu/r.sd).toFixed(3)+' standard deviations. Below 0.15 in magnitude is neutral, 0.35 or more is full strength.'];
    }
    return null;
  }
  // F5 during a trade: this tab's last figures come back with their true age. The key holds the day, the option and the
  // purchase, so nothing can come back for another one. A changed call or switch has its own shelf.
  const SHELF='apex.view'+recordKey.slice('apex.liveCall'.length); let shelved=0;
  // Read the shelf only when the first publication supplies the exchange day and account.
  const shelfScope=s=>JSON.stringify([s.now?.slice(0,10),s.mode,s.champion,s.w0,s.conductor?.policy]);
  let shelfDay=null, lastRead=null, resumed=null;
  function restore(s) {
    const scope=shelfScope(s);
    if(scope===shelfDay) return;
    memory.clear(); pick=null; shownAt=awaySince=lastRead=resumed=coldAt=null;
    shelfDay=scope; shelved=0;
    try {
      for(const m of JSON.parse(sessionStorage.getItem(SHELF)||'[]')) {
        if(m?.scope!==scope || typeof m.key!=='string' || !Number.isFinite(m.at) ||
          !m.call || !m.share || !m.lines || typeof m.lines!=='object' || !Array.isArray(m.rows)) continue;
        memory.set(m.key,{...m,rows:new Map(m.rows)});
        if(Number.isFinite(m.seen) && m.seen<=s.published_s) lastRead=Math.max(lastRead??0,m.seen);
        const a=m.pick;
        if(!s.pos && !s.pos_pending && Number.isFinite(a?.strike) && ['CE','PE'].includes(a.side) &&
           m.key===model.steadyKey(s,a) && s.published_s>=m.at && s.published_s-m.at<=OLD_S)
          pick={side:a.side,strike:a.strike,since:null};
      }
    } catch { memory.clear(); pick=null; lastRead=null; }
  }
  function shelve(at) {
    if(at-shelved<2 && at>=shelved) return;
    shelved=at;
    try {
      const on=pick && state?memory.get(model.steadyKey(state,pick)):null;
      const saved=[...memory.values()].filter(m=>at>=m.at && at-m.at<=OLD_S)
        .sort((a,b)=>Number(a===on)-Number(b===on)||a.at-b.at).slice(-3);
      sessionStorage.setItem(SHELF,JSON.stringify(saved.map(m=>({...m,scope:shelfDay,
        pick:m===on?{strike:pick.strike,side:pick.side}:null,six:null,due:null,rows:[...m.rows]}))));
    }
    catch { /* private window: a reload starts empty */ }
  }
  // A tab just opened, or one that lost its stream, has no history: its own six rows need 10 seconds to some minutes.
  // The observer (session_evidence.cjs) works the same files on the same publications all day. Its reading of THIS option
  // and THIS purchase, at most LEND_S old, stands in the row until this tab covers as much for LEVEL_S seconds.
  // One or the other, whole: the two histories are never mixed. The row says whose it is.
  const LEND_S=4.5, LEVEL=2, LEVEL_S=10, LESS=10, LESS_S=3, SETTLE_S=5;
  const lent=new Map(); let coldAt=null;
  function recorded(key,a,at) {
    const s=state, p=frame?.pack, was=lent.get(key);
    const x=!p?null:s.pos?p.held:p.candidates?.find?.(q=>q?.[0]===`NIFTY|OPT|${s.w0}|${a.strike}|${a.side}`)?.[1];
    if(x && x!==was && x.side===a.side && x.strike===a.strike && (!s.pos || x.qty===s.pos.qty) && x.at<=at) {
      let sum=null;   // the figures sent must be the sum of the six rows sent
      try { sum=model.assess(Object.fromEntries(x.rows.map(r=>[r.id,r])),x.essential,x.pending); } catch { /* not used */ }
      if(sum && Math.abs(sum.net-x.net)<1e-6 && Math.abs(sum.coverage-x.coverage)<1e-6) lent.set(key,x);
      while(lent.size>8) lent.delete(lent.keys().next().value);
    }
    const r=lent.get(key);
    return r && at>=r.at && at-r.at<=LEND_S ? r : null;
  }
  function sixRows(m,a,at) {
    const x=recorded(m.key,a,at);
    if(!x) return null;
    const less=x.coverage-a.coverage;
    if(m.lend==null || m.cold!==coldAt) { m.lend=less>LEVEL; m.cold=coldAt; m.turn=null; }
    else if(m.lend ? less<=LEVEL : less>=LESS) {
      m.turn??=at;
      if(at-m.turn>=(m.lend?LEVEL_S:LESS_S)) { m.lend=!m.lend; m.turn=null; }
    } else m.turn=null;
    return m.lend?x:null;
  }
  // A live annotation, never a tenth vote. The same net contribution that makes
  // the cash row (already signed for the option) must move from one material side
  // to the other DURING this purchase. A first sighting can only be a leader.
  const STOCK_MATERIAL=.20, STOCK_CROSS_S=30, STOCK_SHOW_S=12;
  let stockTrack=null;
  function trackStocks(s,key,src) {
    const p=s.pos, at=src?.at, row=src?.rows?.[1], f=row?.facts, rec=f?.record;
    if(!p || !Number.isFinite(p.t_in) || !(p.t_in>0) || p.mark_stale || src?.holdReason ||
       src?.side!==p.rr || src.strike!==p.strike || src.qty!==p.qty || !Number.isFinite(at) ||
       at<p.t_in || at>s.published_s || s.published_s-at>LEND_S || row?.id!=='stocks' ||
       !(row.quality>0) || rec?.side!==p.rr || !(rec.limit_s>0)) return null;
    let votes=f.tradeVotes;
    const local=Array.isArray(votes);
    if(!local) {
      // A cold tab can borrow the observer's own table before accumulating a
      // minute of pairs. It gives signed points for the twelve largest only.
      const tab=f.tables?.find?.(t=>t?.head?.[5]==='Points for' && t.head[6]==='Points against' &&
        t.head[8]==='Source' && t.head[9]==='Age s');
      if(!Array.isArray(tab?.rows)) return null;
      votes=tab.rows.filter(r=>Array.isArray(r) && Number.isFinite(r[5]) && Number.isFinite(r[6]) && Number.isFinite(r[9]))
        .map(r=>[r[0],r[1],r[5]+r[6],Number.parseInt(r[7],10),r[8],at-r[9]]);
    }
    const id=JSON.stringify([key,p.qty,s.reconnects,s.blackout?.gaps_today,local,rec.weights_asof]);
    const prev=stockTrack?.id===id && at>=stockTrack.at && at-stockTrack.at<=3 ? stockTrack:null;
    const by=new Map(), limit=Math.min(10,rec.limit_s);
    let best=null;
    for(const [symbol,w,net,n,source,stamp] of votes){
      if(!symbol || typeof symbol!=='string' || !Number.isFinite(w) || !(w>0 && w<=100) || !Number.isFinite(net) ||
         ![1,2,3].includes(n) || !['candle','primary'].includes(source) || !Number.isFinite(stamp) ||
         stamp<p.t_in || stamp>at || at-stamp>limit || by.has(symbol)) continue;
      const last=prev?.by.get(symbol);
      const same=last && last.w===w && last.n===n && last.source===source && stamp>=last.stamp;
      const prior=same && at-last.base?.at<=STOCK_CROSS_S ? last.base:null;
      const material=Math.abs(net)>=STOCK_MATERIAL;
      const cross=material && prior && net*prior.net<0 && at>prior.at && stamp>prior.stamp;
      const keep=material && same && last.net*net>0 && at-last.change?.at<=STOCK_SHOW_S;
      const change=cross?{at,from:prior.net}:keep?last.change:null;
      // Repainting the same publication must not turn its change into zero.
      // A new mark is comparable only on the same feed, weight and horizons.
      const delta=!same?null:at>prev.at && stamp>last.stamp?net-last.net:
        at===prev.at && stamp===last.stamp && net===last.net?last.delta:null;
      const x={symbol,w,net,n,source,stamp,change,delta,base:material?{net,at,stamp}:prior};
      by.set(symbol,x);
      if(!material) continue;
      // A fresh reversal takes priority over a continuing leader. Compare
      // simultaneous reversals by absolute impact, independent of trade side.
      const rank=change?.at??0, top=best?.change?.at??0;
      if(!best || rank>top || rank===top && Math.abs(net)>Math.abs(best.net)) best=x;
    }
    let event=null;
    if(best){
      const {symbol,w,net,n,source,stamp,change}=best, tone=net>0?'for':'against';
      const pts=x=>(x>0?'+':'−')+Math.abs(x).toFixed(2);
      const action=change?'turned '+tone:tone==='for'?'supports':'opposes';
      const line=symbol+' '+action+' '+(p.rr==='CE'?'CALL':'PUT')+' · '+pts(net)+' stock pts';
      const detail=(change?'Previously '+pts(change.from)+' on this trade. ':'Largest material contribution now. ')+
        Number(w.toFixed(2))+'% Nifty weight · '+n+'/3 intervals · '+source+' · '+by.size+' matched '+
        (local?'stocks. ':'of the top 12. ')+'Already included in the 20 stock points. A turn requires at least 0.20 on each side within 30s.';
      event={symbol,tone,line,detail,kind:change?'change':'leader',at:change?.at??at,validUntil:Math.min(stamp+limit,at+LEND_S)};
    }
    return {id,key,by,at,event,limit,local};
  }
  // Both sides of the same sampled stock row. A name need not have turned or
  // reached the alert threshold to explain the score. Do not rank an expired mark.
  function stockDrivers(track,now){
    if(!track || !Number.isFinite(now) || now<track.at || now-track.at>LEND_S)return null;
    const support=[],oppose=[];
    let matched=0,validUntil=track.at+LEND_S;
    for(const x of track.by.values()){
      const expiry=x.stamp+track.limit;
      if(now>expiry)continue;
      matched++; validUntil=Math.min(validUntil,expiry);
      if(!x.net)continue;
      const side=x.net>0?support:oppose;
      const place=!side[0] || Math.abs(x.net)>Math.abs(side[0].points)?0:1;
      if(place===1 && side[1] && Math.abs(x.net)<=Math.abs(side[1].points))continue;
      if(!place && side[0])side[1]=side[0];
      side[place]={symbol:x.symbol,weight:x.w,points:x.net,delta:x.delta};
    }
    return matched?{support,oppose,matched,scope:track.local?'local':'top12',
      at:track.at,ageMs:Math.round(1000*(now-track.at)),validUntil}:null;
  }
  // The sentence under the map of levels, for the side shown. The same words as insight-levels.js (a test compares them).
  const room=(r,rr)=>{const up=rr==='CE',x=up?r.above:r.below,n=x?x.held+x.failed:0;
    return x?'Room '+(up?'up':'down')+' '+Math.round(x.away)+' · '+(n?'tested '+n+', held '+x.held:'not tested yet'):'No level '+(up?'above':'below')+' in view';};
  // Reads one option once a publication: its total, its steadied word and its small lines.
  function note(a) {
    const s=state, key=model.steadyKey(s,a), at=Number.isFinite(a?.at)?a.at:s.published_s;
    let m=memory.get(key);
    if(m && m.seen-at>5) m=null;           // the clock went back: nothing from "later" may stand
    if(!m){
      m={key,rows:new Map(),lines:{}};
      memory.set(key,m);
      while(memory.size>8) memory.delete(memory.keys().next().value);
    }
    if(m.seen!=null && at<m.seen) return m;
    const six=m.six=sixRows(m,a,at);
    let c=null; try { c=model.callTotal(s,six?{...a,net:six.net,coverage:six.coverage}:a,window.apexPanelData); } catch { c=null; }
    if(m.seen!=null && resumed!=null && m.seen<resumed && at-resumed<SETTLE_S && at-m.seen>3 && !m.back)
      m.back={at:resumed,n:m.call?.n||0};
    m.seen=at; if(c) m.idle=c.rows.filter(r=>!(r.weight>0)).map(r=>r.id);   // a reading with weight 0 is never drawn as a vote
    // No six-row answer yet: when it can come. The queue needs 10 seconds without a break, the stocks a minute.
    const none=c?.rows.find(r=>r.id==='evidence')?.x==null, due=!none?null:!a.flowReady?coldAt+11:!a.rows?.[1]?.quality?coldAt+61:null;
    m.due=due>at?due:null;
    // The side files arrive a second or two after a reload or a pause. Until three readings answer, at most five
    // seconds, the figure from before stands with its age: a total of one reading would only flash by.
    // After a silence it is the same: until as many answers are back as before it.
    if(m.ready!==coldAt && c && c.n<callCfg.min && at-coldAt<SETTLE_S || c && m.back && at-m.back.at<SETTLE_S && c.n<m.back.n){ m.part=[c.n,c.of]; c=null; } else { m.ready=coldAt; if(c) m.back=null; }
    if(c && c.n>0){
      const w=model.steadyWord(m.word,key,at,c); m.word=w.keep;
      const share=model.callShares(c), moved=m.call?model.callMoved(m.call,c):null;
      if(moved) m.moved={at,...moved};
      m.at=at; m.call=c; m.said=w.call||c; m.share=share; m.depth=model.callDepth(c);
      for(const r of c.rows) if(r.weight>0 && r.x!=null) m.rows.set(r.id,{x:r.x,points:share.by[r.id]??0,at,...(six&&r.id==='evidence'?{from:'observer',read:six.at}:{})});
    }
    m.hints={};
    if(c && c.n>0) for(const r of c.rows) if(r.weight>0){
      try { m.hints[r.id]=tileHint(s,r.id,r.x,a,six); } catch { /* optional explanation */ }
    }
    const src=six?.rows.some(r=>r.facts)?six:a, rows=Array.isArray(src.rows)?src.rows:[], quiet=(k,v)=>{
      const was=m.lines[k];
      if(v && (!was || was.v===v || at-was.changed>=LINE_S)) m.lines[k]={v,at,changed:was?.v===v?was.changed:at};
    };
    if(s.pos){
      try { stockTrack=trackStocks(s,key,src); } catch { stockTrack=null; }
    }
    quiet('stocks',rows[1]?.quality?rows[1].face:''); quiet('queue',rows[2]?.quality?rows[2].face:'');
    // Lights: one that goes blind for a moment keeps its last answer for ten seconds.
    const steps=rows[0]?.facts?.steps;
    if(Array.isArray(steps)) m.steps=steps.slice(0,4).map((x,i)=>{
      const was=m.steps?.[i];
      return x.state==='blind' && was && was.state!=='blind' && was.label===x.label && at-was.at<=LIGHT_S ? was : {label:x.label,state:x.state,at};
    });
    // Flat, the side shown may be the one whose tables were not made. The nearest levels above and below are the same for
    // a call and a put, so they come from the other reading of this very publication; only the sentence is the side's own.
    const map=rows[4]?.facts?.ruler || (!s.pos && own?.current?.at===a.at ? own.current.rows?.[4]?.facts?.ruler : null);
    if(map) nearMap={v:map,at};
    else if(nearMap && at>=nearMap.at && at-nearMap.at<OLD_S && (!m.levels || m.levels.at<nearMap.at)) m.levels={v:{...nearMap.v,line:room(nearMap.v,a.side)},at:nearMap.at};
    for(const [k,v] of [['levels',map&&{...map,line:room(map,a.side)}],['oi',rows[3]?.facts?.oi],['tilt',rows[5]?.facts?.tilt]]) if(v) m[k]={v,at};
    const q=frame?.pack?.analysis?.queue, r=q?.result, p=s.pos;
    if(p && q?.held===true && q.k===p.strike+'|'+p.rr && q.qty===p.qty && Number.isFinite(r?.buyFee) && Number.isFinite(r?.sellFees))
      m.cost={rs:Math.round((r.buyFee+r.sellFees)*100)/100,sell:Math.round(r.sellFees*100)/100,points:Math.round((r.buyFee+r.sellFees)/p.qty*100)/100,even:r.basisKind==='account'&&r.even>0?r.even:null,est:r.fillIn!=='sweep',
        basis:['sweep','touch','ltp'].includes(r.fillIn)?r.fillIn:null};   // even: the sale price that gives the money back; est: bought at the best offer, not at a walk through the visible ones;
        // basis (row 151): which price PAID is. sweep: the order book's offers for the whole quantity; touch: the best offer; ltp: the signal price, no quote; null: not said
    // docs/194 row 137: without a trade, what getting in and out of the shown option now would cost: the observer's walk through the
    // offers and the bids for the whole quantity, charges both ways. Only from a packet as fresh as the page asks of every figure
    // of the observer; the card prints it in the place of "No money in a trade".
    else if(!p){
      const pk=frame?.pack, c=pk && Number.isFinite(pk.at) && pk.at<=at && at-pk.at<=LEND_S ? pk.analysis?.rows?.find?.(x=>x?.k===a.strike+'|'+a.side) : null;
      m.cost=c && Number.isFinite(c.netRs) && c.netRs<0 && c.q>0 ? {inOut:Math.round(-c.netRs*100)/100,units:c.q} : null;
    }
    return m;
  }
  // Flat: the at-the-money call and put. The one shown changes at once for a clear lead (15 points), else after 10 s.
  function remember() {
    fault=false;
    const s=state;
    if(!s?.pos) stockTrack=null;
    // Always from this tab's own reading. The fold may show the observer's in its place for a second; a total that
    // followed it would jump between two histories.
    if(!frame || !own || !s || !model?.callShares) return;
    if(coldAt==null || s.published_s<coldAt)coldAt=s.published_s;
    // Both sides share the publication clock. Time spent looking at a different strike isn't a data gap.
    if(lastRead!=null && s.published_s-lastRead>3) resumed=s.published_s;
    if(lastRead==null || s.published_s>lastRead || lastRead-s.published_s>5) lastRead=s.published_s;
    if(s.pos){ pick=null; shownAt=null; note(own.current); shelve(s.published_s); return; }
    const option=(k,rr)=>own.candidates?.get(`NIFTY|OPT|${s.w0}|${k}|${rr}`);
    // From the signal to its purchase: the option of the signal, wherever it lies, with its own score.
    const called=s.pos_pending?.key?own.candidates?.get(s.pos_pending.key):null;
    if(called){
      const o=option(called.strike,called.side==='CE'?'PE':'CE'); note(called); if(o) note(o);
      pick={side:called.side,strike:called.strike,since:null,other:o?{side:o.side,strike:o.strike}:null}; shelve(s.published_s); return;
    }
    // Between two strikes the nearest one changes every few seconds: the one shown follows after ten, at once when it is two away.
    if(shownAt==null || !option(shownAt,'CE') && !option(shownAt,'PE') || Math.abs(s.atm-shownAt)>=100){ shownAt=s.atm; awaySince=null; }
    else if(s.atm===shownAt) awaySince=null;
    else if((awaySince??=s.published_s)<=s.published_s-10){ shownAt=s.atm; awaySince=null; }
    const near=rr=>[own.current,own.other].find(v=>v?.side===rr && v.strike===shownAt) || option(shownAt,rr) || [own.current,own.other].find(v=>v?.side===rr);
    const both={CE:near('CE'),PE:near('PE')}, mem={}, at=s.published_s;
    for(const rr of ['CE','PE']) if(both[rr]) mem[rr]=note(both[rr]);
    const total=rr=>mem[rr]?.at===mem[rr]?.seen && Number.isFinite(mem[rr]?.call?.total) ? mem[rr].call.total : -Infinity;
    const best=total('PE')>total('CE')?'PE':'CE';
    let rr=pick?.side, since=null;
    if(!rr || !both[rr]) rr=both[best]?best:both.CE?'CE':'PE';
    else if(best!==rr && total(best)>total(rr)){
      since=pick.since??at;
      if(total(best)-total(rr)>=15 || at-since>=10){ rr=best; since=null; }
    }
    const v=both[rr], o=both[rr==='CE'?'PE':'CE'];
    pick=v?{side:rr,strike:v.strike,since,other:o?{side:o.side,strike:o.strike}:null}:null;
    shelve(at);
  }
  const signOf=x=>x>.05?'with':x<-.05?'against':'neither';
  // Reuse the expanded panel's purchase-checked member classifier. This is
  // display context only, separate from the broader "Other books" score.
  // Capture once per state publication, never on a price repaint.
  let peerStrip=null;
  function conductorPeers(s) {
    const p=s?.pos;
    if(!p || p.mark_stale || s.champion!=='conductor')return null;
    try {
      const group=model?.peerView?.(s);
      if(!group || !['complete','partial'].includes(group.state) || group.src!==p.src ||
         !Array.isArray(group.rows) || !group.rows.length || group.rows.length!==group.expected)return null;
      const rows=group.rows.map(r=>{
        const label={for:'In favour',against:'Against',neutral:'Neutral',unavailable:'Unavailable'}[r.state];
        const position=r.pending?'pending':r.rr?r.strike+' '+(r.rr==='CE'?'CALL':'PUT'):'';
        return Object.freeze({tone:r.state,text:[label,model.bookName(r.book),position].filter(Boolean).join(' · ')});
      });
      // Same fill token as ApexTrade. An insight event can reach the card
      // before its replacement trade frame on a source/plan transition.
      const purchase=JSON.stringify([p.key,p.t_in,p.trigger_t,p.src,p.source_instance,p.exit_plan]);
      return Object.freeze({at:s.published_s,src:p.src,key:p.key,fill:p.t_in,units:p.qty,purchase,
        declared:group.declared,rows:Object.freeze(rows)});
    } catch { return null; }
  }
  function viewNow() {
    const s=state, p=s?.pos||null, now=clockNow(), closed=s?.phase==='CLOSED'||s?.feed==='DONE';
    const bad=!!p && !!(p.unresolved||p.adjustment||p.stale), leg=p?{strike:p.strike,side:p.rr}:pick;
    let key=null; try { key=s&&leg?model.steadyKey(s,leg):null; } catch { key=null; }
    let m=closed||bad||!key?null:memory.get(key); if(m && m.at-now>5) m=null;
    const has=Number.isFinite(m?.at);
    const age=at=>Number.isFinite(at)&&Number.isFinite(now)?Math.max(0,now-at):null, old=has?age(m.at):null;
    const state1=closed?'none':!has?(fault?'failed':'waiting'):old==null||old>OLD_S?'old':paused||old>5?'paused':'live';
    const enough=has && m.call.n>=callCfg.min, said=enough?m.said:null, fresh=has&&old!=null&&old<=5;
    const why=typeof paused==='string'?paused.replace(/^(Scores|State updates) paused · /,'').replace(/^data guard · .*/,'data check'):'';
    let line='';
    if(closed) line='session closed';
    else if(bad) line='position not verified';
    else if(!has) line=why||'waiting for the first answers';
    else if(state1!=='live') line=why||'no new answer';
    else if(!enough) line='';
    else if(m.moved && m.seen-m.moved.at<=MOVED_S){
      const list=m.moved.left.length?m.moved.left:m.moved.joined;
      line=whole(m.moved.by)+': '+(m.moved.left.length&&m.moved.joined.length?'answers changed':(list.length===1?list[0]:list.length+' answers')+(m.moved.left.length?' left':' joined'));
    }
    const rows=NINE.map(([id,name,what])=>{
      const base={id,name,points:null,value:null,state:'waiting',ageMs:null,counted:false,from:null,waitS:null,say:what};
      if(closed || s && !p && NOT_FLAT.has(id)) return {...base,state:'none'};
      if(m?.idle?.includes(id)) return {...base,state:'none',say:what+' · shown elsewhere, not counted in the total'};
      const r=has?m.rows.get(id):null, counted=!!r && r.at===m.at;
      const hint=m?.hints?.[id];
      if(hint && state1==='live'){
        if(hint[0])base.hint=hint[0];
        base.say=(hint[0]?what+'. ':'')+hint[1]+(r && !counted?' Earlier reading shown separately.':'');
      }
      if(id==='evidence' && !counted && !paused && m?.due>now) base.waitS=Math.ceil(m.due-now);
      if(!r) return base.waitS==null?base:{...base,say:base.say+' · first answer in about '+base.waitS+' s'};
      const a=age(r.read??r.at);
      return {...base,points:r.points,value:Math.round(r.x*1000)/1000,state:counted&&state1!=='old'?state1:'old',ageMs:a==null?null:Math.round(1000*a),counted,from:r.from||null,
        say:base.say+(counted?' · ':' · previously ')+{with:'for this option',against:'against this option',neither:'no side'}[signOf(r.x)]+(r.from?' · read by the observer until this tab has its own history':'')};
    });
    const mem=x=>x?{...x.v,ageMs:age(x.at)==null?null:Math.round(1000*age(x.at))}:null;
    // K2-8: the words stand for a minute after their last reading, so they carry their own age (the total beside them may be fresh).
    const said1=(k,none)=>{const on=has&&old<=OLD_S&&m.lines[k]&&age(m.lines[k].at)<=OLD_S, a=on?age(m.lines[k].at):null;
      return {line:on?m.lines[k].v:none,ageMs:a==null?null:Math.round(1000*a)};};
    const cash=typeof s?.now==='string' && s.now.slice(11,16)>='15:30';
    const track=p && !cash && state1==='live' && stockTrack?.key===key ? stockTrack:null;
    const event=track?.event, drivers=stockDrivers(track,now);
    const ours=!!saleView && !!p && !p.unresolved && !p.adjustment && !closed && saleFrame===s;
    const saleAge=ours&&Number.isFinite(saleView.at)?bidNow(s)-saleView.at:null;
    const shownSale=ours?{...saleView,ageMs:saleAge==null?null:Math.ceil(1000*saleAge)}:null;
    if(shownSale?.state==='live' && (!Number.isFinite(saleAge)||saleAge<0||saleAge>model.SALE.fresh_s)){
      shownSale.state='old';shownSale.net=null;shownSale.reason='Depth out of date';
    }
    const o=!p&&!closed&&pick?.other?memory.get(model.steadyKey(s,pick.other)):null, oFresh=o&&Number.isFinite(o.at)&&age(o.at)<=5;
    return Object.freeze({key:closed||bad?null:key,held:!!p,fill:Number.isFinite(p?.t_in)?p.t_in:null,strike:leg?.strike??null,side:leg?.side??null,
      expiry:p?.expiry||s?.w0||null,at:has?m.at:null,ageMs:old==null?null:Math.round(1000*old),state:state1,
      total:has?one(m.call.total):null,shown:has?whole(m.share.total):'–',
      word:!has||state1==='old'?'':said?said.badge:'TOO FEW ANSWERS',tone:said&&fresh?words[said.bucket]||'none':'none',
      answered:has?m.call.n:m?.part?.[0]??0,possible:has?m.call.of:m?.part?.[1]??(p?NINE.length:NINE.length-NOT_FLAT.size),thin:has?!!m.depth?.thin:false,note:line,
      lo:has&&m.depth?one(m.depth.lo):null,hi:has&&m.depth?one(m.depth.hi):null,
      rows,sale:shownSale,
      cost:has&&m.cost&&(p?m.cost.rs!=null:m.cost.inOut!=null&&state1==='live')?m.cost:null,avwap:has&&m.steps?m.steps.map(x=>({label:x.label,state:x.state})):[],
      stocks:said1('stocks',closed||cash?'Cash market closed at 15:30':'Waiting for the stocks'),queue:said1('queue',closed?'Session closed':'Waiting for order changes'),
      ...(event && now>=event.at && now<=event.validUntil ? {stockEvent:{...event,ageMs:Math.round(1000*(now-event.at))}}:{}),
      ...(drivers?{stockDrivers:drivers}:{}),
      ...(p && peerStrip && !paused && !bad && !closed ? {peers:peerStrip}:{}),
      levels:has?mem(m.levels):null,oi:has?mem(m.oi):null,tilt:has?mem(m.tilt):null,
      other:oFresh?{strike:pick.other.strike,side:pick.other.side,shown:whole(o.share.total),word:o.call.n>=callCfg.min?o.said.badge:'TOO FEW ANSWERS',tone:o.call.n>=callCfg.min?words[o.said.bucket]||'none':'none'}:null});
  }
  // Tells the card. On every change, and once a second while what is shown is growing old.
  function announce() {
    try {
      const v=viewNow(), quiet=JSON.stringify(v,(k,x)=>k==='ageMs'||k==='at'?undefined:x)+(v.state==='live'?v.at:Math.floor((v.ageMs??0)/1000));
      if(quiet===told) return;
      told=quiet;
      if(typeof document.dispatchEvent==='function' && typeof CustomEvent==='function') document.dispatchEvent(new CustomEvent('apex:view',{detail:v}));
    } catch(err) { console.warn('Live view unavailable',err); }
  }
  // Old tab journals also contain the six weighted contributions. Only use
  // the frozen values, never the current balance or the trade result.
  function journalWord(e) {
    if(e.gradeVersion===2)return e.grade+(e.pending?' · setup pending':e.counter?' · setup opposes':'');
    const x=model.recordedDirection?.(e);
    return x && e.grade==='Mixed'?model.directionWord(x)+' · strict grade Mixed':model.gradeWord(e.grade);
  }
  function entryReading(e) {
    if(e.score!=null) return tag(e.score)+' '+esc(journalWord(e));
    if(!Array.isArray(e.factors) || e.factors.length!==6 || !e.factors.some(Number.isFinite)) return esc(e.grade);
    const net=e.factors.reduce((sum,p)=>sum+(Number.isFinite(p)?p:0),0);
    return `<b class="ins-partial">${sig(net)} pts observed</b> · Grade withheld`;
  }
  function awaiting(r) {
    if(/failed|missing\.|outside ATM/i.test(r.reason))return r.reason;
    if(r.id==='stocks' && r.reason.startsWith('Waiting for matched')) return 'Need 1m pair';
    if(r.id==='flow') return r.reason==='Building queue history'?'Need 10s history':'Need matched depth';
    if(r.id==='position' && r.reason==='One chain only') return 'Need next chain';
    if(r.id==='structure') return r.reason.startsWith('Waiting for a confirmed price retest')?
      'Awaiting retest':'Need fresh prices';
    if(r.id==='sellers' && r.reason==='Need matched wings') return 'Need 1m pair';
    return 'Unavailable';
  }
  function swingTable(m) {
    if (!m.swings) return '';
    const cell=p=>p ? `<td>${p.line.toFixed(2)}<small>${esc(p.t)} → ${esc(p.known)}</small></td>`
      : '<td class="ins-wait">—</td>';
    const rows=Object.values(m.swings.rows);
    const body=rows.map(r=>{
      const pending=r.minutes==null ? 'Waiting for samples' :
        r.minutes<5 ? `${r.minutes}/5 complete minutes` : 'No confirmed swing';
      const values=r.high||r.low ? cell(r.high)+cell(r.low) : `<td colspan="2" class="ins-wait">${pending}</td>`;
      return `<tr${r.name===m.selected?' class="ins-focus"':''}><th scope="row">${esc(r.name)}<small>${esc(r.role)}</small></th>${values}</tr>`;
    }).join('');
    const count=rows.filter(r=>r.high||r.low).length;
    return `<table class="ins-avwap ins-swings"><caption>Option swing AVWAP · ₹ · through ${esc(m.swings.through)} · ${count}/${rows.length} with a confirmed swing`+
      `<small>Pivot → confirmation · one-second samples can miss brief highs or lows.</small></caption>`+
      '<thead><tr><th scope="col">Contract</th><th scope="col">From high</th><th scope="col">From low</th></tr></thead>'+
      `<tbody>${body}</tbody></table>`;
  }
  function matrix(m) {
    if (!m?.rows?.length) return '';
    const date=d=>esc(String(d).slice(5).split('-').reverse().join('/'));
    const price=v=>Number.isFinite(v)&&v>0?v.toFixed(2):'—';
    const body=m.rows.map(([name,...values])=>
      `<tr${name===m.selected?' class="ins-focus"':''}><th scope="row">${esc(name)}</th>`+
      values.map(v=>`<td>${price(v)}</td>`).join('')+'</tr>').join('');
    return `<table class="ins-avwap"><caption>09:15 anchors · Future ${esc(m.future||'—')} · Options ${esc(m.expiry||'—')} · ₹</caption>`+
      `<thead><tr><th scope="col">Contract</th><th scope="col">Today</th><th scope="col">${date(m.previous)}</th><th scope="col">${date(m.second)}</th></tr></thead><tbody>${body}</tbody></table>`+swingTable(m);
  }
  function contributions(r) {
    const b=r.breakdown;
    if(!b) return '';
    const pts=n=>Number.isFinite(n)?`<b class="ins-${tone(n)}">${sig(n)}</b>`:'—';
    const leg=(k,v)=>`<td>${pts(v?.points)}<small>${k}</small></td>`;
    const rows=b.pairs.map(p=>{
      const seq=Number.isFinite(p.sequence)?p.sequence*(b.pairBudget||1):null;
      const total=p.call || p.put ? (p.call?.points||0)+(p.put?.points||0)+(seq||0) : null;
      const focus=r.matrix?.selected===(b.side==='CE'?p.ce:p.pe)+' '+b.side;
      return `<tr${focus?' class="ins-focus"':''}><th scope="row">${p.label}</th>${leg(p.ce,p.call)}${leg(p.pe,p.put)}`+
        `<td>${pts(seq)}</td><td>${pts(total)}</td></tr>`;
    }).join('');
    const f=b.future;
    return `<table class="ins-avwap ins-contributions"><caption>AVWAP points for the ${b.side==='CE'?'call':'put'} · ${number(b.covered)} of 15 covered`+
      `<small>Strike below each reading · 15/5/1 counts once per pair${b.pairBudget>1?' · 2 points per confirmed pair':''}${b.through?' · through '+esc(b.through):''}</small></caption>`+
      '<thead><tr><th scope="col">Pair</th><th scope="col">Call</th><th scope="col">Put</th><th scope="col">15/5/1</th><th scope="col">Net</th></tr></thead>'+
      `<tbody>${rows}<tr><th scope="row">Futures</th><td colspan="3">Open ${pts(f?.open)} · Swing ${pts(f?.swing)}</td><td>${pts(f?.points)}</td></tr>`+
      `<tr><th scope="row">Total</th><td colspan="3">For ${sig(Math.max(0,r.points)+r.overlap)} · Against ${sig(-Math.max(0,-r.points)-r.overlap)}</td><td>${pts(r.points)}</td></tr></tbody></table>`;
  }
  // The small picture on a card. `r` is the row of insight-model.js; its words stand in the card's own line.
  function figure(r) {
    const f=r.facts, box=(h,say,inner)=>`<svg viewBox="0 0 230 ${h}" role="img" aria-label="${esc(say)}"><title>${esc(say)}</title>${inner}</svg>`;
    if(r.id==='structure' && f?.ruler){
      const x=f.ruler, dot=(v,y)=>v?`<circle cx="14" cy="${y}" r="6" class="${v.tested?'on':'off'}"/><text x="30" y="${y+5}">${esc(Math.round(v.at))} · ${Math.round(v.away)} away${v.tested?'':' · untested'}</text>`:`<text x="30" y="${y+5}">no level near</text>`;
      return box(84,x.line+'. Solid dot: tested. Hollow dot: not tested yet.',`<line x1="14" y1="12" x2="14" y2="72" class="ax"/>${dot(x.above,12)}<line x1="4" y1="42" x2="24" y2="42" class="px"/><text x="30" y="47">${esc(x.price.toFixed(1))} now</text>${dot(x.below,72)}`);
    }
    if(r.id==='position' && f?.oi){
      const x=f.oi, top=Math.max(Math.abs(x.calls),Math.abs(x.puts),1), lakh=n=>(n>0?'+':n<0?'−':'')+(Math.abs(n)/1e5).toFixed(1)+' L';
      const bar=(n,y,c,label)=>{const w=Math.abs(n)/top*45;return `<text x="0" y="${y+11}">${label}</text><rect x="${n<0?95-w:95}" y="${y}" width="${w.toFixed(1)}" height="12" class="${c}"/><text x="150" y="${y+11}">${lakh(n)}</text>`;};
      return box(44,x.line,`<line x1="95" y1="0" x2="95" y2="42" class="ax"/>${bar(x.calls,3,'c','Calls')}${bar(x.puts,26,'p','Puts')}<circle cx="218" cy="21" r="5" class="${x.ageS>90?'late':'fresh'}"/>`);
    }
    if(r.id==='sellers' && f?.tilt){
      const w=f.tilt.way, lean=d=>`<line x1="20" y1="${20+d}" x2="90" y2="${20-d}" class="bar"/>`;
      return box(40,f.tilt.line,`<path d="M55 22 l-7 14 h14 z" class="on"/>${w==='split'?lean(9)+lean(-9):lean(w==='for'?9:w==='against'?-9:0)}<text x="104" y="25">${{split:'unclear',level:'level',for:'your way',against:'against'}[w]}</text>`);
    }
    return '';
  }
  // Badges first, then bounded tables. Every value is escaped. A factor
  // supplies these beside its reading. They never feed back into a score.
  // The owner's AVWAP sequence as four lights. A shape and a word go with each colour.
  const STEP={pass:['met','✓','passed'],fail:['bad','✗','failed'],wait:['need','○','waiting'],blind:['','?','cannot be seen']};
  function lights(list) {
    if(!Array.isArray(list)||!list.length)return '';
    return '<span class="ins-badges ins-steps">'+list.slice(0,4).map(x=>{
      const [tone,sign,word]=STEP[x?.state]||STEP.blind;
      return `<span class="${tone}" title="${esc(x.label+' · '+word)}" aria-label="${esc(x.label+' '+word)}">${sign} ${esc(x.label)}</span>`;
    }).join('')+'</span>';
  }
  function factsHtml(f,said=[]) {   // said: sentences already standing above; a badge does not repeat them
    if(!f || typeof f!=='object') return '';
    const tones={plus:'met',minus:'bad',need:'need',quiet:'quiet'};
    const cell=v=>v==null||v===''?'—':typeof v==='number'?(Number.isFinite(v)?String(+v.toFixed(2)):'—'):String(v).slice(0,120);
    const badges=Array.isArray(f.badges)?f.badges.slice(0,10).filter(b=>b&&b.text&&!said.includes(String(b.text))).map(b=>
      `<span class="${tones[b.tone]||'quiet'}">${esc(String(b.text).slice(0,72))}</span>`).join(''):'';
    const tables=Array.isArray(f.tables)?f.tables.slice(0,6).filter(t=>t&&Array.isArray(t.head)&&Array.isArray(t.rows)).map(t=>
      `<table class="ins-avwap ins-facts"><caption>${esc(String(t.title??'').slice(0,160))}`+
      (t.note?`<small>${esc(String(t.note).slice(0,320))}</small>`:'')+'</caption><thead><tr>'+
      t.head.slice(0,12).map(h=>`<th scope="col">${esc(h)}</th>`).join('')+'</tr></thead><tbody>'+
      t.rows.slice(0,60).map(row=>'<tr>'+(Array.isArray(row)?row:[]).slice(0,12).map((v,j)=>
        j?`<td>${esc(cell(v))}</td>`:`<th scope="row">${esc(cell(v))}</th>`).join('')+'</tr>').join('')+
      '</tbody></table>').join(''):'';
    return (badges?`<div class="ins-badges">${badges}</div>`:'')+tables;
  }
  // K4-8: an opened row lost its tables whenever its reading was missing for a moment, and the text below jumped away.
  // The tables that the last reading had and this one has not stay at the end of the row, under a line that gives their
  // time, for the same option and the same trade only. The heading above says that the row has no reading now; a row
  // that has a reading never shows anything but its own.
  const keptTables=new WeakMap();
  const tablesIn=html=>html.split(/(?=<table)/).filter(t=>t.startsWith('<table')).map(t=>t.slice(0,t.indexOf('</table>')+8));
  const tableName=t=>/<caption>([^<]*)/.exec(t)?.[1]||'';
  function explain(target,r,heading) {
    // A new mark need not destroy the minute tables, and a changed AVWAP
    // need not replace the adjacent support and resistance column.
    set(target,'<div></div><div></div><div></div><div></div><div></div>');
    const [lead,facts,points,charts,items]=target.children;
    // The heading already says "Unavailable". Every sentence stands once.
    const said=[...new Set([r.detail,r.reason])].filter(x=>x && !/^unavailable\.?$/i.test(x));
    const now=[factsHtml(r.facts,said),contributions(r),matrix(r.matrix),r.items.length?`<ul>${r.items.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:''];
    const key=paintedFor?.key, kept=keptTables.get(target);
    let old='';
    if(r.quality) keptTables.set(target,{key,clock:frame?.current?.clock,html:now.join('')});
    else if(key && kept?.key===key) {
      const have=new Set(tablesIn(now.join('')).map(tableName)), lost=tablesIn(kept.html).filter(t=>!have.has(tableName(t)));
      if(lost.length) old=`<div class="ins-meta"><i class="ins-aged">${kept.clock?'Snapshot of '+esc(kept.clock)+' IST':'Earlier snapshot'} · no usable reading since</i></div>`+lost.join('');
    }
    set(lead,heading+said.map(x=>`<p>${esc(x)}</p>`).join(''));
    set(facts,now[0]);
    set(points,now[1]);
    set(charts,now[2]);
    set(items,now[3]+old);
  }
  function levelSummary(r){
    if(r.id!=='structure')return '';
    const g=r.facts?.gaps, rr=frame?.current?.side;
    const budget=g?'<p>Uncovered · prices missing '+number(g.missing)+' · untested '+number(g.untested)+' · limited tests '+number(g.shallow)+' pts</p>':'';
    const v=window.ApexExtremes?.view(srData,rr);
    if(!v)return budget;
    const mark=(label,m)=>`<p><strong>${label} ${tag(m.value)}</strong> · ${esc(m.clock)} IST · spot ${srPrice(m.spot)} · futures ${srPrice(m.fut)} · ${sig(m.points)} pts on ${pct(100*m.quality)} covered</p>`;
    return budget+`<div class="ins-meta">Day · ${rr==='PE'?'put view, signs reversed':'call view'} · 09:15 – 15:00 IST</div>`+
      mark('High',v.high)+mark('Low',v.low);
  }
  function detail(card,r) {
    try { explain(card.lastElementChild,r,`<div class="ins-meta">${r.quality?`Reading ${sig(r.value)} · Quality ${pct(100*r.quality)} · ${sig(r.points)} of ${r.budget} points`:`Unavailable · ${r.budget} points held back`}</div>`+levelSummary(r));
    } catch { set(card.lastElementChild,'Detail unavailable · invalid input.'); }
  }
  function ledger(split,score) {
    if(!Array.isArray(split) || split.length!==factors.length ||
       !split.every(row=>Array.isArray(row) && row.length===3 && row.every(Number.isFinite))) return '';
    const totals=[0,0,0];
    const line=(name,[p,n,q],cap)=>`<tr><th scope="row">${esc(name)}</th>`+
      `<td>${q?tag(p):'—'}</td><td>${q?tag(-n):'—'}</td><td>${number(Math.max(0,cap-q))}</td><td>${q?tag(p-n):'—'}</td></tr>`;
    const body=split.map((row,i)=>{
      row.forEach((v,j)=>totals[j]+=v);
      return line(factors[i],row,model.budgets[i]);
    }).join('');
    return `<table class="ins-avwap ins-ledger"><caption>${score==null?'Observed balance only · score withheld':'Market evidence · weighted points'}`+
      '<small>Opposing readings cancel in the net. Neutral evidence is covered. Missing points stay unused.</small></caption>'+
      '<thead><tr><th scope="col">Factor</th><th scope="col">For</th><th scope="col">Against</th><th scope="col">Missing</th><th scope="col">Net</th></tr></thead>'+
      `<tbody>${body}</tbody><tfoot>${line('Total',totals,100)}</tfoot></table>`;
  }
  function showLedger() {
    if(!frame || !el('insLedger').open) return;
    const a=frame.current;
    set(el('insLedgerBody'),ledger(model.split(a.rows),a.score));
  }
  function entryVerdict(e){
    if(e.gradeVersion===2&&e.score!=null){
      const reason=e.grade==='Well supported'?'Evidence favoured the option at entry.':
        e.grade==='Poorly supported'?'Evidence opposed the option at entry.':'The evidence was mixed at entry.';
      return reason+(e.counter?' The chart setup opposed the balance.':e.pending?' The exact chart setup was unconfirmed.':'')+
        ' The outcome does not revise this assessment.';
    }
    const x=e.levelRoom&&model.recordedDirection?.(e);
    if(x && (e.grade==='Mixed'||e.score==null) && (x.direction==='for'||x.direction==='against'))
      return (x.direction==='for'?'Evidence favoured this option':'Evidence opposed this option')+
        ' before entry. '+(e.score==null?'Strict grade unavailable.':'Strict grade Mixed.')+
        (e.pending?' The exact chart setup was unconfirmed.':'');
    if(e.score==null)return 'Insufficient evidence to judge this entry.';
    if(e.grade==='Well supported')return 'Supported at entry. A subsequent loss does not change that reading.';
    if(e.grade==='Poorly supported')return 'Opposed at entry. A subsequent win does not resolve that conflict.';
    return 'No clear side at entry. No decisive confirmation in the captured evidence.';
  }
  function history() {
    if(!review.open || !state) return;
    const logs=frame?.reviews || (typeof state.now==='string' && Array.isArray(state.trades)
      ? (calc?.review(state)||[]).filter(r=>!r.held) : []);
    const basisWord={sweep:'order book',touch:'best price',ltp:'no quote'};
    // One line per stage that was actually captured. A missing stage is named.
    const stageLine=(st,isHeld)=>{
      if(!st) return '<p class="ins-stages">Fill, exit-decision and close readings were not captured for this trade in this tab.</p>';
      // docs/183 C-03. A gap is shown as a gap, a late first look under its
      // real name, and an amended reading beside the original.
      const also=x=>(Array.isArray(x.also)?x.also:x.also?[x.also]:[]).map(v=>' · '+(v.capturedBy==='observer'?'observer':'tab')+' saw '+sig(v.net)+' at '+esc(v.clock)).join('');
      const one=(label,x,extra='')=>!x?`<span class="ins-wait"><i>${label}</i> not captured</span>`:
        x.gap?`<span class="ins-wait"><i>${label}</i> no reading · ${esc(x.note||'gap')}${x.reason?' · '+esc(x.reason):''}</span>`:
        `<span><i>${label}</i> ${esc(x.clock)} · ${x.coverage>=thin||x.score!=null?sig(x.net)+' pts on ':'thin · '}${number(x.coverage)} covered${x.score!=null?' · '+esc(journalWord(x)):''}`+
        `${Number.isSafeInteger(x.qty)&&Number.isSafeInteger(x.bidQty)?' · bid '+x.bidQty+'/'+x.qty:''}${x.mark_stale?' · stale mark':''}${extra}${x.wasGap?' · filled from the '+(x.capturedBy==='observer'?'observer':'tab'):''}${also(x)}</span>`;
      const secs=n=>Number.isFinite(n)?number(n)+' s':'—';
      const d=st.decision, c=st.close;
      return '<p class="ins-stages">'+
        (st.fill?one('Fill',st.fill,' · '+secs(st.fill.lag)+' after the fill'):
          st.first?one('First seen',st.first,' · '+secs(st.first.lag)+' after the fill, not a fill reading'):one('Fill',null))+
        (st.verified?one('First numeric',st.verified,' · '+secs(st.verified.lag)+' after fill'):'')+
        one(d?.source==='pressure signal'?'Pressure signal':'Exit decision',d,d&&!d.gap?' · '+secs(d.age)+' before the decision ('+esc(d.source||'')+')':'')+
        (isHeld?'':one('Close',c,c&&!c.gap?' · '+secs(c.age)+' before the sale':''))+'</p>';
    };
    const html=logs.map(({entry:e,trade:t,held,stages:st})=>{
      // Two price bases, never merged: the source book's prices before charges,
      // and (from the true-fill day) the account's own fills after charges.
      const gross=Number.isFinite(t.pnl_rs)?`${rupees(t.pnl_rs)} at the book’s prices before charges`:'';
      const net=t.true_fill&&Number.isFinite(t.net_rs)?`${rupees(t.net_rs)} after charges · buy ${basisWord[t.fill_in]||'unknown'} · sell ${basisWord[t.fill_out]||'unknown'}`+
        (t.unpriced?' · a leg had no quote':'')+([t.fill_in_why,t.fill_out_why].filter(Boolean).length?' ('+esc([t.fill_in_why,t.fill_out_why].filter(Boolean).join('; '))+')':''):'';
      const money=t.true_fill?t.net_rs:t.pnl_rs;
      const closed=Number.isFinite(money)?`${money>0?'Win':money<0?'Loss':'Flat'} · ${[net,gross].filter(Boolean).join(' · ')}`:['Result unavailable',gross].filter(Boolean).join(' · ');
      return `<article><div><strong>${esc(t.time_in)} · ${leg(t.strike,t.rr)} · ${esc(name(t.src))}</strong>
        <span>${held?'Holding':closed}</span></div>`+stageLine(st,held)+
        (e?`<p>${entryReading(e)} · ${e.capturedBy==='observer'?'Session observer':'Tab'} · ${esc(e.clock)} · ${number(e.lead)} s before trigger · estimated ${esc(e.qty??'—')} units</p>
          <p>${esc(entryVerdict(e))}${e.revisedFrom?' Revised pre-trigger capture · earlier '+esc(e.revisedFrom.clock)+' '+esc(model.gradeWord(e.revisedFrom.grade))+' from '+esc(e.revisedFrom.capturedBy)+'.':''}</p>${commentary(e.text)}${e.split?'<details><summary>Points at entry</summary>'+ledger(e.split,e.score)+'</details>':''}`:'<p>Entry evidence unavailable. No valid matching pre-trigger observation was captured.</p>')+'</article>';
    }).join('');
    // What the word was at each purchase, and how those trades ended, stands here all day.
    set(el('insHistory'),recordLine(state)+(paused?'<p>Last reported closed trades only. Current conditions are unavailable.</p>':'')+
      `<p>Entry grades use the latest verified matching observation up to 1.25 seconds before the trigger. This tab shows up to 25 closed trades. Estimated all-in quantities use that ask. A result never changes a grade: process and outcome are judged separately. From 23 Dec the account’s result is shown after charges at its own fills, beside the source book’s price-only figure.</p>`+
      (html||'<p>No matching trades reported yet.</p>'));
  }
  function changes(a,e) {
    if (!Array.isArray(e.factors) || e.factors.length!==a.rows.length) return '';
    const moved=[],lost=[],added=[];
    a.rows.forEach((r,i)=>{
      const prior=e.factors[i];
      if (Number.isFinite(prior) && !r.quality) lost.push(r.label);
      else if (!Number.isFinite(prior) && r.quality) added.push(r.label);
      else if (r.quality && Math.abs(r.points-prior)>=.1) moved.push([r.label,r.points-prior]);
    });
    moved.sort((x,y)=>Math.abs(y[1])-Math.abs(x[1]));
    const lead=moved[0];
    const lines=[lead && `Largest point change (includes coverage changes) · ${lead[0]} ${sig(lead[1])} pts`,
      lost.length && `Now unavailable · ${lost.join(', ')}`, added.length && `New coverage · ${added.join(', ')}`];
    return lines.filter(Boolean).map(v=>`<div>${esc(v)}</div>`).join('');
  }
  function sideDetail() {
    if(!watch.open || !frame) return;
    const v=frame.current, parent=el('insAnchors');
    set(parent,'<div></div><div></div>');
    [v.rows[0],v.rows[4]].forEach((r,i)=>explain(parent.children[i],r,
      `<strong>${r.label} · ${leg(v.strike,v.side)} ${tag(r.value)}</strong>`));
    const m=v.rows[3].levels;
    const group=(label,arr)=>arr.length?arr.map(r=>`<tr><th scope="row">${label} ${r.strike}</th><td>${r.ce}</td><td>${r.pe}</td><td>${sig(r.delta)}</td></tr>`).join('')
      :`<tr><th scope="row">${label}</th><td colspan="3">No matched strikes</td></tr>`;
    if(el('insPositioning')) set(el('insPositioning'),m?
      `<table class="ins-avwap"><caption>Largest combined OI · ${esc(m.expiry)} · reference ${number(m.ref)} at receipt · ${m.age}s old. Up to three per side in the 21-strike band. Change since the last matched update. No writer attribution or added points.</caption>
      <thead><tr><th>Strike</th><th>Call OI</th><th>Put OI</th><th>Δ total</th></tr></thead>
      <tbody>${group('Above',m.above)}${group('Below',m.below)}</tbody></table>`:'<p>OI levels unavailable · waiting for a valid current-expiry chain.</p>');
  }
  function checks(a) {
    const enough=a.coverage>=75;
    const gap=75-a.coverage;
    const qty=Number.isSafeInteger(a.qty)&&a.qty>0?a.qty:null;
    const depth=Number.isFinite(a.bidQty)?a.bidQty:null;
    const sweep=a.sizeBasis==='sweep';
    const complete=sweep && a.exitVerdict==='sweep';
    const size=depth!==null && qty!==null && (sweep ? complete && depth>0 || a.exitVerdict==='top' && depth>=qty : depth>=qty);
    const pill=(label,ok)=>`<span class="${ok?'met':'need'}">${esc(label)}</span>`;
    // K4-5: it read "Need 31 more coverage pts" and "Coverage ≥ 75 (grade needs more)"
    return pill(enough?'75 of 100 points answered, or more':`${gap<.01?'Under 0.01':Number(gap.toFixed(2))} more points needed for a score`,enough)+
      pill(a.flowReady?'10s flow matched':'Need matched 10s flow',a.flowReady)+
      pill(sweep?`${complete?'Full sweep':size?'Quote':a.exitVerdict==='short'?'Depth short':'Full depth unknown'} · top bid ${depth??'—'} / ${qty??'—'} units`:`Top bid ${depth??'—'} / ${qty??'—'} units`,size)+
      (a.rows[1].observer && a.rows[1].observer!=='Streaming'?pill(a.rows[1].observer,false):'');
  }
  function basketRows() {
    const target=el('insBasketRows');
    if(!target || !frame || state.pos || !el('insBasket').open) return;
    let html='';
    for(const rr of ['CE','PE']) for(const [offset,role] of [[0,'ATM'],[1,'1 ITM'],[2,'2 ITM'],[-1,'1 OTM']]) {
      const k=state.atm+(rr==='CE'?-1:1)*offset*50;
      const a=Number.isFinite(k) && frame.candidates?.get(`NIFTY|OPT|${state.w0}|${k}|${rr}`);
      const label=leg(Number.isFinite(k)?k:null,rr);
      const selected=frame.current.side===rr && frame.current.strike===k;
      const name=a?`<button type="button" data-rr="${rr}" data-k="${k}" aria-pressed="${selected}">${label}</button>`:label;
      html+=`<tr${selected?' class="ins-focus"':''}><th scope="row">${name}<small>${role}</small></th>`+
        (a?`<td>${a.coverage>=thin||a.score!=null?tag(a.net):a.coverage?'thin':'—'}</td><td>${covered(a.coverage)}</td><td>${a.bidQty??'—'} / ${a.qty??'—'}</td><td>${a.score!=null?esc(a.grade==='Mixed'&&a.direction?model.directionWord(a):model.gradeWord(a.grade)):'Withheld'}</td>`:
        '<td colspan="4">No matching quote</td>')+'</tr>';
    }
    // Keep keyboard focus as prices update.
    const active=target.contains(document.activeElement)?document.activeElement.dataset:null;
    set(target,`<table class="ins-avwap"><caption>${esc(state.w0)} · ${esc(frame.current.clock)} · choose a premium to inspect. Same market inputs, contract-specific flow and all-in bid check. Observed points include partial evidence. No profit ranking.</caption>
      <thead><tr><th>Premium</th><th>Obs. pts</th><th>Covered</th><th>Bid / units</th><th>Grade</th></tr></thead><tbody>${html}</tbody></table>`);
    if(active?.rr && !target.contains(document.activeElement))
      Array.from(target.querySelectorAll('button')).find(b=>b.dataset.rr===active.rr && b.dataset.k===active.k)?.focus({preventScroll:true});
  }
  function expanded(){
    if(!frame)return;
    try { window.SessionPanel?.paint(state,frame); }
    catch { window.SessionPanel?.clear(); }
    // The six rows and the sentences are behind the fold: not built while it is closed.
    if(!main.open)return;
    if(fold?.open===false){history();return;}   // Entry review stands outside this fold
    const a=frame.current, e=frame.reviews.find(x=>x.held)?.entry;
    el('insOptions').hidden=!!state.pos;
    if(el('insBasket')) {
      // docs/194: on a purchase the table stays as it stood before the fill, dated and not clickable.
      el('insBasket').hidden=false;
      if(!state.pos){
        for(const b of el('insBasketRows')?.querySelectorAll?.('button')||[]) b.disabled=false;
        basketRows();
      }else if(!el('insBasketRows')._html) set(el('insBasketRows'),'<p>This page opened during the trade: no table from before it.</p>');
      else for(const b of el('insBasketRows')?.querySelectorAll?.('button')||[]) if(!b.disabled) b.disabled=true;
      if(state.pos) window.PanelState?.set(el('insBasket'),'none',{word:'before the buy',why:'Prices and readings as they stood before the purchase.'});
      else window.PanelState?.set(el('insBasket'),'live',{id:'flat'});
    }
    if(el('insRequirements')) set(el('insRequirements'),checks(a));
    if (!state.pos) {
      for(const b of el('insOptions').querySelectorAll('button')) b.setAttribute('aria-pressed',String(side===b.dataset.side));
      const allowed=strikes(state);
      const menu='<option value="">Follow ATM</option>'+allowed.map(k=>`<option value="${k}">${leg(k,side)}</option>`).join('');
      set(choice,menu);
      choice.value=strike==null?'':String(strike);
    }
    cards.forEach((c,i)=>{
      const r=a.rows[i], b=c.querySelector('b');
      text(b,sig(r.value)); b.className='ins-'+tone(r.value);
      const said=r.id==='structure'&&r.facts?.ruler?.line||r.face||r.scope, scope=said ? said+' · ' : '';
      const fig=c.querySelector('.ins-fig'), drawn=fig?figure(r):'';
      if(fig && (drawn || r.quality || !fig._html)) set(fig,drawn);
      // docs/187 item 8: seller pressure says what its zero means. Its arithmetic is unchanged.
      const rec6=r.facts?.record, split6=rec6 && (Math.round(rec6.sell_value_moving)||Math.round(rec6.sell_value_fixed));
      const state6=r.id!=='sellers' ? '' : !r.quality ? 'no data · ' : typeof r.value==='number' && Math.abs(r.value)<.005 ?
        (split6 ? 'unclear · two methods disagree · ' : 'no side · wing prices level · ') : '';
      text(c.querySelector('small'),plain(state6+scope+(r.quality ? `${sig(r.points)} pts · ${number(r.quality*r.budget)}/${r.budget} answered`:awaiting(r))));
      if(c.open) detail(c,r);
    });
    const contract=`${leg(a.strike,a.side)} · ${state.pos?.mark_stale?'Held · stale mark':state.pos?'Held':'Estimate'} · ${a.qty??'—'} units`;
    const balance=`<div class="ins-balance" aria-hidden="true"><i style="width:${a.n/2}%"></i><i style="width:${a.p/2}%"></i></div>`;
    const atEntry=state.pos?(e?`<div class="ins-diff">Pre-trigger · ${entryReading(e)} · ${esc(e.clock)} · ${e.score!=null && a.score!=null?`Change ${sig(a.score-e.score)} pts`:'Change unavailable'}${changes(a,e)}</div>`:
      '<div class="ins-diff">Entry evidence unavailable · Current readings only</div>'):'';
    const result=a.score!=null ? `${tag(a.score)} ${a.gradeVersion===2?'Evidence':'Strict grade'} · <strong>${esc(a.grade)}</strong>` :
      a.coverage>=thin ? `<b class="ins-partial">${sig(a.net)}</b><strong>Points so far · no score yet</strong>` :
      a.coverage>0 ? `<strong>Too little evidence · ${sig(a.net)} on ${number(a.coverage)} of 100 points</strong>` : '<strong>Awaiting inputs</strong>';
    let three='';
    try {
      const tones={plus:'met',minus:'bad',need:'need',quiet:'quiet'};
      three='<div class="ins-badges ins-dials" role="group" aria-label="Direction, evidence, exit and chart confirmation">'+
        model.dials(a).map(d=>`<span class="${tones[d.tone]||'quiet'}"><i>${esc(d.k)}</i> ${esc(d.text)}</span>`).join('')+'</div>';
    } catch { three=''; }
    const status=a.score!=null?'Strict range' : 'Grade withheld';
    const bits=model.gradeChecks?.(a)||0;
    const missing=['coverage below 75','full exit or identity unverified','queue unavailable','chart setup pending',
      'chart opposes the score','conflicting votes','three-to-one test failed','strict range overlaps the −35 to +35 band'];
    const reasons=a.gradeVersion===2?
      '<div class="ins-meta">'+esc(model.supportText(a) || missing.slice(0,3).filter((_,i)=>bits&(1<<i)).join(' · '))+
      '</div><details class="ins-meta"><summary>Original strict check · '+esc(a.strictGrade)+'</summary>'+
      (bits?missing.filter((_,i)=>bits&(1<<i)).join(' · '):'All checks passed')+'</details>':
      bits?'<div class="ins-meta">Strict grade checks · '+missing.filter((_,i)=>bits&(1<<i)).join(' · ')+'</div>':'';
    const roster=!state.pos && window.ApexPeers?.flatStatus?.(state);
    // docs/183 H-01: the plan is said only when the engine published one.
    const plans={premium:'premium exit plan',structure:'expiry structure exit plan',source:'source book’s exit rules'};
    // docs/186 C9 (23 Dec): badges, not a paragraph; the rest is the tooltip.
    const facts=(tip,list)=>`<div class="ins-context ins-badges" title="${esc(tip)}">`+
      list.filter(Boolean).map(([t,c='quiet'])=>`<span class="${c}">${esc(t)}</span>`).join('')+'</div>';
    const context=state.pos?facts('These readings do not change orders.',[['Holding','met'],[name(state.pos.src)],
      [plans[state.pos.exit_plan] || 'exit plan not published',plans[state.pos.exit_plan]?'quiet':'need'],
      state.pos.pending?['exit pending','need']:state.pos.pressure_at!=null?['Pressure exit armed','need']:null]):
      roster?facts(roster.detail,roster.status.split(' · ').map(t=>[t])):
      facts('Live books, trade card and commentary appear on a fill.',[[state.pos_pending?'Order pending':'Flat']]);
    set(el('insReadout'),`<div class="ins-metrics"><div><small>${esc(contract)}</small><div>${result}</div></div>
      <div>${balance}<small>Against ${number(a.n)} · In favour ${number(a.p)} · Conflict ${a.conflict==null?'—':pct(a.conflict*100)}</small></div>
      <div><strong>${covered(a.coverage)} of the points answered</strong><small>${status} · ${sig(a.lo)} to ${sig(a.hi)}</small></div></div>
      ${three}${reasons}${commentary(a.text)}${atEntry}${context}`);
    showLedger();
    history();
  }
  function strikes(s) {
    return [...new Set((s.heroes||[]).filter(r=>r?.rr===side && Number.isFinite(r.strike)).map(r=>r.strike))]
      .sort((a,b)=>a-b).filter(k=>side==='CE'?k<=s.atm+50:k>=s.atm-50);
  }
  // The limit of the delay stays 5 s either way (insight-model.js validLag). A delay that stands at the limit switched
  // the score on and off with every publication: once outside, it counts again only when it is back within LAG_BACK.
  const LAG_BACK=4.5; let lagOut=0;
  function lagSide(s) {
    const x=s.health?.lag_s, was=lagOut;
    return lagOut=!Number.isFinite(x)?0:x>5||was>0&&x>LAG_BACK?1:s.mode==='live'&&(x< -5||was<0&&x< -LAG_BACK)?-1:0;
  }
  function pauseReason(s,stale) {
    if(stale)return 'Scores paused · dashboard data stale';
    if(s.blackout?.on){
      const why=model?.guardCause?.(s.blackout.why);
      return 'Scores paused · data guard · '+(why||'waiting for clean inputs');
    }
    if(s.feed && s.feed!=='LIVE' && (s.mode==='live'||['DEAD','RECONNECTING','CONNECTING'].includes(s.feed)))
      return 'Scores paused · feed '+(['DEAD','RECONNECTING','CONNECTING'].includes(s.feed)?s.feed:'unavailable');
    if(s.health?.lag_s>5||lagOut>0)return 'Scores paused · market lag over 5s';
    if(s.conductor?.inputs?.paused)return 'Scores paused · conductor inputs paused';
    return 'Scores paused · waiting for fresh evidence';
  }
  let paintedFor=null;   // the option the fold was last drawn for
  function pause(message='Scores paused · waiting for fresh evidence',local=false,left=null){
    stockTrack=null;
    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }
    clearTimeout(queued);queued=null;paintKey='';
    // Only the headline and status change during recovery. A countdown
    // is conditional on fresh inputs and never predicts entry permission.
    // The same trade (or the same option when flat): the last picture stays, dated. Another one, a sale, a closed
    // session or a position that cannot be verified: nothing of it may stay.
    const over=state?.phase==='CLOSED'||state?.feed==='DONE', bad=state?.pos&&(state.pos.unresolved||state.pos.adjustment||state.pos.stale);
    if(!local)hidePeers(!over&&!bad);
    let same=false; try{same=!over&&!bad&&!!paintedFor&&paintedFor.key===model.steadyKey(state,paintedFor);}catch{ /* cleared below */ }
    const headline=Number.isFinite(left)&&left>=0 ? message+
      (left>0?' · '+Math.ceil(left)+'s of clean data still needed':' · awaiting guard release') : message;
    const ended=state?.phase==='CLOSED'||state?.feed==='DONE';
    if(paused===message && (same||!paintedFor)){ dayLevels(state); set(el('insHeadline'),esc(headline)); proof(headline); announce(); return; }
    fault=local&&/unavailable|error/i.test(message)&&!/lag/i.test(message);
    if(ended) try{recordUpdate(state,calc?.review(state));}catch{ /* the record keeps what it has */ }
    paused=message; frame=own=null; coldAt=null;
    if(el('insSignal'))set(el('insSignal'),'');
    dayLevels(state);
    // Nothing is counted from before the pause. The keys keep an earlier figure to its own contract and fill.
    live={score:null};
    if(!local) {
      // docs/183 C-01. A pause loses market continuity, not the day. The
      // calculators keep dated, completed evidence and drop the rest.
      try { calc && (calc.interrupt ?? calc.reset)('page pause'); } catch { calc=null; }
    }
    window.SessionPanel?.clear(ended?'none':'paused',message,state);
    heldStrip(null);
    if(!same){
    paintedFor=null;
    for(const id of ['insAnchors','insReadout','insLedgerBody','insPositioning','insRequirements'])
      if(el(id)) set(el(id),'');
    for(const card of cards){
      const mark=card.querySelector('b');
      text(mark,'—');mark.className='';
      text(card.querySelector('small'),'Unavailable');
      set(card.lastElementChild,esc(message));
    }
    }
    set(el('insHeadline'),esc(headline));
    el('insContent').hidden=classic||ended||!!bad;watch.hidden=classic||ended||!!bad;
    window.PanelState?.set(el('insDetails'),ended?'none':'paused',{why:message,word:'session closed',id:paintedFor?.key,at:paintedFor?.at});
    if(local && !same){
      set(el('insReadout'),'Grade withheld · '+esc(message));
    }
    try{history();}catch{set(el('insHistory'),'Entry review unavailable.');}
    menuKey='';menu();proof(headline);announce();
  }
  function checkAge(limit) {
    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }   // app.js calls this every 250 ms
    if (state?.mode==='live' && state.feed!=='DONE' && state.phase!=='CLOSED' && performance.now()-arrived>limit){
      window.syncTradePanels?.(state,true);
      pause('State updates paused · waiting for a fresh market snapshot');
    }
    announce();
  }
  function paint() {
    clearTimeout(queued);queued=null;
    if(paused || !frame)return;
    if(classic || document.hidden){proof();return;}
    const s=state, a=frame.current;
    painted=performance.now();
    paintedFor={strike:a.strike,side:a.side,key:model.steadyKey(s,a),at:a.at};
    window.PanelState?.set(el('insDetails'),'live',{id:paintedFor.key,at:a.at});
    heldStrip(s.pos?frame:null);
    signalSummary(a);
    el('insContent').hidden=false; watch.hidden=false;
    // K4-5: plain words. How many of the six rows answered and how many of the fifty stocks are in. It read
    // "2/6 factors · Nifty 46/50 scored · Tab · observed · 26.2% covered".
    const fifty=/^(\d+)\/50 (fresh|scored)$/.exec(a.rows[1]?.scope||'');
    const count=s.mode!=='live' || !a.rows[1]?.scope ? '' : ' · '+(fifty?fifty[1]+' of 50 stocks '+(fifty[2]==='scored'?'counted':'priced'):'Nifty '+esc(a.rows[1].scope));
    const available=a.rows.filter(r=>r.quality>0).length;
    set(el('insHeadline'),`<span>${labels(a,live.score)}${s.pos?.mark_stale?' · held price old':''}</span>`+
      (frame.other?`<span>ATM · ${labels(frame.other)}</span>`:'')+
      `<span>${available} of 6 rows answered${count} · ${esc(a.clock)}${frame.sessionStamp?' · read in the background':memory.get(paintedFor.key)?.six?' · the card counts the background reading':''}</span>`);
    const watchStatus=el('insWatchStatus');
    if(watchStatus) set(watchStatus,leg(a.strike,a.side)+' '+(lights(a.rows[0].facts?.steps)||'· AVWAP not available'));
    expanded();
    try{sideDetail();}catch{
      set(el('insAnchors'),'Anchor detail unavailable.');
      set(el('insPositioning'),'');
    }
    proof();
    const key=[peers.hidden,el('liveAccounts')?.hidden,el('voicecard')?.hidden,!!s.pos].join('/');
    if(key!==menuKey){menuKey=key;menu();}
  }
  function delayedPaint(){
    try {paint();} catch(err) {
      pause('Score display error · panel will retry on next update',true);
    }
  }
  // A fetch normally resolves between socket publications. Reconcile with the
  // frame still on screen immediately, without re-running next() or re-polling.
  function observerReady(s,p) {
    if(state!==s)return;
    dayLevels(s);
    if(!p){if(paused)history();return;}
    if(paused || classic || document.hidden || document.body.classList.contains('stale') ||
        !frame || p.at!==s.published_s || frame.current?.at!==p.at ||
        frame.sessionStamp===p.at || s.mode!=='live' || s.feed!=='LIVE' ||
        s.phase==='CLOSED' || s.blackout?.on || s.conductor?.inputs?.paused || s.pos?.unresolved)return;
    const elapsed=performance.now()-arrived;
    // Preserve source age already spent on arrival, even before the next
    // stale-state timer. Never let an observer reply refresh the gateway clock.
    if(elapsed<0 || elapsed>4500)return;
    const chosen=window.SessionPanel?.choose(s,frame,calc);
    if(chosen?.sessionStamp===p.at && chosen.pack===p)frame=chosen;
    else if(chosen?.reviews && chosen.reviews!==frame.reviews)
      frame={...frame,reviews:chosen.reviews};
    else return;
    try{remember();}catch{ /* the last kept answer stands */ }
    try{steadyNow();}catch{ /* the reading itself is unaffected */ }
    // A matched observer may supply the first full ladder, or contradict the
    // previous one, between two state publications. Update the held estimate
    // before painting the evidence fold, without waiting for the age timer.
    if(s.pos)try{saleTick();}catch{ /* the preceding bid still ages */ }
    announce();delayedPaint();
  }
  function update(s,interactive=false) {
    try {
      if (!s) return;
      state=s; peerStrip=conductorPeers(s); host.hidden=classic;
      if(!srScope || srScope!==[s.mode,s.now?.slice(0,10),s.w0].join('/'))dayLevels(s);
      if(s.now && Number.isFinite(s.published_s)) restore(s);
      if(Number.isFinite(s.gateway_time_s??s.published_s)) saleClock={t:s.gateway_time_s??s.published_s,p:performance.now()};
      if(s.mode==='live'){
        try{window.beginNiftyBreadth?.();}catch{ /* other sources remain available */ }
        try { window.SessionPanel?.load(s,calc,p=>observerReady(s,p)); }
        catch { window.SessionPanel?.clear(); }
      }
      // Count time spent before delivery as well as time spent in this tab.
      // A hidden tab can wake up before the next gateway heartbeat.
      const active=s.mode==='live' && s.feed!=='DONE' && s.phase!=='CLOSED';
      const age=active && Number.isFinite(s.gateway_time_s)?(s.gateway_time_s-s.published_s)*1000:0;
      const upstream=active?[s.engine_age_ms,s.feed_age_ms]:[];
      const spent=Math.max(0,age,...upstream.filter(Number.isFinite));
      const seen=performance.now()-spent;
      arrived=s.published_s===lastStamp?Math.min(arrived,seen):seen;
      lastStamp=s.published_s;
      if(active && (age< -250 || upstream.includes(null) || performance.now()-arrived>4500)){
        pause('State updates paused · waiting for a fresh market snapshot');return;
      }
      if (s.pos?.unresolved) { pause('Position unresolved · waiting for verified data'); return; }
      if (s.feed==='DONE' || s.phase==='CLOSED') { calc?.finish?.(s); pause('Session closed · entry review available'); history(); return; }
      if (s.pos?.stale || s.pos?.adjustment) { pause('Position unverified · waiting for a current trade'); return; }
      const lag=lagSide(s);
      if (document.body.classList.contains('stale') || s.blackout?.on || s.health?.lag_s>5 || lag>0 || s.conductor?.inputs?.paused ||
          s.mode==='live' && s.feed!=='LIVE' || ['DEAD','RECONNECTING','CONNECTING'].includes(s.feed)) {
        const stale=document.body.classList.contains('stale');
        pause(pauseReason(s,stale),false,!stale&&s.blackout?.on?s.blackout.resume_in:null); return;
      }
      if(!Number.isFinite(s.published_s)||s.published_s<=0||s.pos&&!['CE','PE'].includes(s.pos.rr)){
        pause('Market readings unavailable · invalid publication or position');return;
      }
      // Render an independently fresh agreement even if the calculator fails.
      bookRows(s);
      if(!calc){pause('Score module unavailable · check the dashboard build',true);return;}
      if(!model.validLag(s) || lag<0){
        if(!paused)(calc.interrupt ?? calc.reset)('lag');
        pause('Market lag unavailable or outside the verified range',true);return;
      }
      const scope=[s.now?.slice(0,10),s.mode,s.w0,s.champion].join('/');
      if (lastScope!==scope) { strike=null; lastScope=scope; calc?.reset(); }
      paused=false;
      if (strike!=null && !strikes(s).includes(strike)) strike=null;
      frame=own=calc.next(s,side,strike);     // own: this tab's reading, also when the observer's takes its place in the fold
      dayLevels(s,own.current);
      try{frame=window.SessionPanel?.choose(s,frame,calc)||frame;}catch{ /* retain fresh tab reading */ }
      try{remember();}catch{ /* the last kept answer stands, with its age */ }
      try{steadyNow();}catch{ live={score:null}; }
      try{saleTick();}catch{ /* the kept figure grows old */ }
      try{recordUpdate(s,frame.reviews);}catch{ /* the record keeps what it has */ }
      announce();
      if (classic) {
        // The live card stands outside this panel and stays current from view().
        watch.hidden=true;paintKey='';
        proof();return;
      }
      // Every publication above was scored and journalled. Only combine DOM
      // paints during a burst of flat, equivalent-status messages. The normal
      // 500 ms cadence, held positions and changes of status paint immediately.
      const a=frame.current;
      const key=[scope,s.reconnects,!!s.pos,s.atm,a.side,a.strike,a.grade,frame.other?.grade,a.pending,
        a.essential,frame.reviews.length,!!live.score?.held,...a.rows.map(r=>r.scope||!!r.quality)].join('/');
      const wait=240-(performance.now()-painted);
      if(!interactive && !s.pos && key===paintKey && wait>0) {
        if(queued==null) queued=setTimeout(delayedPaint,wait);
        return;
      }
      paintKey=key;paint();
    } catch (err) {
      pause('Score calculation unavailable · panel will retry on next update',true);
    }
  }
  function refresh() { if (!paused && state) update(state,true); }
  window.addEventListener?.('pagehide',()=>saveRecentSR(true));
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden)saveRecentSR(true);
    if(document.hidden || !frame || classic) return;
    checkAge(4500);
    if(!paused) delayedPaint();
  });
  el('insOptions').addEventListener('click',event=>{
    const rr=event.target.dataset.side;
    if(rr==='CE'||rr==='PE') {side=rr;strike=null;refresh();}
  });
  choice.addEventListener('change',()=>{strike=Number(choice.value)||null;refresh();});
  main.addEventListener('toggle',()=>{expanded(); proof(paused||'');});
  fold?.addEventListener('toggle',()=>{expanded(); proof(paused||'');});
  el('insBasket')?.addEventListener('toggle',basketRows);
  el('insBasketRows')?.addEventListener('click',event=>{
    const b=event.target.closest('button');
    if(!b || state?.pos || paused || !frame) return;
    side=b.dataset.rr; strike=Number(b.dataset.k); refresh();
  });
  el('insLedger').addEventListener('toggle',showLedger);
  review.addEventListener('toggle',history);
  watch.addEventListener('toggle',sideDetail);

  // Preserve the five familiar shortcuts. The dropdown adds direct jumps without a new bar.
  // K4-3: every entry is named as the heading that stands on the page at its place (a test compares these with index.html).
  // It read "Dashboard status" for System and events, "Score method" for How the six-row score works, and so on.
  const links=[['peerBooks','Live books'],['heldcard','The six market readings, at entry and now'],['marketEvidence','The six rows (one of the nine readings)'],['liveCard','Live trade and total score'],['srDay','Support and resistance · daily high and low'],['insHow','How to read this'],['insDetails','Details · the six rows'],['insBasket','Compare eight premiums'],['insReview','Entry review'],
    ['evolution','Progress'],['proofDetails','System and events'],['insReadout','Details · the points and every sentence'],['insLedger','Where the points came from'],['insMethod','How the six-row score works'],
    ['sessionRoom','All-in comparison & runner targets'],['sessionZones','Support & resistance · 30 minutes'],['sessionBreadth','Fifty stocks & cash volume anchors'],
    ['sessionQueue','Order events & price impact'],['sessionRisk','Writer pressure · expiries & stress scenarios'],['sessionHealth','Availability & system health'],
    ['swatch','Side watch'],['insWatch','Anchor confirmations & nearby levels'],...ids.map((id,i)=>[id,factors[i]])];
  const visited=new Set(links.map(x=>x[0])), late=new Set();
  // A section is named by its own heading, without the small print in it; only one without a heading by its aria-label.
  const headed=node=>{ try { const h=node.querySelector('h2'); return h?[...h.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue).join(' ').replace(/\s+/g,' ').trim():''; } catch { return ''; } };
  const named=node=>headed(node)||node.getAttribute('aria-label')||node.id;
  for(const node of document.querySelectorAll('main > section, main section[aria-label]')) {
    if(!node.id) node.id='jump-'+node.classList[0];
    if(!visited.has(node.id) && visited.add(node.id)) { late.add(node.id); links.push([node.id,named(node)]); }
  }
  const titles=new Map(links);
  for (const [id,label] of links) nav.add(new Option(label,id));
  const toggle=new Option('','view');
  nav.add(toggle);
  function menu() {
    toggle.text=classic?'Show market evidence':'Use original view';
    for(const o of nav.options) {
      if(!o.value || o===toggle) continue;
      const target=el(o.value);
      if(target && late.has(o.value)) titles.set(o.value,named(target));     // a name the page wrote after this list was built ("Trigger")
      o.disabled=!target;                       // docs/194: a hidden panel is named with its reason; the jump lands on its home
      const gone=!!target?.closest('[hidden]') || (paused && ids.includes(o.value));
      const why=classic && target && (host.contains(target)||target===watch)?'original view':
        !state?.pos && ['peerBooks','heldcard','agree','tcard','cmt'].includes(o.value)?'flat':
        paused?'paused':'waiting';
      const title=titles.get(o.value)+(gone||!target?' · '+why:'');
      if(o.text!==title) o.text=title;
    }
  }
  nav.addEventListener('pointerdown',menu);
  nav.addEventListener('focus',menu);
  function view(original) {
    classic=original;
    try {localStorage.setItem(setting,classic?'1':'0');} catch { /* volatile preference */ }
    host.hidden=classic;watch.hidden=classic||!!paused||!frame;
    if(classic){heldStrip(null);proof(paused||'');}
    if(!classic)update(state,true);
    menu();
  }
  function jump(id) {
    if (id==='view') {view(!classic);return;}
    let node=el(id);
    if (classic && node && (host.contains(node)||node===watch)) view(false);
    // Never a dead link: a hidden panel leads to the nearest thing on screen that holds it, else to the position.
    while(node?.closest('[hidden]')) node=node.closest('[hidden]').parentElement;
    if(!node || node.tagName==='MAIN' || node===document.body) node=el('posband');
    if(!node) return;
    // Chrome can preserve the old scroll anchor as a neighbouring card expands.
    // Suspend it only for this explicit jump, then restore normal reading behaviour.
    const root=document.documentElement;
    root.classList.add('ins-jumping');
    requestAnimationFrame(()=>requestAnimationFrame(()=>root.classList.remove('ins-jumping')));
    // Folds inside folds: every closed one above the target opens first.
    for(let d=node.parentElement?.closest?.('details');d;d=d.parentElement?.closest?.('details')) d.open=true;
    if(node.tagName==='DETAILS') node.open=true;
    if(main.contains(node)) {main.open=true;if(fold && fold!==node && fold.contains(node))fold.open=true;expanded();}
    if(node===watch) sideDetail();
    if(node===review) history();
    // The header changes height at the tablet breakpoint. Measure after opening
    // the destination, without waiting for the header's ResizeObserver callback.
    requestAnimationFrame(()=>{
      if(node.closest('[hidden]')) return;
      const focus=node.querySelector(':scope > summary') || node;
      if(focus===node) node.tabIndex=-1;
      focus.focus({preventScroll:true});
      const bar=document.querySelector('header.bar');
      const align=()=>{
        const css=bar && getComputedStyle(bar);
        const inset=css?.position==='sticky' ? Math.max(0,bar.getBoundingClientRect().height+(parseFloat(css.top)||0)) : 0;
        const delta=node.getBoundingClientRect().top-inset-12;
        if(Math.abs(delta)>1) window.scrollBy({top:delta,behavior:'instant'});
      };
      align();
      requestAnimationFrame(()=>{
        if (document.activeElement===focus && !node.closest('[hidden]')) align();
      });
    });
  }
  nav.addEventListener('change',()=>{
    const id=nav.value; nav.selectedIndex=0;
    jump(id);
  });
  el('jumpScores')?.addEventListener('click',event=>{
    if(event.metaKey||event.ctrlKey||event.shiftKey||event.altKey) return;
    event.preventDefault();
    jump('marketEvidence');
  });
  menu(); nav.hidden=false;
  window.ApexInsights={update,pause,checkAge,view:viewNow,tickSale,currentSale,show(){jump('marketEvidence');}};
  if(typeof S!=='undefined' && S) update(S);
})();
