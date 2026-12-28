--- insight-flows.js
+++ insight-flows.js
@@ -268,7 +268,7 @@
     if(!bySweep) badges.push({text:'Size test for the grade: top bid only · '+(full?'met':'not met'),tone:full?'plus':'need'});
     else {
       badges.push({text:'Size test for the grade: sweep of visible bids · '+(sized?'met':'not met'),tone:sized?'plus':'need'});
-      if(sized && exit.verdict!=='top' && exit.verdict!=='sweep') badges.push({text:'Depth short · '+
+      if(sized && exit.verdict!=='top' && exit.verdict!=='sweep') badges.push({text:(exit.verdict==='short'?'Depth short · ':'Depth not read · ')+
         (sw?`visible bids take ${num(sw.units)} of ${num(qty)}`:`only the top bid is visible, ${num(top.units)} of ${num(qty)}`),tone:'need'});
     }
     const strong=track?.strongest||null;
@@ -319,7 +319,7 @@
         p.cls,p.size,p.rel,p.volume,p.explained,p.age,p.state+(p.now?' '+p.now:''),p.confidence])});
     const record={qty:units(qty)?qty:null,exit_verdict:exit?exit.verdict:null,exit_source:exit?.source??null,
       size_test_top_only:!!full,size_test:bySweep?'sweep':'top',size_test_met:bySweep?sized:!!full,
-      depth_short:bySweep?sized && exit.verdict!=='top' && exit.verdict!=='sweep':null,top_bid:top?top.price:null,top_shown:top?top.shown:null,top_units:top?top.units:null,
+      depth_short:bySweep?sized && exit.verdict==='short':null,depth_unknown:bySweep?sized && exit.verdict==='unknown':null,top_bid:top?top.price:null,top_shown:top?top.shown:null,top_units:top?top.units:null,
       top_gross:top?top.gross:null,top_fees:top?top.fees:null,top_net:top?top.net:null,
       sweep_avg:sw?sw.avg:null,sweep_units:sw?sw.units:null,sweep_levels:sw?sw.levels:null,
       sweep_gross:sw?sw.gross:null,sweep_fees:sw?sw.fees:null,sweep_net:sw?sw.net:null,
@@ -357,10 +357,10 @@
     const bySweep = sweepDay(s);
     const drill=queueFacts(side,k,qty,now,s,r,full,fill,bidQty,bySweep,valid,slim), exit=drill.exit;
     const sized = bySweep ? !!(valid && units(qty) && exit?.top) : full;
-    const depthShort = bySweep && sized && exit.verdict!=='top' && exit.verdict!=='sweep';
+    const depthShort = bySweep && sized && exit.verdict==='short', depthUnknown = bySweep && sized && exit.verdict==='unknown';
     const meta = {strike:k, ready, essential: !!(sized && ready),
       bid:valid ? r.bid : null, bidQty, fullBid:full ? r.bid : null,
-      sizeBasis:bySweep?'sweep':'top', depthShort};
+      sizeBasis:bySweep?'sweep':'top', depthShort, depthUnknown};
     // Keep only the validated current endpoint and an observed baseline clock.
     // A prior row that exists but fails matching is never a cold tab.
     if(sized && (!old || ready) && synced(r) && units(r.ttq) && units(r.aqty) &&
@@ -373,7 +373,7 @@
       !valid ? 'No matching fresh bid and depth size.' : !units(qty) ? 'No full quantity to compare.' :
       (full ? 'Top bid covers ' : 'Top bid covers only ') + Math.min(qty,bidQty) + ' of ' + qty +
       ' units at ₹' + r.bid.toFixed(2) + (full ? ' before fees.' : bySweep ?
-        (depthShort ? '. Depth short: the visible bids do not take the rest.' : '. The rest sells into the lower visible bids.') :
+        (depthShort ? '. Depth short: the visible bids do not take the rest.' : depthUnknown ? '. The lower bids were not read at this moment.' : '. The rest sells into the lower visible bids.') :
         '. The top-bid test excludes deeper prices.');
     const items = [size];
     // Reported beside the size test. Never a substitute for it.
--- insight-model.js
+++ insight-model.js
@@ -243,6 +243,7 @@
       !Number.isSafeInteger(b)||b<1 ? {tone:'need',text:'Exit · top-bid size unavailable for '+whole(q)+' units'} :
       b>=q ? {tone:'plus',text:'Exit · top bid shows '+whole(b)+' for '+whole(q)+' units'} :
       a.sizeBasis==='sweep' && a.exitVerdict==='sweep' && a.sweepAvg ? {tone:'plus',text:'Exit · visible bids take all '+whole(q)+' near ₹'+two(a.sweepAvg)+' · top bid '+whole(b)} :
+      a.sizeBasis==='sweep' && a.exitVerdict!=='short' ? {tone:'need',text:'Exit · lower bids not read · top bid covers '+whole(b)+' of '+whole(q)+' units'} :
       a.sizeBasis==='sweep' ? {tone:'need',text:'Exit · depth short · top bid covers '+whole(b)+' of '+whole(q)+' units'} :
       a.exitVerdict==='sweep' && a.sweepAvg ? {tone:'need',text:'Exit · top bid '+whole(b)+' of '+whole(q)+' · visible bids take all near ₹'+two(a.sweepAvg)} :
       {tone:'minus',text:'Exit · top bid covers '+whole(b)+' of '+whole(q)+' units'+(a.exitVerdict==='short'?' · visible bids fall short':'')};
@@ -523,6 +524,33 @@
       return {keep:prev,value:prev.value,age:at-prev.at,held:true};
     return {keep:null,value:null,age:null,held:false};
   }
