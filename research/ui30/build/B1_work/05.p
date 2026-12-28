--- insight-model.js
+++ insight-model.js
@@ -394,7 +394,9 @@
     away:-20,       // total at or below this: STAY AWAY
     min:3,          // fewer readings than this: NOT ENOUGH READINGS
     hold_s:5,       // a valid reading stays on screen this long when the next is momentarily invalid
-    age_s:2,        // a held reading older than this shows its age
+    age_s:0,        // a held reading older than this shows its age: any held reading does
+    word_by:5,      // the WORD changes at once when the total is this far past a line,
+    word_s:10,      // or when it has stayed past the line this long. The number is never held back.
     // The size of a reading that counts as fully for (+1) or fully against (-1).
     full:Object.freeze({forecast:.25,reach:50,desks:3,premium:.5,lean:.5})
   });
@@ -499,11 +501,27 @@
   // One badge, three states. STAY AWAY while holding sells nothing: the exit rules decide.
   function callState(total,n,holding) {
     if(!(n>=CALL.min) || !num(total)) return {bucket:'none',badge:'NOT ENOUGH READINGS',tone:'quiet'};
-    const bucket=total>=CALL.take?'take':total<=CALL.away?'away':'cheaper';
+    return callWord(total>=CALL.take?'take':total<=CALL.away?'away':'cheaper',holding);
+  }
+  function callWord(bucket,holding) {
     const badge=holding ? {take:'HOLD',cheaper:'HOLD · WEAK',away:'STAY AWAY · exit rules decide'}[bucket] :
       {take:'TAKE',cheaper:'TAKE CHEAPER',away:'STAY AWAY'}[bucket];
     return {bucket,badge,tone:{take:'plus',cheaper:'need',away:'minus'}[bucket]};
   }
+  // Steadies the WORD only. The total, the count and the rows of `c` pass through untouched.
+  // `prev` is the last {key,at,bucket,since}: `since` is when the total first stood past the line.
+  // The word follows at once when the total is word_by past the line, else after word_s seconds.
+  // `crossing` is the line being crossed while the word waits. Trade records keep the raw state (callMark).
+  function steadyWord(prev,key,at,c) {
+    if(!c || c.bucket==='none' || !num(c.total) || !num(at)) return {keep:prev||null,call:c||null};
+    const raw=()=>({keep:{key,at,bucket:c.bucket,since:null},call:c});
+    if(!prev || prev.key!==key || at<prev.at || at-prev.at>CALL.hold_s || prev.bucket===c.bucket) return raw();
+    const order=['away','cheaper','take'], up=order.indexOf(c.bucket)>order.indexOf(prev.bucket);
+    const line=up ? (prev.bucket==='away'?CALL.away:CALL.take) : (prev.bucket==='take'?CALL.take:CALL.away);
+    const since=prev.since??at;
+    if(Math.abs(c.total-line)>=CALL.word_by || at-since>=CALL.word_s) return raw();
+    return {keep:{key,at,bucket:prev.bucket,since},call:{...c,...callWord(prev.bucket,c.holding),crossing:line}};
+  }
   // What a stage record keeps: the version (it fixes the weights), the bucket, the rounded
   // total, the count, and every reading asked by id: its value from -1 to +1, null when it
   // was missing. Counted or not, so the weights can be judged later.
@@ -530,21 +548,30 @@
   // it showed and how many ended up after charges. `reviews` is calc.review(s).
   // `counts` and `rows` hold this version's trades only. Every version found has its own
   // counts under `versions`. A record without a version is version 1.
+  // Only a call read within FILL_LAG seconds of the purchase is counted. A first reading later
+  // than that is listed under `late`, a trade with no call at all under `missing`.
   function callRecord(reviews) {
     const blank=()=>({take:[0,0],cheaper:[0,0],away:[0,0],none:[0,0]});
-    const out=blank(), versions={[CALL.version]:out}, rows=[];
+    const out=blank(), versions={[CALL.version]:out}, rows=[], late=[], missing=[];
     for(const r of Array.isArray(reviews)?reviews:[]){
-      const t=r?.trade, st=r?.stages, c=(st?.fill||st?.first)?.call;
-      if(!t || r.held || !c || !Object.hasOwn(out,c.b)) continue;
+      const t=r?.trade, st=r?.stages, c=st?.fill?.call, f=c?null:st?.first?.call;
+      if(!t || r.held) continue;
       const money=t.true_fill?t.net_rs:t.pnl_rs;
       if(!num(money) || !num(t.t_in) || typeof t.key!=='string') continue;
+      const id=t.key+'@'+t.t_in, won=money>0;
+      if(!c){
+        if(f && f.v===CALL.version && Object.hasOwn(out,f.b)) late.push({id,b:f.b,won,money,lag:st.first.lag??null});
+        else missing.push({id,won,money});
+        continue;
+      }
+      if(!Object.hasOwn(out,c.b)) continue;
       const v=c.v===undefined?1:c.v;
       if(!Number.isSafeInteger(v) || v<1) continue;
       const into=versions[v]??=blank();
       into[c.b][1]++; if(money>0) into[c.b][0]++;
-      if(v===CALL.version) rows.push({id:t.key+'@'+t.t_in,b:c.b,won:money>0,total:c.total??null});
+      if(v===CALL.version) rows.push({id,b:c.b,won,total:c.total??null,money});
     }
-    return {counts:out,rows,versions};
+    return {counts:out,rows,versions,late,missing};
   }
 
   function read(fn, s, side, aux) {
@@ -1093,5 +1120,5 @@
     }
     return 'waiting for clean inputs';
   }
-  window.ApexEvidence={CALL,callTotal,callState,callRecord,steady,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
+  window.ApexEvidence={CALL,callTotal,callState,callRecord,steady,steadyWord,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
 })();
