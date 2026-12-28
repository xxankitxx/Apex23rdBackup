--- insights.js
+++ insights.js
@@ -71,9 +71,15 @@
 
   // ---- One total and one call (docs/187 item 6). Display only. -------------
   const callCfg=model?.CALL||{hold_s:5,age_s:2,take:20,away:-20,min:3};
-  const aged=age=>Number.isFinite(age)&&age>callCfg.age_s?` <i class="ins-aged">${Math.round(age)}s ago</i>`:'';
-  let keepScore=null, keepCall=null, keepOther=null, live={score:null,call:null,other:null};
+  const aged=age=>Number.isFinite(age)&&age>callCfg.age_s?` <i class="ins-aged">${Math.max(1,Math.round(age))}s ago</i>`:'';
+  let keepScore=null, keepCall=null, keepOther=null, wordCall=null, wordOther=null, live={score:null,call:null,other:null};
   const whole=n=>Number.isFinite(n)?(Math.round(n)>0?'+':Math.round(n)<0?'−':'')+Math.abs(Math.round(n)):'—';
+  // The total as printed. A total that has not reached a line never prints as the line: +19.6, not +20.
+  const shownTotal=n=>{
+    const line=Number.isFinite(n) && [callCfg.take,callCfg.away].find(v=>Math.round(n)===v && Math.abs(n)<Math.abs(v));
+    return line ? (n>0?'+':'−')+(Math.floor(Math.abs(n)*10+1e-9)/10).toFixed(1) : whole(n);
+  };
+  const crossing=c=>c.crossing?' · at the '+whole(c.crossing)+' line':'';
   // The call's own record. One versioned key; one row per account trade, so a
   // reload or a second tab can never count a trade twice.
   // The key carries the call's version, so the all-days record never mixes two versions; an old one stays unused.
@@ -89,7 +95,8 @@
       const saved=JSON.parse(localStorage.getItem(recordKey)||'null');
       if(saved?.v===1 && saved.trades && typeof saved.trades==='object')
         for(const [id,r] of Object.entries(saved.trades).slice(-4000))
-          if(r && typeof r.d==='string' && ['take','cheaper','away','none'].includes(r.b) && (r.w===0||r.w===1)) ledgerRows[id]={d:r.d,b:r.b,w:r.w,v:Number.isSafeInteger(r.v)&&r.v>0?r.v:1};
+          if(r && typeof r.d==='string' && ['take','cheaper','away','none','missing'].includes(r.b) && (r.w===0||r.w===1)) ledgerRows[id]={d:r.d,b:r.b,w:r.w,v:Number.isSafeInteger(r.v)&&r.v>0?r.v:1,
+            ...(Number.isFinite(r.m)?{m:r.m}:{}),...(r.k==='late'||r.k==='missing'?{k:r.k}:{})};
     } catch { /* private window: this session only */ }
     return ledgerRows;
   }
@@ -97,34 +104,52 @@
     const rows=recordLoad();
     if(s?.mode!=='live' || typeof s.now!=='string' || !model?.callRecord) return rows;
     let found;
-    try { found=model.callRecord(reviews).rows; } catch { return rows; }
+    // k: none = the call within 2 s of the purchase, 'late' = first seen later, 'missing' = no call kept. Only the first counts.
+    try {
+      const all=model.callRecord(reviews);
+      found=[...all.rows,...(all.late||[]).map(r=>({...r,k:'late'})),...(all.missing||[]).map(r=>({...r,b:'missing',k:'missing'}))];
+    } catch { return rows; }
     const day=s.now.slice(0,10), sig=day+JSON.stringify(found);
     if(sig===ledgerSig) return rows;
     ledgerSig=sig;
     let changed=false;
     for(const r of found){
-      const old=rows[r.id], w=r.won?1:0;
+      let old=rows[r.id];
+      const w=r.won?1:0, rank=k=>k==='missing'?0:k==='late'?1:2;
+      // The purchase's own call may arrive after a late one (the observer's file). It takes the place; never the reverse.
+      if(old?.k && rank(r.k)>rank(old.k)) old=undefined;
       // 23 Dec review: the call first recorded for a trade stands; a later, differently-informed reading (the observer
       // has fewer readings than this page) must not rewrite which call the trade was taken under. Only the result settles.
       if(!old){ rows[r.id]={d:day,b:r.b,w,v:callVersion}; changed=true; }
       else if(old.w!==w){ old.w=w; changed=true; }
+      const row=rows[r.id];
+      if(!old && r.k) row.k=r.k;
+      if(Number.isFinite(r.money) && row.m!==r.money){ row.m=r.money; changed=true; }
     }
     if(changed) try { localStorage.setItem(recordKey,JSON.stringify({v:1,trades:rows})); } catch { /* memory only */ }
     return rows;
   }
