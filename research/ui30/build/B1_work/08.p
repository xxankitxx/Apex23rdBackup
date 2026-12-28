--- insight-stocks.js
+++ insight-stocks.js
@@ -549,7 +549,13 @@
     const reason = 'The latest minute, preceding four and preceding ten receive 60%, 25% and 15% of each stock’s weight. A full vote is twice the stock’s own usual one-minute move, measured on earlier minutes only (never under 0.05%; 0.10% until five earlier minutes exist), times the square root of the interval’s minutes. Sector and cumulative returns add no votes.';
     const split=tilt*value<0?' The earlier intervals outweigh the last minute in the other direction.':'';
     const score={support,opposition,covered,horizons,bridged,kept,value,quality,byWeight};
-    return {value,quality,detail:detail+split+' '+direction.trim(),reason,items,observer,attribution,scope:one.moves.length+'/50 scored',
+    // docs/194 idea 2. One short line for the card: who drives it, for or against THIS option,
+    // and how much of the index by WEIGHT was seen. A missing top-ten name comes first.
+    const gone=frame.listed.slice().sort((a,b)=>b.w-a.w).slice(0,10).filter(n=>!scored.has(n.sym)).map(n=>n.sym);
+    const seen=' · '+5*Math.floor(horizons[0]/5)+'% of Nifty seen', share=total?100*top/total:0, points=.20*(support-opposition);
+    const face=(gone.length ? gone[0]+(gone.length>1?' +'+(gone.length-1):'')+' missing' :
+      Math.abs(points)<.5 ? 'Stocks balanced' : (share>50?'Three':'Many')+' stocks '+(points>0?'help':'hurt'))+seen;
+    return {value,quality,face,top3:share,gone,detail:detail+split+' '+direction.trim(),reason,items,observer,attribution,scope:one.moves.length+'/50 scored',
       overlap:Math.min(support,opposition)*.20,facts:brief ? undefined : facts(frame,dir,t,one,score,bases[0])};
   }
 
--- insight-flows.js
+++ insight-flows.js
@@ -217,7 +217,10 @@
     if (force * db > 0 && force * mid > 0) {
       // The side whose shrinking lifts the imbalance left without being traded.
       const left=force>0 ? r.cls_s==='PULLED' || r.cls_so==='PULLED' : r.cls_b==='PULLED' || r.cls_bo==='PULLED';
-      if(left) return {...out,kind:'withdrawal'};
+      // docs/194 idea 3. The same 25% test on this window's own sizes: a queue that shrank
+      // four times more than everything traded was cancelled, whatever the averaged rate says.
+      const drop=size ? -(force>0?size[1]:size[0]) : 0;
+      if(left || drop>0 && dv<.25*drop) return {...out,kind:'withdrawal'};
       const scale = Math.max(.05, (old.ask - old.bid + r.ask - r.bid) / 2);
       const x=100 * Math.tanh(2 * force) * Math.tanh(Math.min(Math.abs(db), Math.abs(mid)) / scale);
       if(!sg) return {...out,x,kind:'unverified'};
@@ -435,11 +438,15 @@
       kind.kind==='unverified'?' · signed prints not published':kind.buy!=null?' · engine rates buy '+kind.buy+'/s, sell '+kind.sell+'/s, averaged with a ten-second half-life, may include older prints':'')+'.');
     items.push(`Direction-adjusted queue response · ${leg} ${own===null?'missing':sign(own,0)} · futures ${adjustedFuture===null?'missing':sign(adjustedFuture,0)}.`,
       names.join(' · '),'Target 40%, other premiums 35%, futures 25%. Measures change, so sustained imbalances can read zero. Volume cannot identify a particular fill or buyer.');
+    const x=now.changes.get(leg);
+    const face=own===null ? 'Waiting for queue history' : {aggression:x>0?'Buyers lifting the ask':x<0?'Sellers hitting the bid':'Call and put moved together',
+      unverified:'Price followed the queue, trades unproven',withdrawal:'Orders cancelled, not traded',build:'New orders, nothing traded',
+      quiet:'No trades in ten seconds',absorption:kind?.against==='ask'?'Buying absorbed at the ask':'Selling absorbed at the bid'}[kind?.kind]||'No clear buyer or seller';
     const why = Math.round(v) > 0 ? 'Supportive queues' : Math.round(v) < 0 ? 'Opposing queues' : 'No net confirmation';
     const scope=`${count}/${peers.length} other premiums`;
     const target=own===null ? unavailable : `${leg} bid ${sign(r.bid-b.bid,2)} over ${Math.round(now.t-old.t)}s.`;
     const detail=`${target} ${scope} matched. Futures ${adjustedFuture==null?'unavailable':'matched'}. ${size}`;
-    return {...reading(v,q,why,detail,items), ...meta,scope,overlap:.30*Math.min(pos,neg)};
+    return {...reading(v,q,why,detail,items), ...meta,face,scope,overlap:.30*Math.min(pos,neg)};
   }
 
   // Idea 4. Compare fixed pairs from independent REST snapshots. Aggregating
--- insight-model.js
+++ insight-model.js
@@ -37,7 +37,7 @@
       observer:id==='stocks'?r?.observer:undefined,
       // Structured drill-down for the page and the journal. Never read by the score.
       facts:r?.facts && typeof r.facts==='object' ? r.facts : undefined,
-      detail:r?.detail || r?.reason || 'No verified reading.', scope:r?.scope || '', matrix:r?.matrix,
+      detail:r?.detail || r?.reason || 'No verified reading.', scope:r?.scope || '', face:r?.face || '', matrix:r?.matrix,
       reason:r?.reason || '', items:Array.isArray(r?.items) ? r.items.slice(0,60) : []};
   };
 
--- insights.js
+++ insights.js
@@ -450,7 +450,7 @@
     cards.forEach((c,i)=>{
       const r=a.rows[i], b=c.querySelector('b');
       text(b,sig(r.value)); b.className='ins-'+tone(r.value);
-      const scope=r.scope ? r.scope+' · ' : '';
+      const scope=r.face||r.scope ? (r.face||r.scope)+' · ' : '';
       // docs/187 item 8: seller pressure says what its zero means. Its arithmetic is unchanged.
       const state6=r.id!=='sellers' ? '' : !r.quality ? 'no data · ' : typeof r.value==='number' && Math.abs(r.value)<.005 ? 'quiet · no seller stress seen · ' : '';
       text(c.querySelector('small'),state6+scope+(r.quality ? `${sig(r.points)} pts · ${number(r.quality*r.budget)}/${r.budget} covered`:awaiting(r)));
