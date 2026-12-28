// Live panel extension. The optional breadth poll belongs to panels.js.
(() => {
  'use strict';
  const el=id=>document.getElementById(id), model=window.ApexEvidence;
  const host=el('liveEvidence'), peers=el('peerBooks'), main=el('marketEvidence'), watch=el('insWatch');
  const nav=el('liveJump'), choice=el('insStrike'), review=el('insReview');
  const callBox=el('insCall'), fold=el('insDetails'), callTop=el('posCall');
  if (!host || !main || !nav) return;
  let calc=null;
  try {calc=model?.create();} catch { /* comparison can operate independently */ }
  const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const tone=v=>v>0?'plus':v<0?'minus':'quiet';
  const number=n=>Number.isFinite(n)?Number(n.toFixed(1)):'—';
  const sig=n=>model.sig(n), pct=n=>model.pct(n);
  // Below this covered weight a balance is stated in words, never as a headline number.
  const thin=Number.isFinite(model?.THIN)?model.THIN:25;
  // Rounded coverage must not imply that a still-missing threshold was met.
  const covered=n=>!Number.isFinite(n)?'—':n<75&&n>=74.995?'&lt;75%':
    n<100&&n>=99.995?'&lt;100%':n>0&&n<.005?'&lt;0.01%':pct(n);
  const tag=(n,text=sig(n))=>`<b class="ins-${tone(n)}">${esc(text)}</b>`;
  const commentary=t=>String(t).split('\n').map(line=>'<p>'+esc(line)+'</p>').join('');
  const name=k=>typeof REF_BOOK!=='undefined' && Object.hasOwn(REF_BOOK,k) ? REF_BOOK[k] : k;
  const set=(target,html)=>{ if (target._html!==html) {target.innerHTML=html;target._html=html;} };
  const text=(target,str)=>{ if(target.textContent!==str) target.textContent=str; };
  let state=null, frame=null, side='CE', strike=null, paused=false, classic=false, lastScope='';
  let lastStamp=null, arrived=0, menuKey='';
  let painted=-Infinity,queued=null,paintKey='';
  // The sale line lives outside the score host: a pause or the original view never hides it, its age just grows.
  const saleBox=el('saleLine'); let sale=null, saleClock=null;
  function saleTick() {
    if(!saleBox || !model?.saleLine) return;
    const s=state, held=s?.mode==='live' && !!s.pos;
    const now=saleClock?saleClock.t+(performance.now()-saleClock.p)/1000:NaN;
    const v=model.saleLine(sale,held?s:null,held?frame?.pack:null,now);
    sale=v.keep; saleBox.hidden=!held;
    text(saleBox,v.text);
    if(saleBox.dataset.tone!==v.tone) saleBox.dataset.tone=v.tone;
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
    node.innerHTML=`<summary><span>${factors[i]}</span><b>—</b><small></small></summary><div></div>`;
    el('insFactors').appendChild(node);
    node.addEventListener('toggle',()=>{if(node.open && frame) detail(node,frame.current.rows[i]);});
    return node;
  });

  function hidePeers() {
    try { window.ApexPeers?.hide(); }
    catch { if(peers) peers.hidden=true; }
  }
  function bookRows(s) {
    try { window.ApexPeers?.show(s); }
    catch { hidePeers(); }
  }
  function proof(reason=''){
    window.DashboardHealth?.report(state,frame,reason,classic,frame?{value:live.call?.value||live.now}:null);
  }

  function labels(v,kept) {
    // docs/187 item 8: a score that was valid up to 5 s ago stays, with its age once over 2 s.
    const reading=v.score!=null ? tag(v.score)+' · '+esc(v.grade) :
      kept?.held ? tag(kept.value.score)+' · '+esc(kept.value.grade)+aged(kept.age) :
      v.coverage>=thin ? `<b class="ins-partial">${sig(v.net)} pts</b> observed` :
      v.coverage>0 ? '· Too little evidence' : '· Awaiting inputs';
    return `${esc(v.strike??'—')} ${v.side==='CE'?'Call':'Put'} ${reading}`;
  }

  // ---- One total and one call (docs/187 item 6). Display only. -------------
  const callCfg=model?.CALL||{hold_s:5,age_s:2,take:20,away:-20,min:3};
  const aged=age=>Number.isFinite(age)&&age>callCfg.age_s?` <i class="ins-aged">${Math.max(1,Math.round(age))}s ago</i>`:'';
  let keepScore=null, keepCall=null, keepOther=null, wordCall=null, wordOther=null, live={score:null,call:null,other:null};
  const whole=n=>Number.isFinite(n)?(Math.round(n)>0?'+':Math.round(n)<0?'−':'')+Math.abs(Math.round(n)):'—';
  // The total as printed. A total that has not reached a line never prints as the line: +19.6, not +20.
  const shownTotal=n=>{
    const line=Number.isFinite(n) && [callCfg.take,callCfg.away].find(v=>Math.round(n)===v && Math.abs(n)<Math.abs(v));
    return line ? (n>0?'+':'−')+(Math.floor(Math.abs(n)*10+1e-9)/10).toFixed(1) : whole(n);
  };
  const crossing=c=>c.crossing?' · at the '+whole(c.crossing)+' line':'';
  // The call's own record. One versioned key; one row per account trade, so a
  // reload or a second tab can never count a trade twice.
  // The key carries the call's version, so the all-days record never mixes two versions; an old one stays unused.
  const recordKey='apex.liveCall.v'+(model?.CALL?.version||1);
  // Every row keeps the version of the call it was taken under (none saved = version 1). Only this version's trades are
  // counted: a changed weight is a different call.
  const callVersion=callCfg.version||1;
  let ledgerRows=null, ledgerSig='';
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
    if(changed) try { localStorage.setItem(recordKey,JSON.stringify({v:1,trades:rows})); } catch { /* memory only */ }
    return rows;
  }
  const rupees=n=>(n>0?'+':n<0?'−':'')+'₹'+Math.abs(Math.round(n)).toLocaleString('en-IN');
  function recordLine(s) {
    const rows=recordUpdate(s,frame?.reviews), day=typeof s?.now==='string'?s.now.slice(0,10):'';
    const sum=only=>{
      const c={take:[0,0],cheaper:[0,0],away:[0,0]};
      for(const r of Object.values(rows)) if(c[r.b] && !r.k && r.v===callVersion && (!only || r.d===day)){ c[r.b][1]++; c[r.b][0]+=r.w; }
      return c;
    };
    // Money beside the wins: a high share of small wins can still lose. Shown only when every counted trade has its money.
    const cash=['take','cheaper','away'].map(b=>{
      const x=Object.values(rows).filter(r=>r.b===b && !r.k && r.v===callVersion);
      return x.length && x.every(r=>Number.isFinite(r.m)) ? {take:'TAKE',cheaper:'CHEAPER',away:'AWAY'}[b]+' '+rupees(x.reduce((n,r)=>n+r.m,0)) : '';
    }).filter(Boolean).join(' · ');
    const mine=Object.values(rows).filter(r=>r.v===callVersion), late=mine.filter(r=>r.k==='late').length, none=mine.filter(r=>r.k==='missing'||!r.k&&r.b==='none').length;
    const left=[late?late+' first read late':'',none?none+' without a call':''].filter(Boolean).join(' · ');
    const older=Object.values(rows).filter(r=>r.v!==callVersion).length;
    const all=sum(false), today=sum(true), n=c=>c.take[1]+c.cheaper[1]+c.away[1];
    const say=c=>`TAKE ${c.take[0]} won of ${c.take[1]} · CHEAPER ${c.cheaper[0]} won of ${c.cheaper[1]} · AWAY ${c.away[0]} won of ${c.away[1]}`;
    return `<div class="ins-call-record" title="Account trades entered while the call showed each state, and how many ended up after charges. The state is the call within 2 seconds of the purchase. It never decided a trade. Kept in this browser."><small>Its own record</small>`+
      `<span>${say(all)}</span>${cash?`<span>after charges · ${cash}</span>`:''}<span class="ins-call-today">today · ${say(today)}</span>`+
      (n(all)<20?`<em>${n(all)?'Only '+n(all)+' trade'+(n(all)===1?'':'s')+' counted':'No trade counted yet'} · the call is unproven</em>`:'')+(left?`<span class="ins-call-today">not counted: ${left}</span>`:'')+(older?`<span class="ins-call-today">${older} under an older version of the call, not counted here</span>`:'')+'</div>';
  }
  function cheaper(s,a) {
    const h=(s.heroes||[]).filter(r=>r?.rr===a.side && r.strike===a.strike);
    const q=h.length===1?h[0]:null;
    return q && Number.isFinite(q.bid) && q.bid>0 && Number.isFinite(q.ask) && q.ask>q.bid && Number.isFinite(q.age_s) && q.age_s>=0 && q.age_s<=3 ?
      ` · near ₹${q.bid.toFixed(2)} (the bid) · ask ₹${q.ask.toFixed(2)}` : '';
  }
  const callTip=c=>'Display only. It places and changes no order. '+(c.holding&&c.bucket==='away'?'It does not sell: the trade’s own exit rules decide. ':'')+
    `Total ${shownTotal(c.total)} from ${c.n} of ${c.of} readings, each counting the same.${(k=>k?` ${k} more ${k===1?'is':'are'} shown but not counted.`:'')((c.rows||[]).filter(x=>x.weight===0).length)} +${callCfg.take} or more is green, ${callCfg.away} or less is red, between is amber. Fewer than ${callCfg.min} readings give no call.`;
  function steadyNow() {
    live={score:null,call:null,other:null};
    if(!frame || !state || !model?.steady) return;
    const a=frame.current, at=Number.isFinite(a.at)?a.at:state.published_s, key=model.steadyKey(state,a);
    live.score=model.steady(keepScore,key,at,a.score!=null?{score:a.score,grade:a.grade,coverage:a.coverage}:null);
    keepScore=live.score.keep;
    let c=null;
    try { c=model.callTotal(state,a,window.apexPanelData); } catch { c=null; }
    live.now=c;
    const w=model.steadyWord(wordCall,key,at,c);
    wordCall=w.keep;
    live.call=model.steady(keepCall,key,at,c && c.bucket!=='none'?w.call:null);
    keepCall=live.call.keep;
    if(frame.other){
      let o=null;
      try { o=model.callTotal(state,frame.other,window.apexPanelData); } catch { o=null; }
      live.otherNow=o;
      const otherKey=model.steadyKey(state,frame.other), ow=model.steadyWord(wordOther,otherKey,at,o);
      wordOther=ow.keep;
      live.other=model.steady(keepOther,otherKey,at,o && o.bucket!=='none'?ow.call:null);
      keepOther=live.other.keep;
    } else keepOther=wordOther=null;
  }
  // One mark a reading, always in the same order: who is for, who is against, who has not answered.
  function pips(c) {
    const d=model.callDepth?.(c);
    if(!d) return '';
    const word=m=>m.way==null?'no answer':m.way>0?'for':m.way<0?'against':'neither way';
    const say=`${d.up} for, ${d.down} against, ${d.neither} neither, ${d.missing} no answer`;
    return `<span class="ins-pips" role="img" aria-label="${say}" title="${say}">`+
      d.marks.map(m=>`<i class="${m.way==null?'off':m.way>0?'up':m.way<0?'down':'mid'}" title="${esc(m.label)} · ${word(m)}">${m.way==null?'○':m.way>0?'▲':m.way<0?'▼':'●'}</i>`).join('')+
      `</span>${d.thin?`<span class="ins-thin" title="Only ${d.up+d.down} readings take a side">THIN</span>`:''}`;
  }
  function movedMark() {
    const m=keepMoved;
    if(!m) return '';
    const one=(m.left.length?m.left:m.joined), what=m.left.length&&m.joined.length?'answers changed':
      (one.length===1?esc(one[0]):one.length+' readings')+(m.left.length?' left':' joined');
    return `<span class="ins-moved" title="This part of the move is not the market: the average is now taken over other readings.">${whole(m.by)}: ${what}</span>`;
  }
  // The same call, one line, at the top of the position card (first screen).
  function topCall(c,a,s,tone,price) {
    if(!callTop) return;
    if(!c){ callTop.hidden=true; callTop.title=''; set(callTop,''); return; }
    callTop.hidden=false;
    callTop.title=callTip(c);
    set(callTop,`<span class="ins-call-badge ${tone}">${esc(c.badge)}${esc(price)}</span>`+
      `<b class="ins-${c.bucket==='none'?'quiet':Math.round(c.total)>0?'plus':Math.round(c.total)<0?'minus':'quiet'}">${c.bucket==='none'?'—':shownTotal(c.total)}</b>`+
      `<small>total of ${c.n} of ${c.of} readings · ${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'} · ${s.pos?'held':'not bought'}${crossing(c)}${live.call?.held?aged(live.call.age):''}</small>`+
      `<i>display only · details ↓</i>`);
  }
  // One reading of the call. A row with weight 0 is shown but never counted, and says so; the total itself is the model's.
  function callChip(r) {
    const none=r.x==null, shown=!none && r.weight===0, up=r.x>.05, down=r.x<-.05;
    const tip=none?'nothing to say now, left out of the total':shown?'reads '+whole(100*r.x)+' · shown only, not counted in the total':'counts '+whole(100*r.x)+' of ±100';
    return `<span class="${none?'quiet off':shown?'quiet':up?'met':down?'bad':'quiet'}" title="${esc(r.label)} · ${tip}">`+
      `<i>${none?'–':up?'▲':down?'▼':'●'}</i> ${esc(r.label)}${none?'':' '+whole(100*r.x)}${shown?' · not counted':''}</span>`;
  }
  function renderCall() {
    if(!callBox) return;
    if(!frame || !state || !live.call){ set(callBox,''); topCall(null); return; }
    const s=state, a=frame.current;
    const c=live.call.value||live.now||{bucket:'none',badge:'NOT ENOUGH READINGS',tone:'quiet',total:null,n:0,of:0,rows:[],holding:!!s.pos};
    const tones={plus:'met',minus:'bad',need:'need',quiet:'quiet'};
    const pos=c.bucket!=='none'&&Number.isFinite(c.total)?Math.max(0,Math.min(100,(c.total+100)/2)):null;
    const leg=`${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'}`;
    const where=s.pos?'held':'candidate · not bought';
    const short=a.depthShort?'<span class="need" title="The visible bids do not take the whole quantity. The rest of a sale would go lower than shown.">depth short</span>':'';
    const price=!s.pos && !live.call.held && c.bucket==='cheaper'?cheaper(s,a):'';
    const chips=(c.rows||[]).map(callChip).join('');
    let other='';
    const o=live.other?.value||live.otherNow;
    if(!s.pos && frame.other && o)
      other=`<div class="ins-call-other"><small>Other side</small> ${esc(frame.other.strike??'—')} ${frame.other.side==='CE'?'Call':'Put'} · `+
        `<b class="${tones[o.tone]||'quiet'}">${esc(o.badge)}</b>${o.bucket==='none'?'':' · '+shownTotal(o.total)} · ${o.n} of ${o.of} readings${live.other?.held?aged(live.other.age):''}</div>`;
    topCall(c,a,s,tones[c.tone]||'quiet',price);
    set(callBox,`<div class="ins-call-main"><span class="ins-call-badge ${tones[c.tone]||'quiet'}" title="${esc(callTip(c))}">${esc(c.badge)}${esc(price)}</span>`+
      `<div class="ins-call-total"><b class="ins-${c.bucket==='none'?'quiet':tone(Math.round(c.total))}">${c.bucket==='none'?'—':shownTotal(c.total)}</b><small>total · −100 to +100${crossing(c)}</small></div>`+
      `<div class="ins-call-meter" aria-hidden="true"><u></u>${pos==null?'':`<i style="left:${pos.toFixed(1)}%"></i>`}</div>`+
      `<div class="ins-call-count"><b>${c.n} of ${c.of}</b> readings<small>${leg} · ${where}${live.call.held?aged(live.call.age):''}</small></div>${short}</div>`+
      `<div class="ins-badges ins-call-chips">${chips}</div>${other}${recordLine(s)}`+
      `<div class="ins-call-note">A display. It trades nothing${s.pos?' and sells nothing: the exit rules decide':''}.</div>`);
    callOf={strike:a.strike,side:a.side};
    const how=c.bucket==='none'?'waiting':live.call.held&&live.call.age>callCfg.age_s?'old':'live',mark={id:model.steadyKey(s,a),at:live.call.keep?.at??a.at,why:c.n+' of '+c.of+' readings'};
    for(const box of [callBox,callTop]) window.PanelState?.set(box,how,mark);
  }

  // Old tab journals also contain the six weighted contributions. Only use
  // the frozen values, never the current balance or the trade result.
  function entryReading(e) {
    if(e.score!=null) return tag(e.score)+' '+esc(e.grade);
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
  function factsHtml(f) {
    if(!f || typeof f!=='object') return '';
    const tones={plus:'met',minus:'bad',need:'need',quiet:'quiet'};
    const cell=v=>v==null||v===''?'—':typeof v==='number'?(Number.isFinite(v)?String(+v.toFixed(2)):'—'):String(v).slice(0,120);
    const badges=Array.isArray(f.badges)?f.badges.slice(0,10).filter(b=>b&&b.text).map(b=>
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
  function explain(target,r,heading) {
    // A new mark need not destroy the minute tables, and a changed AVWAP
    // need not replace the adjacent support and resistance column.
    set(target,'<div></div><div></div><div></div><div></div><div></div>');
    const [lead,facts,points,charts,items]=target.children;
    set(lead,heading+`<p>${esc(r.detail)}</p>`+
      (r.reason && r.reason!==r.detail?`<p>${esc(r.reason)}</p>`:''));
    set(facts,factsHtml(r.facts));
    set(points,contributions(r));
    set(charts,matrix(r.matrix));
    set(items,r.items.length?`<ul>${r.items.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>`:'');
  }
  function detail(card,r) {
    try { explain(card.lastElementChild,r,`<div class="ins-meta">${r.quality?`Reading ${sig(r.value)} · Quality ${pct(100*r.quality)} · ${sig(r.points)} of ${r.budget} points`:`Unavailable · ${r.budget} points held back`}</div>`);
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
  function entryVerdict(e){
    if(e.score==null)return 'Insufficient evidence to judge this entry.';
    if(e.grade==='Well supported')return 'Supported at entry. A subsequent loss does not change that reading.';
    if(e.grade==='Poorly supported')return 'Opposed at entry. A subsequent win does not resolve that conflict.';
    return 'Mixed at entry. No decisive confirmation in the captured evidence.';
  }
  function history() {
    if(!review.open || !state) return;
    const logs=frame?.reviews || (typeof state.now==='string' && Array.isArray(state.trades)
      ? (calc?.review(state)||[]).filter(r=>!r.held) : []);
    const rupees=n=>'₹'+n.toLocaleString('en-IN');
    const basisWord={sweep:'order book',touch:'top quote',ltp:'no quote'};
    // One line per stage that was actually captured. A missing stage is named.
    const stageLine=(st,isHeld)=>{
      if(!st) return '<p class="ins-stages">Fill, exit-decision and close readings were not captured for this trade in this tab.</p>';
      // docs/183 C-03. A gap is shown as a gap, a late first look under its
      // real name, and an amended reading beside the original.
      const also=x=>(Array.isArray(x.also)?x.also:x.also?[x.also]:[]).map(v=>' · '+(v.capturedBy==='observer'?'observer':'tab')+' saw '+sig(v.net)+' at '+esc(v.clock)).join('');
      const one=(label,x,extra='')=>!x?`<span class="ins-wait"><i>${label}</i> not captured</span>`:
        x.gap?`<span class="ins-wait"><i>${label}</i> no reading · ${esc(x.note||'gap')}${x.reason?' · '+esc(x.reason):''}</span>`:
        `<span><i>${label}</i> ${esc(x.clock)} · ${x.coverage>=thin||x.score!=null?sig(x.net)+' pts on ':'thin · '}${number(x.coverage)} covered${x.score!=null?' · '+esc(x.grade):''}`+
        `${Number.isSafeInteger(x.qty)&&Number.isSafeInteger(x.bidQty)?' · bid '+x.bidQty+'/'+x.qty:''}${x.mark_stale?' · stale mark':''}${extra}${x.wasGap?' · filled from the '+(x.capturedBy==='observer'?'observer':'tab'):''}${also(x)}</span>`;
      const secs=n=>Number.isFinite(n)?number(n)+' s':'—';
      const d=st.decision, c=st.close;
      return '<p class="ins-stages">'+
        (st.fill?one('Fill',st.fill,' · '+secs(st.fill.lag)+' after the fill'):
          st.first?one('First seen',st.first,' · '+secs(st.first.lag)+' after the fill, not a fill reading'):one('Fill',null))+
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
      return `<article><div><strong>${esc(t.time_in)} · ${esc(t.strike)} ${esc(t.rr)} · ${esc(name(t.src))}</strong>
        <span>${held?'Holding':closed}</span></div>`+stageLine(st,held)+
        (e?`<p>${entryReading(e)} · ${e.capturedBy==='observer'?'Session observer':'Tab'} · ${esc(e.clock)} · ${number(e.lead)} s before trigger · estimated ${esc(e.qty??'—')} units</p>
          <p>${esc(entryVerdict(e))}${e.revisedFrom?' Revised pre-trigger capture · earlier '+esc(e.revisedFrom.clock)+' '+esc(e.revisedFrom.grade)+' from '+esc(e.revisedFrom.capturedBy)+'.':''}</p>${commentary(e.text)}${e.split?'<details><summary>Points at entry</summary>'+ledger(e.split,e.score)+'</details>':''}`:'<p>Entry evidence unavailable. No valid matching pre-trigger observation was captured.</p>')+'</article>';
    }).join('');
    // After the close the call is gone; what it did stays readable here.
    const over=paused&&(state?.phase==='CLOSED'||state?.feed==='DONE');
    set(el('insHistory'),(over?recordLine(state):'')+(paused?'<p>Last reported closed trades only. Current conditions are unavailable.</p>':'')+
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
      `<strong>${r.label} · ${esc(v.strike)} ${v.side} ${tag(r.value)}</strong>`));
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
    const sweep=a.sizeBasis==='sweep';       // since 24 Dec the size check is a sale into all visible bids, not the top bid alone
    const size=depth!==null && qty!==null && (sweep ? depth>0 : depth>=qty);
    const pill=(label,ok)=>`<span class="${ok?'met':'need'}">${esc(label)}</span>`;
    return pill(enough?'Coverage ≥ 75 (grade needs more)':`Need ${gap<.01?'<0.01':Number(gap.toFixed(2))} more coverage pts`,enough)+
      pill(a.flowReady?'10s flow matched':'Need matched 10s flow',a.flowReady)+
      pill(sweep?`Size: visible bids · top bid ${depth??'—'} / ${qty??'—'} units`:`Top bid ${depth??'—'} / ${qty??'—'} units`,size)+
      (a.rows[1].observer && a.rows[1].observer!=='Streaming'?pill(a.rows[1].observer,false):'');
  }
  function basketRows() {
    const target=el('insBasketRows');
    if(!target || !frame || state.pos || !el('insBasket').open) return;
    let html='';
    for(const rr of ['CE','PE']) for(const [offset,role] of [[0,'ATM'],[1,'1 ITM'],[2,'2 ITM'],[-1,'1 OTM']]) {
      const k=state.atm+(rr==='CE'?-1:1)*offset*50;
      const a=Number.isFinite(k) && frame.candidates?.get(`NIFTY|OPT|${state.w0}|${k}|${rr}`);
      const label=`${Number.isFinite(k)?k:'—'} ${rr}`;
      const selected=frame.current.side===rr && frame.current.strike===k;
      const name=a?`<button type="button" data-rr="${rr}" data-k="${k}" aria-pressed="${selected}">${label}</button>`:label;
      html+=`<tr${selected?' class="ins-focus"':''}><th scope="row">${name}<small>${role}</small></th>`+
        (a?`<td>${a.coverage>=thin||a.score!=null?tag(a.net):a.coverage?'thin':'—'}</td><td>${covered(a.coverage)}</td><td>${a.bidQty??'—'} / ${a.qty??'—'}</td><td>${a.score!=null?esc(a.grade):'Withheld'}</td>`:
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
    try { renderCall(); } catch { if(callBox) set(callBox,''); if(callTop) callTop.hidden=true; }
    // The six rows and the sentences are behind the fold: not built while it is closed.
    if(!main.open || fold?.open===false)return;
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
      const menu='<option value="">Follow ATM</option>'+allowed.map(k=>`<option value="${k}">${k} ${side}</option>`).join('');
      set(choice,menu);
      choice.value=strike==null?'':String(strike);
    }
    cards.forEach((c,i)=>{
      const r=a.rows[i], b=c.querySelector('b');
      text(b,sig(r.value)); b.className='ins-'+tone(r.value);
      const scope=r.face||r.scope ? (r.face||r.scope)+' · ' : '';
      // docs/187 item 8: seller pressure says what its zero means. Its arithmetic is unchanged.
      const rec6=r.facts?.record, split6=rec6 && (Math.round(rec6.sell_value_moving)||Math.round(rec6.sell_value_fixed));
      const state6=r.id!=='sellers' ? '' : !r.quality ? 'no data · ' : typeof r.value==='number' && Math.abs(r.value)<.005 ?
        (split6 ? 'unclear · two methods disagree · ' : 'no side · wing prices level · ') : '';
      text(c.querySelector('small'),state6+scope+(r.quality ? `${sig(r.points)} pts · ${number(r.quality*r.budget)}/${r.budget} covered`:awaiting(r)));
      if(c.open) detail(c,r);
    });
    const contract=`${a.strike??'—'} ${a.side} · ${state.pos?.mark_stale?'Held · stale mark':state.pos?'Held':'Estimate'} · ${a.qty??'—'} units`;
    const balance=`<div class="ins-balance" aria-hidden="true"><i style="width:${a.n/2}%"></i><i style="width:${a.p/2}%"></i></div>`;
    const atEntry=state.pos?(e?`<div class="ins-diff">Pre-trigger · ${entryReading(e)} · ${esc(e.clock)} · ${e.score!=null && a.score!=null?`Change ${sig(a.score-e.score)} pts`:'Change unavailable'}${changes(a,e)}</div>`:
      '<div class="ins-diff">Entry evidence unavailable · Current readings only</div>'):'';
    const result=a.score!=null ? `${tag(a.score)} <strong>${esc(a.grade)}</strong>` :
      a.coverage>=thin ? `<b class="ins-partial">${sig(a.net)}</b><strong>Observed points · ungraded</strong>` :
      a.coverage>0 ? `<strong>Too little evidence · ${sig(a.net)} on ${number(a.coverage)} covered</strong>` : '<strong>Awaiting inputs</strong>';
    let three='';
    try {
      const tones={plus:'met',minus:'bad',need:'need',quiet:'quiet'};
      three='<div class="ins-badges ins-dials" role="group" aria-label="Direction, evidence and exit">'+
        model.dials(a).map(d=>`<span class="${tones[d.tone]||'quiet'}"><i>${esc(d.k)}</i> ${esc(d.text)}</span>`).join('')+'</div>';
    } catch { three=''; }
    const status=a.score!=null?'Combined score' : 'Grade withheld';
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
      facts('Conductor books, trade card and commentary appear on a fill.',[[state.pos_pending?'Order pending':'Flat']]);
    set(el('insReadout'),`<div class="ins-metrics"><div><small>${esc(contract)}</small><div>${result}</div></div>
      <div>${balance}<small>Against ${number(a.n)} · In favour ${number(a.p)} · Conflict ${a.conflict==null?'—':pct(a.conflict*100)}</small></div>
      <div><strong>${covered(a.coverage)} covered</strong><small>${status} · Range ${sig(a.lo)} to ${sig(a.hi)}</small></div></div>
      ${three}${commentary(a.text)}${atEntry}${context}`);
    showLedger();
    history();
  }
  function strikes(s) {
    return [...new Set((s.heroes||[]).filter(r=>r?.rr===side && Number.isFinite(r.strike)).map(r=>r.strike))]
      .sort((a,b)=>a-b).filter(k=>side==='CE'?k<=s.atm+50:k>=s.atm-50);
  }
  function pauseReason(s,stale) {
    if(stale)return 'Scores paused · dashboard data stale';
    if(s.blackout?.on){
      const why=model?.guardCause?.(s.blackout.why);
      return 'Scores paused · data guard · '+(why||'waiting for clean inputs');
    }
    if(s.feed && s.feed!=='LIVE' && (s.mode==='live'||['DEAD','RECONNECTING','CONNECTING'].includes(s.feed)))
      return 'Scores paused · feed '+(['DEAD','RECONNECTING','CONNECTING'].includes(s.feed)?s.feed:'unavailable');
    if(s.health?.lag_s>5)return 'Scores paused · market lag over 5s';
    if(s.conductor?.inputs?.paused)return 'Scores paused · conductor inputs paused';
    return 'Scores paused · waiting for fresh evidence';
  }
  // The last call stays on a pause, dated and without its colour, for the same contract and fill only.
  let callOf=null;
  function restCall(message,ended){
    let id=null;try{id=callOf&&!ended&&!state?.pos?.unresolved&&!state?.pos?.adjustment&&!state?.pos?.stale?model.steadyKey(state,callOf):null;}catch{ /* nothing is kept */ }
    const how=ended?'none':'paused',o={id,why:message,word:'session closed'};
    if(callBox && !window.PanelState?.set(callBox,how,o)) {set(callBox,'');window.PanelState?.set(callBox,how,o);}
    if(callTop && (callTop.hidden || !window.PanelState?.set(callTop,how,o))) topCall(null);
  }
  function pause(message='Scores paused · waiting for fresh evidence',local=false,left=null){
    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }
    clearTimeout(queued);queued=null;paintKey='';
    if(!local)hidePeers();
    // Only the headline and status change during recovery. A countdown
    // is conditional on fresh inputs and never predicts entry permission.
    const headline=Number.isFinite(left)&&left>=0 ? message+
      (left>0?' · '+Math.ceil(left)+'s of clean data still needed':' · awaiting guard release') : message;
    const ended=state?.phase==='CLOSED'||state?.feed==='DONE';
    if(paused===message){ restCall(message,ended); set(el('insHeadline'),esc(headline)); proof(headline); return; }
    paused=message; frame=null;
    // A pause is a break: nothing is held across it.
    keepScore=keepCall=keepOther=null; live={score:null,call:null,other:null};
    restCall(message,ended);
    if(!local) {
      // docs/183 C-01. A pause loses market continuity, not the day. The
      // calculators keep dated, completed evidence and drop the rest.
      try { calc && (calc.interrupt ?? calc.reset)('page pause'); } catch { calc=null; }
    }
    window.SessionPanel?.clear(ended?'none':'paused',message,state);
    heldStrip(null);
    for(const id of ['insAnchors','insReadout','insLedgerBody','insPositioning','insRequirements'])
      if(el(id)) set(el(id),'');
    for(const card of cards){
      const mark=card.querySelector('b');
      text(mark,'—');mark.className='';
      text(card.querySelector('small'),'Unavailable');
      set(card.lastElementChild,esc(message));
    }
    set(el('insHeadline'),esc(headline));
    el('insContent').hidden=classic||ended;watch.hidden=classic||ended;
    window.PanelState?.set(el('insDetails'),ended?'none':'paused',{why:message});
    if(local){
      set(el('insReadout'),'Grade withheld · '+esc(message));
    }
    try{history();}catch{set(el('insHistory'),'Entry review unavailable.');}
    menuKey='';menu();proof(headline);
  }
  function checkAge(limit) {
    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }   // app.js calls this every 250 ms
    if (state?.mode==='live' && state.feed!=='DONE' && state.phase!=='CLOSED' && performance.now()-arrived>limit){
      window.syncTradePanels?.(state,true);
      pause('State updates paused · waiting for a fresh market snapshot');
    }
  }
  function paint() {
    clearTimeout(queued);queued=null;
    if(paused || !frame)return;
    if(classic || document.hidden){proof();return;}
    const s=state, a=frame.current;
    painted=performance.now();
    window.PanelState?.set(el('insDetails'),'live',{id:'rows'});
    heldStrip(s.pos?frame:null);
    el('insContent').hidden=false; watch.hidden=false;
    const count=s.mode==='live' && a.rows[1]?.scope ? ' · Nifty '+esc(a.rows[1].scope) : '';
    const available=a.rows.filter(r=>r.quality>0).length;
    set(el('insHeadline'),`<span>${labels(a,live.score)} · ${covered(live.score?.held?live.score.value.coverage:a.coverage)} covered${s.pos?.mark_stale?' · stale mark':''}</span>`+
      (frame.other?`<span>ATM · ${labels(frame.other)} · ${covered(frame.other.coverage)} covered</span>`:'')+
      `<span>${available}/6 factors${count} · ${frame.sessionStamp?'Observer '+esc(a.clock):'Tab · '+esc(a.clock)}</span>`);
    const watchStatus=el('insWatchStatus');
    if(watchStatus) set(watchStatus,`${a.strike??'—'} ${esc(a.side)} `+(lights(a.rows[0].facts?.steps)||'· AVWAP not available'));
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
    try{steadyNow();}catch{ /* the reading itself is unaffected */ }
    delayedPaint();
  }
  function update(s,interactive=false) {
    try {
      if (!s) return;
      state=s; host.hidden=classic;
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
      if (document.body.classList.contains('stale') || s.blackout?.on || s.health?.lag_s>5 || s.conductor?.inputs?.paused ||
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
      if(!model.validLag(s)){
        if(!paused)(calc.interrupt ?? calc.reset)('lag');
        pause('Market lag unavailable or outside the verified range',true);return;
      }
      const scope=[s.now?.slice(0,10),s.mode,s.w0,s.champion].join('/');
      if (lastScope!==scope) { strike=null; lastScope=scope; calc?.reset(); }
      paused=false;
      if (strike!=null && !strikes(s).includes(strike)) strike=null;
      frame=calc.next(s,side,strike);
      try{frame=window.SessionPanel?.choose(s,frame,calc)||frame;}catch{ /* retain fresh tab reading */ }
      try{steadyNow();}catch{ live={score:null,call:null,other:null}; }
      if (classic) {
        // The one call sits on the position card, which the original view keeps. It stays current there.
        watch.hidden=true;paintKey='';
        try { renderCall(); } catch { topCall(null); }
        proof();return;
      }
      // Every publication above was scored and journalled. Only combine DOM
      // paints during a burst of flat, equivalent-status messages. The normal
      // 500 ms cadence, held positions and changes of status paint immediately.
      const a=frame.current;
      const key=[scope,s.reconnects,!!s.pos,s.atm,a.side,a.strike,a.grade,frame.other?.grade,a.pending,
        a.essential,frame.reviews.length,live.call?.value?.bucket,!!live.call?.held,live.other?.value?.bucket,...a.rows.map(r=>r.scope||!!r.quality)].join('/');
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
  main.addEventListener('toggle',()=>{expanded(); proof(paused||'');});
  fold?.addEventListener('toggle',()=>{expanded(); proof(paused||'');});
  callTop?.addEventListener('click',()=>jump('insCall'));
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
  const links=[['peerBooks','Conductor books'],['heldcard','Held trade · factor changes'],['marketEvidence','LIVE scores'],['insCall','One total and one call'],['insHow','How to read the total'],['insDetails','Six rows and sentences'],['insBasket','Compare eight premiums'],['insReview','Entry review'],
    ['proofDetails','Dashboard status'],['insReadout','Combined reading'],['insLedger','Points by factor'],['insMethod','Score method'],
    ['sessionRoom','All-in scenarios'],['sessionZones','Level history'],['sessionBreadth','Cash anchors'],
    ['sessionQueue','Order events'],['sessionRisk','Writer pressure'],['sessionHealth','Availability'],
    ['swatch','Side Watch'],['insWatch','Anchor & level detail'],...ids.map((id,i)=>[id,factors[i]])];
  const visited=new Set(links.map(x=>x[0]));
  for(const node of document.querySelectorAll('main > section')) {
    if(!node.id) node.id='jump-'+node.classList[0];
    if(!visited.has(node.id)) links.push([node.id,node.getAttribute('aria-label')||node.id]);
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
        const inset=bar && getComputedStyle(bar).position==='sticky' ? bar.getBoundingClientRect().height : 0;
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
  window.ApexInsights={update,pause,checkAge,show(){jump('marketEvidence');}};
  if(typeof S!=='undefined' && S) update(S);
})();
