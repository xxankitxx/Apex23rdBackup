// Live panel extension. The optional breadth poll belongs to panels.js.
(() => {
  'use strict';
  const el=id=>document.getElementById(id), model=window.ApexEvidence;
  const host=el('liveEvidence'), peers=el('peerBooks'), main=el('marketEvidence'), watch=el('insWatch');
  const nav=el('liveJump'), choice=el('insStrike'), review=el('insReview');
  if (!host || !main || !nav) return;
  const calc=model?.create();
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const tone=v=>v>0?'plus':v<0?'minus':'quiet';
  const number=n=>Number.isFinite(n)?Number(n.toFixed(1)):'—';
  const sig=n=>model.sig(n), pct=n=>model.pct(n);
  const tag=(n,text=sig(n))=>`<b class="ins-${tone(n)}">${esc(text)}</b>`;
  const commentary=t=>String(t).split('\n').map(line=>'<p>'+esc(line)+'</p>').join('');
  const name=k=>typeof REF_BOOK!=='undefined' && Object.hasOwn(REF_BOOK,k) ? REF_BOOK[k] : k;
  const set=(target,html)=>{ if (target._html!==html) {target.innerHTML=html;target._html=html;} };
  const text=(target,str)=>{ if(target.textContent!==str) target.textContent=str; };
  let state=null, frame=null, side='CE', strike=null, paused=false, classic=false, lastScope='';
  let lastStamp=null, arrived=0, menuKey='';
  let painted=-Infinity,queued=null,paintKey='';
  const setting='apex.marketEvidence.hidden';
  try {classic=localStorage.getItem(setting)==='1';} catch { /* private window */ }

  // Fixed nodes preserve keyboard focus and open disclosures through every tick.
  const factors=['AVWAP','Nifty 50','Queue change','Open interest','Support & resistance','Wing IV change'];
  const ids=['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'];
  const cards=ids.map((id,i)=>{
    const node=document.createElement('details');
    node.id=id;
    node.innerHTML=`<summary><span>${factors[i]}</span><b>—</b><small></small></summary><div></div>`;
    el('insFactors').appendChild(node);
    node.addEventListener('toggle',()=>{if(node.open && frame) detail(node,frame.current.rows[i]);});
    return node;
  });

  function bookRows(s) {
    const p=s.pos, a=s.conductor?.alignment;
    peers.hidden=!(s.champion==='conductor' && p);
    if (peers.hidden) { set(peers,''); return; }
    if (!a || !['CE','PE'].includes(p.rr) || !p.src || p.unresolved || a.rr!==p.rr ||
        a.src!==p.src || a.key!==p.key || a.t_in!==p.t_in || !Array.isArray(a.rows) || !a.rows.length) {
      set(peers,'<span>Conductor books · Current positions unavailable</span>'); return;
    }
    const groups={for:[],against:[],neutral:[],unavailable:[]}, seen=new Set([p.src,a.source_instance]);
    for (const r of a.rows) {
      if (!r?.book || seen.has(r.book) || seen.has(r.instance)) continue;
      seen.add(r.book); if(r.instance) seen.add(r.instance);
      const dir=['CE','PE'].includes(r.rr) ? (r.rr===p.rr?'for':'against') : r.rr==null?'neutral':'unavailable';
      const key=r.state===dir?dir:'unavailable';
      const note=key==='unavailable'?'':key==='neutral'?r.pending?' · pending':'':` · ${r.strike>0?esc(r.strike)+' ':''}${r.rr}`;
      groups[key].push(`<span title="${esc(r.instance||r.book)}">${esc(name(r.book))}${note}</span>`);
    }
    const group=(key,label,t)=>`<div><small class="ins-${t}">${label} · ${groups[key].length}</small>
      <div>${groups[key].join('<i> / </i>')||'—'}</div></div>`;
    set(peers,`<div class="ins-source"><small>Conductor books</small><strong title="${esc(a.source_instance)}">Source · ${esc(name(p.src))} ${p.rr}</strong></div>`+
      group('for','In favour','plus')+group('against','Against','minus')+group('neutral','Neutral','quiet')+
      (groups.unavailable.length?group('unavailable','Unavailable','quiet'):''));
  }

  function labels(v) {
    return `${esc(v.strike??'—')} ${v.side==='CE'?'Call':'Put'} ${tag(v.score)}`;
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
      const total=p.call || p.put ? (p.call?.points||0)+(p.put?.points||0)+(p.sequence||0) : null;
      const focus=r.matrix?.selected===(b.side==='CE'?p.ce:p.pe)+' '+b.side;
      return `<tr${focus?' class="ins-focus"':''}><th scope="row">${p.label}</th>${leg(p.ce,p.call)}${leg(p.pe,p.put)}`+
        `<td>${pts(p.sequence)}</td><td>${pts(total)}</td></tr>`;
    }).join('');
    const f=b.future;
    return `<table class="ins-avwap ins-contributions"><caption>AVWAP points for the ${b.side==='CE'?'call':'put'} · ${number(b.covered)} of 15 covered`+
      `<small>Strike below each reading · 15/5/1 counts once per pair${b.through?' · through '+esc(b.through):''}</small></caption>`+
      '<thead><tr><th scope="col">Pair</th><th scope="col">Call</th><th scope="col">Put</th><th scope="col">15/5/1</th><th scope="col">Net</th></tr></thead>'+
      `<tbody>${rows}<tr><th scope="row">Futures</th><td colspan="3">Open ${pts(f?.open)} · Swing ${pts(f?.swing)}</td><td>${pts(f?.points)}</td></tr>`+
      `<tr><th scope="row">Total</th><td colspan="3">For ${sig(Math.max(0,r.points)+r.overlap)} · Against ${sig(-Math.max(0,-r.points)-r.overlap)}</td><td>${pts(r.points)}</td></tr></tbody></table>`;
  }
  function explain(target,r,heading) {
    // A new mark need not destroy the minute tables, and a changed AVWAP
    // need not replace the adjacent support and resistance column.
    set(target,'<div></div><div></div><div></div><div></div>');
    const [lead,points,charts,items]=target.children;
    set(lead,heading+`<p>${esc(r.detail)}</p>`+
      (r.reason && r.reason!==r.detail?`<p>${esc(r.reason)}</p>`:''));
    set(points,contributions(r));
    set(charts,matrix(r.matrix));
    set(items,r.items.length?`<ul>${r.items.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'');
  }
  function detail(card,r) {
    explain(card.lastElementChild,r,`<div class="ins-meta">${r.quality?`Reading ${sig(r.value)} · Quality ${pct(100*r.quality)} · ${sig(r.points)} of ${r.budget} points`:`Unavailable · ${r.budget} points held back`}</div>`);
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
    return `<table class="ins-avwap ins-ledger"><caption>${score==null?'Observed balance only · LIVE score withheld':'LIVE score · weighted points'}`+
      '<small>Opposing readings cancel in the net. Neutral evidence is covered. Missing points stay unused.</small></caption>'+
      '<thead><tr><th scope="col">Factor</th><th scope="col">For</th><th scope="col">Against</th><th scope="col">Missing</th><th scope="col">Net</th></tr></thead>'+
      `<tbody>${body}</tbody><tfoot>${line('Total',totals,100)}</tfoot></table>`;
  }
  function showLedger() {
    if(!frame || !el('insLedger').open) return;
    const a=frame.current;
    set(el('insLedgerBody'),ledger(model.split(a.rows),a.score));
  }
  function history() {
    if(!review.open || !state) return;
    const logs=frame?.reviews || (typeof state.now==='string' && Array.isArray(state.trades)
      ? (calc?.review(state)||[]).filter(r=>!r.held) : []);
    const html=logs.map(({entry:e,trade:t,held})=>{
      const closed=Number.isFinite(t.pnl_rs)?`${t.pnl_rs>0?'Win':t.pnl_rs<0?'Loss':'Flat'} · ₹${t.pnl_rs.toLocaleString('en-IN')} gross`:'Result unavailable';
      return `<article><div><strong>${esc(t.time_in)} · ${esc(t.strike)} ${esc(t.rr)} · ${esc(name(t.src))}</strong>
        <span>${held?'Holding':esc(closed)}</span></div>`+
        (e?`<p>${tag(e.score)} <b>${esc(e.grade)}</b> · ${esc(e.clock)} · ${number(e.lead)} s before trigger · estimated ${esc(e.qty??'—')} units</p>
          ${commentary(e.text)}${e.split?'<details><summary>Points at entry</summary>'+ledger(e.split,e.score)+'</details>':''}`:'<p>Entry evidence unavailable. No matching pre-trigger observation was captured in this tab.</p>')+'</article>';
    }).join('');
    set(el('insHistory'),(paused?'<p>Last reported closed trades only. Current conditions are unavailable.</p>':'')+
      `<p>Entry grades use the last matching observation up to 1.25 seconds before the trigger. Estimated all-in quantities use that ask. Results come from the paper book before charges and cannot change a grade.</p>`+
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
    const lines=[lead && `Largest change in weighted evidence · ${lead[0]} ${sig(lead[1])} pts`,
      lost.length && `Now unavailable · ${lost.join(', ')}`, added.length && `New coverage · ${added.join(', ')}`];
    return lines.filter(Boolean).map(v=>`<div>${esc(v)}</div>`).join('');
  }
  function sideDetail() {
    if(!watch.open || !frame) return;
    const v=frame.current, parent=el('insAnchors');
    set(parent,'<div></div><div></div>');
    [v.rows[0],v.rows[4]].forEach((r,i)=>explain(parent.children[i],r,
      `<strong>${r.label} · ${esc(v.strike)} ${v.side} ${tag(r.value)}</strong>`));
  }
  function expanded() {
    if (!main.open || !frame) return;
    const a=frame.current, e=frame.reviews.find(x=>x.held)?.entry;
    el('insOptions').hidden=!!state.pos;
    if (!state.pos) {
      for(const b of el('insOptions').querySelectorAll('button')) b.setAttribute('aria-pressed',String(side===b.dataset.side));
      const allowed=strikes(state);
      const menu='<option value="">Follow ATM</option>'+allowed.map(k=>`<option value="${k}">${k} ${side}</option>`).join('');
      set(choice,menu);
      choice.value=strike==null?'':String(strike);
    }
    cards.forEach((c,i)=>{
      const r=a.rows[i], b=c.querySelector('b');
      text(b,sig(r.value)); b.className='ins-'+tone(r.value);
      const scope=r.scope ? r.scope+' · ' : '';
      text(c.querySelector('small'),scope+(r.quality ? `${sig(r.points)} / ${r.budget} pts`:'Unavailable'));
      if(c.open) detail(c,r);
    });
    const contract=`${a.strike??'—'} ${a.side} · ${state.pos?'Held':'Estimate'} · ${a.qty??'—'} units`;
    const balance=`<div class="ins-balance" aria-hidden="true"><i style="width:${a.n/2}%"></i><i style="width:${a.p/2}%"></i></div>`;
    const atEntry=state.pos?(e?`<div class="ins-diff">Pre-trigger · ${tag(e.score)} ${esc(e.grade)} · ${esc(e.clock)} · ${e.score!=null && a.score!=null?`Change ${sig(a.score-e.score)} pts`:'Change unavailable'}${changes(a,e)}</div>`:
      '<div class="ins-diff">Entry evidence unavailable · Current readings only</div>'):'';
    set(el('insReadout'),`<div class="ins-metrics"><div><small>${esc(contract)}</small><div>${tag(a.score)} <strong>${a.grade}</strong></div></div>
      <div>${balance}<small>Against ${number(a.n)} · In favour ${number(a.p)} · Conflict ${a.conflict==null?'—':pct(a.conflict*100)}</small></div>
      <div><strong>${pct(a.coverage)} covered</strong><small>Possible range ${sig(a.lo)} to ${sig(a.hi)}</small></div></div>
      ${commentary(a.text)}${atEntry}`);
    showLedger();
    history();
  }
  function strikes(s) {
    return [...new Set((s.heroes||[]).filter(r=>r?.rr===side && Number.isFinite(r.strike)).map(r=>r.strike))]
      .sort((a,b)=>a-b).filter(k=>side==='CE'?k<=s.atm+50:k>=s.atm-50);
  }
  function pause(message='Feed paused · waiting for fresh evidence') {
    clearTimeout(queued);queued=null;paintKey='';
    if (paused===message) return;
    paused=message; frame=null; calc?.reset(); peers.hidden=true;
    set(el('insAnchors'),'');
    set(el('insLedgerBody'),'');
    for(const card of cards) set(card.lastElementChild,'');
    set(peers,'');set(el('insHeadline'),esc(message));
    el('insContent').hidden=true;watch.hidden=true;
    history();
    menuKey='';menu();
  }
  function checkAge(limit) {
    if (state?.mode==='live' && state.feed!=='DONE' && state.phase!=='CLOSED' && performance.now()-arrived>limit)
      pause('State updates paused · waiting for a fresh market snapshot');
  }
  function paint() {
    clearTimeout(queued);queued=null;
    if(paused || !frame || classic || document.hidden) return;
    const s=state, a=frame.current;
    painted=performance.now();
    bookRows(s);
    el('insContent').hidden=false; watch.hidden=false;
    const count=s.mode==='live' && a.rows[1]?.scope ? ' · Nifty '+esc(a.rows[1].scope) : '';
    set(el('insHeadline'),`<span>${labels(a)} · ${a.grade} · ${number(a.coverage)}% covered${count}</span>`+
      (frame.other?`<span>ATM · ${labels(frame.other)} · ${frame.other.grade}</span>`:''));
    expanded();sideDetail();
    const key=[peers.hidden,el('liveAccounts')?.hidden,el('voicecard')?.hidden,!!s.pos].join('/');
    if(key!==menuKey){menuKey=key;menu();}
  }
  function delayedPaint(){
    try {paint();} catch(err) {
      pause('Market readings unavailable · invalid input');
      console.warn('Market evidence unavailable',err);
    }
  }
  function update(s,interactive=false) {
    try {
      if (!s) return;
      state=s; host.hidden=classic;
      if(s.mode==='live') window.beginNiftyBreadth?.();
      if (s.published_s!==lastStamp) { lastStamp=s.published_s; arrived=performance.now(); }
      else if (s.mode==='live' && s.feed!=='DONE' && s.phase!=='CLOSED' && performance.now()-arrived>4500) { checkAge(4500); return; }
      if (s.pos?.unresolved) { pause('Position unresolved · waiting for verified data'); return; }
      if (s.feed==='DONE' || s.phase==='CLOSED') { pause('Session closed · entry review available'); history(); return; }
      if (document.body.classList.contains('stale') || s.blackout?.on || s.health?.lag_s>5 || s.conductor?.inputs?.paused ||
          s.mode==='live' && s.feed!=='LIVE' || ['DEAD','RECONNECTING','CONNECTING'].includes(s.feed)) {
        pause(); return;
      }
      const scope=[s.now?.slice(0,10),s.mode,s.w0,s.champion].join('/');
      if (lastScope!==scope) { strike=null; lastScope=scope; calc?.reset(); }
      paused=false;
      if (!calc || !Number.isFinite(s.published_s) || s.pos && !['CE','PE'].includes(s.pos.rr)) {
        pause('Market readings unavailable · waiting for updated data');bookRows(s);return;
      }
      if (strike!=null && !strikes(s).includes(strike)) strike=null;
      frame=calc.next(s,side,strike);
      if (classic) {watch.hidden=true;paintKey='';return;}
      // Every publication above was scored and journalled. Only combine DOM
      // paints during a burst of flat, equivalent-status messages. The normal
      // 500 ms cadence, held positions and changes of status paint immediately.
      const a=frame.current;
      const key=[scope,s.reconnects,!!s.pos,s.atm,a.side,a.strike,a.grade,frame.other?.grade,a.pending,
        a.essential,frame.reviews.length,...a.rows.map(r=>r.scope||!!r.quality)].join('/');
      const wait=240-(performance.now()-painted);
      if(!interactive && !s.pos && key===paintKey && wait>0) {
        if(queued==null) queued=setTimeout(delayedPaint,wait);
        return;
      }
      paintKey=key;paint();
    } catch (err) {
      pause('Market readings unavailable · invalid input');
      console.warn('Market evidence unavailable',err);
    }
  }
  function refresh() { if (!paused && state) update(state,true); }
  document.addEventListener('visibilitychange',()=>{
    if(document.hidden || !frame || classic) return;
    checkAge(4500);
    if(!paused) delayedPaint();
  });
  el('insOptions').addEventListener('click',event=>{
    const rr=event.target.dataset.side;
    if(rr==='CE'||rr==='PE') {side=rr;strike=null;refresh();}
  });
  choice.addEventListener('change',()=>{strike=Number(choice.value)||null;refresh();});
  main.addEventListener('toggle',expanded);
  el('insLedger').addEventListener('toggle',showLedger);
  review.addEventListener('toggle',history);
  watch.addEventListener('toggle',sideDetail);

  // Preserve the five familiar shortcuts. The dropdown adds direct jumps without a new bar.
  const links=[['peerBooks','Conductor books'],['marketEvidence','Market evidence'],['insReview','Entry review'],
    ['swatch','Side Watch'],['insWatch','Anchor & level detail'],...ids.map((id,i)=>[id,factors[i]])];
  const visited=new Set(links.map(x=>x[0]));
  for(const node of document.querySelectorAll('main > section')) {
    if(!node.id) node.id='jump-'+node.classList[0];
    if(!visited.has(node.id)) links.push([node.id,node.getAttribute('aria-label')||node.id]);
  }
  for (const [id,label] of links) nav.add(new Option(label,id));
  const toggle=new Option('','view');
  nav.add(toggle);
  function menu() {
    toggle.text=classic?'Show market evidence':'Use original view';
    for(const o of nav.options) {
      if(!o.value || o===toggle) continue;
      const target=el(o.value);
      o.disabled=!target || !!target.closest('[hidden]') || (paused && ids.includes(o.value));
    }
  }
  nav.addEventListener('pointerdown',menu);
  nav.addEventListener('focus',menu);
  nav.addEventListener('change',()=>{
    const id=nav.value; nav.selectedIndex=0;
    if (id==='view') {
      classic=!classic;
      try {localStorage.setItem(setting,classic?'1':'0');} catch { /* volatile preference */ }
      host.hidden=classic;watch.hidden=classic||!!paused;
      if(!classic) update(state,true);
      menu();return;
    }
    const node=el(id);
    if(!node || node.closest('[hidden]')) return;
    // Chrome can preserve the old scroll anchor as a neighbouring card expands.
    // Suspend it only for this explicit jump, then restore normal reading behaviour.
    const root=document.documentElement;
    root.classList.add('ins-jumping');
    requestAnimationFrame(()=>requestAnimationFrame(()=>root.classList.remove('ins-jumping')));
    if(node.tagName==='DETAILS') node.open=true;
    if(main.contains(node)) {main.open=true;expanded();}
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
        const inset=bar && getComputedStyle(bar).position==='sticky' ? bar.getBoundingClientRect().height : 0;
        const delta=node.getBoundingClientRect().top-inset-12;
        if(Math.abs(delta)>1) window.scrollBy({top:delta,behavior:'instant'});
      };
      align();
      requestAnimationFrame(()=>{
        if (document.activeElement===focus && !node.closest('[hidden]')) align();
      });
    });
  });
  menu(); nav.hidden=false;
  window.ApexInsights={update,pause,checkAge};
  if(typeof S!=='undefined' && S) update(S);
})();