+  const rupees=n=>(n>0?'+':n<0?'−':'')+'₹'+Math.abs(Math.round(n)).toLocaleString('en-IN');
   function recordLine(s) {
     const rows=recordUpdate(s,frame?.reviews), day=typeof s?.now==='string'?s.now.slice(0,10):'';
     const sum=only=>{
       const c={take:[0,0],cheaper:[0,0],away:[0,0]};
-      for(const r of Object.values(rows)) if(c[r.b] && r.v===callVersion && (!only || r.d===day)){ c[r.b][1]++; c[r.b][0]+=r.w; }
+      for(const r of Object.values(rows)) if(c[r.b] && !r.k && r.v===callVersion && (!only || r.d===day)){ c[r.b][1]++; c[r.b][0]+=r.w; }
       return c;
     };
+    // Money beside the wins: a high share of small wins can still lose. Shown only when every counted trade has its money.
+    const cash=['take','cheaper','away'].map(b=>{
+      const x=Object.values(rows).filter(r=>r.b===b && !r.k && r.v===callVersion);
+      return x.length && x.every(r=>Number.isFinite(r.m)) ? {take:'TAKE',cheaper:'CHEAPER',away:'AWAY'}[b]+' '+rupees(x.reduce((n,r)=>n+r.m,0)) : '';
+    }).filter(Boolean).join(' · ');
+    const mine=Object.values(rows).filter(r=>r.v===callVersion), late=mine.filter(r=>r.k==='late').length, none=mine.filter(r=>r.k==='missing'||!r.k&&r.b==='none').length;
+    const left=[late?late+' first read late':'',none?none+' without a call':''].filter(Boolean).join(' · ');
     const older=Object.values(rows).filter(r=>r.v!==callVersion).length;
     const all=sum(false), today=sum(true), n=c=>c.take[1]+c.cheaper[1]+c.away[1];
     const say=c=>`TAKE ${c.take[0]} won of ${c.take[1]} · CHEAPER ${c.cheaper[0]} won of ${c.cheaper[1]} · AWAY ${c.away[0]} won of ${c.away[1]}`;
-    return `<div class="ins-call-record" title="Account trades entered while the call showed each state, and how many ended up after charges. The state is the call at the first reading after the fill. Kept in this browser."><small>Its own record</small>`+
-      `<span>${say(all)}</span><span class="ins-call-today">today · ${say(today)}</span>`+
-      (n(all)<20?`<em>${n(all)?'Only '+n(all)+' trade'+(n(all)===1?'':'s')+' counted':'No trade counted yet'} · the call is unproven</em>`:'')+(older?`<span class="ins-call-today">${older} under an older version of the call, not counted here</span>`:'')+'</div>';
+    return `<div class="ins-call-record" title="Account trades entered while the call showed each state, and how many ended up after charges. The state is the call within 2 seconds of the purchase. It never decided a trade. Kept in this browser."><small>Its own record</small>`+
+      `<span>${say(all)}</span>${cash?`<span>after charges · ${cash}</span>`:''}<span class="ins-call-today">today · ${say(today)}</span>`+
+      (n(all)<20?`<em>${n(all)?'Only '+n(all)+' trade'+(n(all)===1?'':'s')+' counted':'No trade counted yet'} · the call is unproven</em>`:'')+(left?`<span class="ins-call-today">not counted: ${left}</span>`:'')+(older?`<span class="ins-call-today">${older} under an older version of the call, not counted here</span>`:'')+'</div>';
   }
   function cheaper(s,a) {
     const h=(s.heroes||[]).filter(r=>r?.rr===a.side && r.strike===a.strike);
@@ -133,25 +158,29 @@
       ` · near ₹${q.bid.toFixed(2)} (the bid) · ask ₹${q.ask.toFixed(2)}` : '';
   }
   const callTip=c=>'Display only. It places and changes no order. '+(c.holding&&c.bucket==='away'?'It does not sell: the trade’s own exit rules decide. ':'')+
