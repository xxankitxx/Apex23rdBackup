--- insight-levels.js
+++ insight-levels.js
@@ -974,7 +974,18 @@
         through:through||null,rule:modern?'chart+rolling21':'clock45',swings:stats.swings,imp_max:stats.imp,
         sampled_lines:stats.sampled,err_max:stats.err,wicks:stats.wicks,holes:stats.holes,min_span:stats.span,
         shared,earlier:earlier.length,expiry:a.expiry||null,fut_expiry:f?.expiry||null};
-      return {badges:badges.slice(0,10).map(x=>({text:clip(x.text),tone:x.tone})),tables,record};
+      return {badges:badges.slice(0,10).map(x=>({text:clip(x.text),tone:x.tone})),tables,record,steps:steps(r)};
+    }
+    // Four lights for the owner's sequence (docs 194 section 4). Display only, read from the
+    // same setup() result. pass, fail, wait (its turn or its time has not come), blind (not seen).
+    function steps(r) {
+      const x=r?.fwd, b=r?.own?.stage, o=r?.opp?.stage, seen=!!x&&!!b&&!!o&&live&&valid(r.own.prior)&&valid(r.opp.prior);
+      const first=!seen||x.run===null?'blind':x.tilt?'fail':x.k15?'pass':x.run>0?'wait':'fail';
+      const five=!seen?'blind':first!=='pass'||!x.k5?'wait':x.k5.held&&x.c1!==false?'pass':'fail';
+      const one=!seen?'blind':five==='fail'?'fail':five!=='pass'||x.c1===null?'wait':x.state==='chart'?'pass':'fail';
+      return [['15m '+(opposite==='PE'?'put':'call')+' below',first],
+        ['Futures',!future?'blind':future.points>0?'pass':future.points<0?'fail':'wait'],
+        ['5m bounce',five],['1m hold',one]].map(([label,state])=>({label,state}));
     }
     if(!covered) {
       const k=s.pos?.strike??s.atm, r=pairFor(k);
--- insights.js
+++ insights.js
@@ -262,6 +262,15 @@
   }
   // Badges first, then bounded tables. Every value is escaped. A factor
   // supplies these beside its reading. They never feed back into a score.
+  // The owner's AVWAP sequence as four lights. A shape and a word go with each colour.
+  const STEP={pass:['met','✓','passed'],fail:['bad','✗','failed'],wait:['need','○','waiting'],blind:['','?','cannot be seen']};
+  function lights(list) {
+    if(!Array.isArray(list)||!list.length)return '';
+    return '<span class="ins-badges ins-steps">'+list.slice(0,4).map(x=>{
+      const [tone,sign,word]=STEP[x?.state]||STEP.blind;
+      return `<span class="${tone}" title="${esc(x.label+' · '+word)}" aria-label="${esc(x.label+' '+word)}">${sign} ${esc(x.label)}</span>`;
+    }).join('')+'</span>';
+  }
   function factsHtml(f) {
     if(!f || typeof f!=='object') return '';
     const tones={plus:'met',minus:'bad',need:'need',quiet:'quiet'};
@@ -562,7 +571,7 @@
       (frame.other?`<span>ATM · ${labels(frame.other)} · ${covered(frame.other.coverage)} covered</span>`:'')+
       `<span>${available}/6 factors${count} · ${frame.sessionStamp?'Observer '+esc(a.clock):'Tab · '+esc(a.clock)}</span>`);
     const watchStatus=el('insWatchStatus');
-    if(watchStatus) text(watchStatus,`${a.strike??'—'} ${a.side} · AVWAP ${sig(a.rows[0].value)} · Levels ${sig(a.rows[4].value)}`);
+    if(watchStatus) set(watchStatus,`${a.strike??'—'} ${esc(a.side)} `+(lights(a.rows[0].facts?.steps)||'· AVWAP not available'));
     expanded();
     try{sideDetail();}catch{
       set(el('insAnchors'),'Anchor detail unavailable.');
--- insights.css
+++ insights.css
@@ -183,6 +183,7 @@
 /* Per-factor drill-down: badges, then bounded tables (docs/182). */
 .ins-badges { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 4px; }
 .ins-badges span { padding:3px 9px; border-radius:999px; font:600 13px/1.4 "Segoe UI",sans-serif; background:#1b2f3d; color:#b2c9d7; }
+.ins-steps { display:inline-flex; margin:0 0 0 8px; vertical-align:middle; }
 .ins-badges .met { background:#0e3130; color:#7de6ce; }
 .ins-badges .need { background:#372d20; color:#ffcf8d; }
 .ins-badges .bad { background:#3a1f24; color:#ff9c9b; }