+  // One line for the held trade: what the account would have left or lost if
+  // the WHOLE position were sold at the bids last seen, after charges. Read
+  // from the observer's published sale (analysis.queue). Display only.
+  // `prev` is the last full reading {key,...}. It is kept for the same fill
+  // with its real age, and withheld after SALE.drop_s. Nothing is estimated.
+  const SALE=Object.freeze({fresh_s:3,drop_s:10});
+  function saleLine(prev,s,pack,now) {
+    const p=s?.pos;
+    if(!p) return {keep:null,text:'',tone:'quiet',state:'flat'};
+    const key=JSON.stringify([p.key,p.t_in,p.qty]), q=pack?.analysis?.queue, x=q?.exit, r=q?.result;
+    let keep=prev?.key===key?prev:null;
+    const at=x?Math.min(x.quoteAt,x.depthAt):NaN, units=x?.verdict==='top'?x.top?.units:x?.sweep?.units;
+    const paid=num(p.fill_entry)&&num(p.buy_fee)?p.fill_entry*p.qty+p.buy_fee:null;
+    // The same contract, quantity and fill, priced after the purchase. The
+    // debit ties the money to this fill, so an earlier trade's cannot appear.
+    const ours=q?.held===true && q.k===p.strike+'|'+p.rr && q.qty===p.qty && num(at) && num(p.t_in) && at>=p.t_in &&
+      num(now) && at<=now+1 && (!keep || at>=keep.at);
+    if(ours && ['top','sweep','short'].includes(x.verdict) && Number.isSafeInteger(units))
+      keep={key,at,units,qty:p.qty,net:x.verdict!=='short' && units===p.qty && r?.basisKind==='account' && !r.unpriced &&
+        num(r.netRs) && paid!==null && num(r.debit) && Math.abs(r.debit-paid)<.02 ? r.netRs : null,est:p.fill_in!=='sweep'};
+    const age=keep && num(now)?Math.max(0,now-keep.at):Infinity;
+    if(!keep || age>SALE.drop_s) return {keep,text:'Net if sold unknown',tone:'need',state:'unknown'};
+    const n=Math.round(keep.net);
+    const money=keep.net===null?'unknown':(keep.est?'~':'')+(n<0?'−':n>0?'+':'')+'₹'+Math.abs(n).toLocaleString('en-IN');
+    return {keep,text:`Net if sold ${money} · ${whole(keep.units)}/${whole(keep.qty)} units · ${Math.round(age)}s ago`,
+      tone:keep.net===null||age>SALE.fresh_s?'need':n>0?'plus':n<0?'minus':'quiet',state:keep.units<keep.qty?'short':age>SALE.fresh_s?'old':'live'};
+  }
   // The key a held value belongs to: the contract, the fill and the count of sales.
   const steadyKey=(s,a)=>JSON.stringify([s?.now?.slice(0,10),s?.w0,a?.strike,a?.side,
     s?.pos?[s.pos.key,s.pos.t_in]:null,Array.isArray(s?.trades)?s.trades.length:0,s?.trades?.[0]?.t_out??null]);