-    `Total ${whole(c.total)} from ${c.n} of ${c.of} readings, each counting the same.${(k=>k?` ${k} more ${k===1?'is':'are'} shown but not counted.`:'')((c.rows||[]).filter(x=>x.weight===0).length)} +${callCfg.take} or more is green, ${callCfg.away} or less is red, between is amber. Fewer than ${callCfg.min} readings give no call.`;
+    `Total ${shownTotal(c.total)} from ${c.n} of ${c.of} readings, each counting the same.${(k=>k?` ${k} more ${k===1?'is':'are'} shown but not counted.`:'')((c.rows||[]).filter(x=>x.weight===0).length)} +${callCfg.take} or more is green, ${callCfg.away} or less is red, between is amber. Fewer than ${callCfg.min} readings give no call.`;
   function steadyNow() {
     live={score:null,call:null,other:null};
     if(!frame || !state || !model?.steady) return;
     const a=frame.current, at=Number.isFinite(a.at)?a.at:state.published_s, key=model.steadyKey(state,a);
-    live.score=model.steady(keepScore,key,at,a.score!=null?{score:a.score,grade:a.grade}:null);
+    live.score=model.steady(keepScore,key,at,a.score!=null?{score:a.score,grade:a.grade,coverage:a.coverage}:null);
     keepScore=live.score.keep;
     let c=null;
     try { c=model.callTotal(state,a,window.apexPanelData); } catch { c=null; }
     live.now=c;
-    live.call=model.steady(keepCall,key,at,c && c.bucket!=='none'?c:null);
+    const w=model.steadyWord(wordCall,key,at,c);
+    wordCall=w.keep;
+    live.call=model.steady(keepCall,key,at,c && c.bucket!=='none'?w.call:null);
     keepCall=live.call.keep;
     if(frame.other){
       let o=null;
       try { o=model.callTotal(state,frame.other,window.apexPanelData); } catch { o=null; }
       live.otherNow=o;
-      live.other=model.steady(keepOther,model.steadyKey(state,frame.other),at,o && o.bucket!=='none'?o:null);
+      const otherKey=model.steadyKey(state,frame.other), ow=model.steadyWord(wordOther,otherKey,at,o);
+      wordOther=ow.keep;
+      live.other=model.steady(keepOther,otherKey,at,o && o.bucket!=='none'?ow.call:null);
       keepOther=live.other.keep;
-    } else keepOther=null;
+    } else keepOther=wordOther=null;
   }
   // The same call, one line, at the top of the position card (first screen).
   function topCall(c,a,s,tone,price) {
@@ -160,8 +189,8 @@
     callTop.hidden=false;
     callTop.title=callTip(c);
     set(callTop,`<span class="ins-call-badge ${tone}">${esc(c.badge)}${esc(price)}</span>`+
-      `<b class="ins-${c.bucket==='none'?'quiet':Math.round(c.total)>0?'plus':Math.round(c.total)<0?'minus':'quiet'}">${c.bucket==='none'?'—':whole(c.total)}</b>`+
-      `<small>total of ${c.n} of ${c.of} readings · ${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'} · ${s.pos?'held':'not bought'}${live.call?.held?aged(live.call.age):''}</small>`+
+      `<b class="ins-${c.bucket==='none'?'quiet':Math.round(c.total)>0?'plus':Math.round(c.total)<0?'minus':'quiet'}">${c.bucket==='none'?'—':shownTotal(c.total)}</b>`+
+      `<small>total of ${c.n} of ${c.of} readings · ${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'} · ${s.pos?'held':'not bought'}${crossing(c)}${live.call?.held?aged(live.call.age):''}</small>`+
       `<i>display only · details ↓</i>`);
   }
   // One reading of the call. A row with weight 0 is shown but never counted, and says so; the total itself is the model's.
@@ -181,16 +210,16 @@
     const leg=`${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'}`;
     const where=s.pos?'held':'candidate · not bought';
     const short=a.depthShort?'<span class="need" title="The visible bids do not take the whole quantity. The rest of a sale would go lower than shown.">depth short</span>':'';
-    const price=!s.pos && c.bucket==='cheaper'?cheaper(s,a):'';
+    const price=!s.pos && !live.call.held && c.bucket==='cheaper'?cheaper(s,a):'';
     const chips=(c.rows||[]).map(callChip).join('');
     let other='';
     const o=live.other?.value||live.otherNow;
     if(!s.pos && frame.other && o)
       other=`<div class="ins-call-other"><small>Other side</small> ${esc(frame.other.strike??'—')} ${frame.other.side==='CE'?'Call':'Put'} · `+
