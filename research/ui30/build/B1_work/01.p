--- insights.js
+++ insights.js
@@ -156,7 +156,7 @@
   // The same call, one line, at the top of the position card (first screen).
   function topCall(c,a,s,tone,price) {
     if(!callTop) return;
-    if(!c){ callTop.hidden=true; set(callTop,''); return; }
+    if(!c){ callTop.hidden=true; callTop.title=''; set(callTop,''); return; }
     callTop.hidden=false;
     callTop.title=callTip(c);
     set(callTop,`<span class="ins-call-badge ${tone}">${esc(c.badge)}${esc(price)}</span>`+
@@ -644,7 +644,12 @@
       frame=calc.next(s,side,strike);
       try{frame=window.SessionPanel?.choose(s,frame,calc)||frame;}catch{ /* retain fresh tab reading */ }
       try{steadyNow();}catch{ live={score:null,call:null,other:null}; }
-      if (classic) {watch.hidden=true;paintKey='';proof();return;}
+      if (classic) {
+        // The one call sits on the position card, which the original view keeps. It stays current there.
+        watch.hidden=true;paintKey='';
+        try { renderCall(); } catch { topCall(null); }
+        proof();return;
+      }
       // Every publication above was scored and journalled. Only combine DOM
       // paints during a burst of flat, equivalent-status messages. The normal
       // 500 ms cadence, held positions and changes of status paint immediately.
@@ -725,7 +730,7 @@
   }
   function jump(id) {
     if (id==='view') {view(!classic);return;}
-    if (id==='marketEvidence' && classic) view(false);
+    if ((id==='marketEvidence'||id==='insCall') && classic) view(false);
     const node=el(id);
     if(!node || node.closest('[hidden]')) return;
     // Chrome can preserve the old scroll anchor as a neighbouring card expands.