@@ -610,7 +638,7 @@
       exitVerdict:['top','sweep','short','unknown'].includes(flow.exitVerdict)?flow.exitVerdict:null,
       sweepAvg:valid(flow.sweepAvg)&&flow.sweepAvg>0?flow.sweepAvg:null,flowReady:flow.ready===true,
       // docs/187 item 8: which size test graded this reading ('top' before SWEEP_FROM).
-      sizeBasis:flow.sizeBasis==='sweep'?'sweep':'top',depthShort:flow.depthShort===true,
+      sizeBasis:flow.sizeBasis==='sweep'?'sweep':'top',depthShort:flow.depthShort===true,depthUnknown:flow.depthUnknown===true,
       at:s.published_s,clock:s.now.slice(11),text:null};
     // Only a displayed reading carries the drill-down tables.
     if(!slim)result.context=context(s);
@@ -1093,5 +1121,5 @@
     }
     return 'waiting for clean inputs';
   }
-  window.ApexEvidence={CALL,callTotal,callState,callRecord,steady,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
+  window.ApexEvidence={CALL,SALE,saleLine,callTotal,callState,callRecord,steady,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
 })();
--- insight-research.js
+++ insight-research.js
@@ -344,6 +344,11 @@
     const matching=age(t,depthAt,3)&&positive(h.depth_bid)&&Math.abs(h.depth_bid-h.bid)<=.011&&units(h.depth_bqty);
     const top=!h.offBand&&matching&&units(h.bqty)?[[h.depth_bid,Math.min(h.bqty,h.depth_bqty)]]:null;
     const one=why=>({why,top,quoteAt:top?heroAt:null,depthAt:top?depthAt:null});
+    // The held row may carry its own bids, read in one moment with its quote.
+    if(top&&ladderOK(h.bids,false)&&Math.abs(h.bids[0][0]-h.bid)<=.011){
+      const bids=capped(h.bids,h.bqty,h.depth_bqty);
+      if(bids)return {bids,top,quoteAt:heroAt,depthAt,engine:true};
+    }
     if(!depth)return one('Five-level ladder not visible for this contract');
     if(!aligned(depth,t,made)||!ladderOK(depth.asks,true)||!ladderOK(depth.bids,false)||
         depth.asks[0][0]<depth.bids[0][0]||Math.abs(depth.asks[0][0]-h.ask)>.011||
@@ -368,7 +373,7 @@
     if(after!=null&&(!positive(after)||lad.quoteAt<after||lad.depthAt<after))
       return none('Waiting for a post-fill quote and depth');
     return {...proceeds(bids,qty,s.slice_limit,!!lad.bids),why:lad.bids?null:lad.why,
-      basis:'Sale proceeds at displayed bids after modelled sell charges · not profit',source:lad.bids?'Observer ladder':'Engine top bid',levels:lad.bids?Math.min(lad.bids.length,5):1,
+      basis:'Sale proceeds at displayed bids after modelled sell charges · not profit',source:lad.engine?'Engine ladder':lad.bids?'Observer ladder':'Engine top bid',levels:lad.bids?Math.min(lad.bids.length,5):1,
       quoteAt:lad.quoteAt,depthAt:lad.depthAt,validUntil:Math.min(lad.quoteAt,lad.depthAt)+3};
   }
 
--- insights.js
+++ insights.js
@@ -25,6 +25,17 @@
   let state=null, frame=null, side='CE', strike=null, paused=false, classic=false, lastScope='';
   let lastStamp=null, arrived=0, menuKey='';
   let painted=-Infinity,queued=null,paintKey='';