-        `<b class="${tones[o.tone]||'quiet'}">${esc(o.badge)}</b>${o.bucket==='none'?'':' · '+whole(o.total)} · ${o.n} of ${o.of} readings${live.other?.held?aged(live.other.age):''}</div>`;
+        `<b class="${tones[o.tone]||'quiet'}">${esc(o.badge)}</b>${o.bucket==='none'?'':' · '+shownTotal(o.total)} · ${o.n} of ${o.of} readings${live.other?.held?aged(live.other.age):''}</div>`;
     topCall(c,a,s,tones[c.tone]||'quiet',price);
     set(callBox,`<div class="ins-call-main"><span class="ins-call-badge ${tones[c.tone]||'quiet'}" title="${esc(callTip(c))}">${esc(c.badge)}${esc(price)}</span>`+
-      `<div class="ins-call-total"><b class="ins-${c.bucket==='none'?'quiet':tone(Math.round(c.total))}">${c.bucket==='none'?'—':whole(c.total)}</b><small>total · −100 to +100</small></div>`+
+      `<div class="ins-call-total"><b class="ins-${c.bucket==='none'?'quiet':tone(Math.round(c.total))}">${c.bucket==='none'?'—':shownTotal(c.total)}</b><small>total · −100 to +100${crossing(c)}</small></div>`+
       `<div class="ins-call-meter" aria-hidden="true"><u></u>${pos==null?'':`<i style="left:${pos.toFixed(1)}%"></i>`}</div>`+
       `<div class="ins-call-count"><b>${c.n} of ${c.of}</b> readings<small>${leg} · ${where}${live.call.held?aged(live.call.age):''}</small></div>${short}</div>`+
       `<div class="ins-badges ins-call-chips">${chips}</div>${other}${recordLine(s)}`+
@@ -514,7 +543,7 @@
     if(paused===message){ set(el('insHeadline'),esc(headline)); proof(headline); return; }
     paused=message; frame=null;
     // A pause is a break: nothing is held across it.
-    keepScore=keepCall=keepOther=null; live={score:null,call:null,other:null};
+    keepScore=keepCall=keepOther=wordCall=wordOther=null; live={score:null,call:null,other:null};
     if(callBox) set(callBox,'');
     topCall(null);
     if(!local) {
@@ -558,7 +587,7 @@
     el('insContent').hidden=false; watch.hidden=false;
     const count=s.mode==='live' && a.rows[1]?.scope ? ' · Nifty '+esc(a.rows[1].scope) : '';
     const available=a.rows.filter(r=>r.quality>0).length;
-    set(el('insHeadline'),`<span>${labels(a,live.score)} · ${covered(a.coverage)} covered${s.pos?.mark_stale?' · stale mark':''}</span>`+
+    set(el('insHeadline'),`<span>${labels(a,live.score)} · ${covered(live.score?.held?live.score.value.coverage:a.coverage)} covered${s.pos?.mark_stale?' · stale mark':''}</span>`+
       (frame.other?`<span>ATM · ${labels(frame.other)} · ${covered(frame.other.coverage)} covered</span>`:'')+
       `<span>${available}/6 factors${count} · ${frame.sessionStamp?'Observer '+esc(a.clock):'Tab · '+esc(a.clock)}</span>`);
     const watchStatus=el('insWatchStatus');
@@ -650,7 +679,7 @@
       // 500 ms cadence, held positions and changes of status paint immediately.
       const a=frame.current;
       const key=[scope,s.reconnects,!!s.pos,s.atm,a.side,a.strike,a.grade,frame.other?.grade,a.pending,
-        a.essential,frame.reviews.length,live.call?.value?.bucket,live.other?.value?.bucket,...a.rows.map(r=>r.scope||!!r.quality)].join('/');
+        a.essential,frame.reviews.length,live.call?.value?.bucket,!!live.call?.held,live.other?.value?.bucket,...a.rows.map(r=>r.scope||!!r.quality)].join('/');
       const wait=240-(performance.now()-painted);
       if(!interactive && !s.pos && key===paintKey && wait>0) {
         if(queued==null) queued=setTimeout(delayedPaint,wait);