+  // The sale line lives outside the score host: a pause or the original view never hides it, its age just grows.
+  const saleBox=el('saleLine'); let sale=null, saleClock=null;
+  function saleTick() {
+    if(!saleBox || !model?.saleLine) return;
+    const s=state, held=s?.mode==='live' && !!s.pos;
+    const now=saleClock?saleClock.t+(performance.now()-saleClock.p)/1000:NaN;
+    const v=model.saleLine(sale,held?s:null,held?frame?.pack:null,now);
+    sale=v.keep; saleBox.hidden=!held;
+    text(saleBox,v.text);
+    if(saleBox.dataset.tone!==v.tone) saleBox.dataset.tone=v.tone;
+  }
   const setting='apex.marketEvidence.hidden';
   try {classic=localStorage.getItem(setting)==='1';} catch { /* private window */ }
   function heldStrip(snapshot) {
@@ -180,7 +191,7 @@
     const pos=c.bucket!=='none'&&Number.isFinite(c.total)?Math.max(0,Math.min(100,(c.total+100)/2)):null;
     const leg=`${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'}`;
     const where=s.pos?'held':'candidate · not bought';
-    const short=a.depthShort?'<span class="need" title="The visible bids do not take the whole quantity. The rest of a sale would go lower than shown.">depth short</span>':'';
+    const short=a.depthShort?'<span class="need" title="The visible bids do not take the whole quantity. The rest of a sale would go lower than shown.">depth short</span>':a.depthUnknown?'<span class="need" title="The lower bids were not read at this moment. This is not a sign of a thin market.">depth not read</span>':'';
     const price=!s.pos && c.bucket==='cheaper'?cheaper(s,a):'';
     const chips=(c.rows||[]).map(callChip).join('');
     let other='';
@@ -505,6 +516,7 @@
     return 'Scores paused · waiting for fresh evidence';
   }
   function pause(message='Scores paused · waiting for fresh evidence',local=false,left=null){
+    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }
     clearTimeout(queued);queued=null;paintKey='';
     if(!local)hidePeers();
     // Only the headline and status change during recovery. A countdown
@@ -543,6 +555,7 @@
     menuKey='';menu();proof(headline);
   }
   function checkAge(limit) {
+    try{saleTick();}catch{ if(saleBox) saleBox.hidden=true; }   // app.js calls this every 250 ms
     if (state?.mode==='live' && state.feed!=='DONE' && state.phase!=='CLOSED' && performance.now()-arrived>limit){
       window.syncTradePanels?.(state,true);
       pause('State updates paused · waiting for a fresh market snapshot');
@@ -602,6 +615,7 @@
     try {
       if (!s) return;
       state=s; host.hidden=classic;
+      if(Number.isFinite(s.gateway_time_s??s.published_s)) saleClock={t:s.gateway_time_s??s.published_s,p:performance.now()};
       if(s.mode==='live'){
         try{window.beginNiftyBreadth?.();}catch{ /* other sources remain available */ }
         try { window.SessionPanel?.load(s,calc,p=>observerReady(s,p)); }
--- insights.css
+++ insights.css
@@ -228,7 +228,9 @@
 /* the same call as one line at the top of the position card */
 .pos-call { display:flex; flex-wrap:wrap; align-items:center; gap:6px 14px; width:100%; padding:8px 18px; margin:0; border:0; border-bottom:1px solid var(--line);
   background:#0b1f2c; color:#d6e5ee; font:400 14px/1.4 var(--txt); font-variant-numeric:tabular-nums; text-align:left; cursor:pointer; position:relative; z-index:1; }
-.pos-call[hidden] { display:none; }
+.pos-call[hidden], .sale-line[hidden] { display:none; }
+.sale-line { padding:6px 18px; font:700 18px/1.3 var(--num); font-variant-numeric:tabular-nums; color:#b7cbd9; position:relative; z-index:1; }
+.sale-line[data-tone="plus"] { color:#5ee6ae; } .sale-line[data-tone="minus"] { color:#ff9885; } .sale-line[data-tone="need"] { color:#ffcf8d; }
 .pos-call:hover, .pos-call:focus-visible { background:#102b3a; outline:none; }
 .pos-call .ins-call-badge { font-size:16px; padding:4px 12px; }
 .pos-call > b { font:700 22px/1 var(--num); }
