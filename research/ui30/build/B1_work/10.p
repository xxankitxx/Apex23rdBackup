--- insights.js
+++ insights.js
@@ -72,7 +72,7 @@
   // ---- One total and one call (docs/187 item 6). Display only. -------------
   const callCfg=model?.CALL||{hold_s:5,age_s:2,take:20,away:-20,min:3};
   const aged=age=>Number.isFinite(age)&&age>callCfg.age_s?` <i class="ins-aged">${Math.round(age)}s ago</i>`:'';
-  let keepScore=null, keepCall=null, keepOther=null, live={score:null,call:null,other:null};
+  let keepMoved=null, keepScore=null, keepCall=null, keepOther=null, live={score:null,call:null,other:null};
   const whole=n=>Number.isFinite(n)?(Math.round(n)>0?'+':Math.round(n)<0?'−':'')+Math.abs(Math.round(n)):'—';
   // The call's own record. One versioned key; one row per account trade, so a
   // reload or a second tab can never count a trade twice.
@@ -143,7 +143,12 @@
     let c=null;
     try { c=model.callTotal(state,a,window.apexPanelData); } catch { c=null; }
     live.now=c;
+    const was=keepCall;
     live.call=model.steady(keepCall,key,at,c && c.bucket!=='none'?c:null);
+    // docs/194 3.1: say for 10 s when the total moved because a reading left or joined, not because the market did.
+    const moved=was && was.key===key && live.call.value && !live.call.held ? model.callMoved?.(was.value,live.call.value) : null;
+    if(moved) keepMoved={key,at,...moved};
+    else if(keepMoved && (keepMoved.key!==key || !(at>=keepMoved.at && at-keepMoved.at<=10))) keepMoved=null;
     keepCall=live.call.keep;
     if(frame.other){
       let o=null;
@@ -153,6 +158,23 @@
       keepOther=live.other.keep;
     } else keepOther=null;
   }
+  // One mark a reading, always in the same order: who is for, who is against, who has not answered.
+  function pips(c) {
+    const d=model.callDepth?.(c);
+    if(!d) return '';
+    const word=m=>m.way==null?'no answer':m.way>0?'for':m.way<0?'against':'neither way';
+    const say=`${d.up} for, ${d.down} against, ${d.neither} neither, ${d.missing} no answer`;
+    return `<span class="ins-pips" role="img" aria-label="${say}" title="${say}">`+
+      d.marks.map(m=>`<i class="${m.way==null?'off':m.way>0?'up':m.way<0?'down':'mid'}" title="${esc(m.label)} · ${word(m)}">${m.way==null?'○':m.way>0?'▲':m.way<0?'▼':'●'}</i>`).join('')+
+      `</span>${d.thin?`<span class="ins-thin" title="Only ${d.up+d.down} readings take a side">THIN</span>`:''}`;
+  }
+  function movedMark() {
+    const m=keepMoved;
+    if(!m) return '';
+    const one=(m.left.length?m.left:m.joined), what=m.left.length&&m.joined.length?'answers changed':
+      (one.length===1?esc(one[0]):one.length+' readings')+(m.left.length?' left':' joined');
+    return `<span class="ins-moved" title="This part of the move is not the market: the average is now taken over other readings.">${whole(m.by)}: ${what}</span>`;
+  }
   // The same call, one line, at the top of the position card (first screen).
   function topCall(c,a,s,tone,price) {
     if(!callTop) return;
@@ -161,7 +183,7 @@
     callTop.title=callTip(c);
     set(callTop,`<span class="ins-call-badge ${tone}">${esc(c.badge)}${esc(price)}</span>`+
       `<b class="ins-${c.bucket==='none'?'quiet':Math.round(c.total)>0?'plus':Math.round(c.total)<0?'minus':'quiet'}">${c.bucket==='none'?'—':whole(c.total)}</b>`+
-      `<small>total of ${c.n} of ${c.of} readings · ${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'} · ${s.pos?'held':'not bought'}${live.call?.held?aged(live.call.age):''}</small>`+
+      pips(c)+movedMark()+`<small>total of ${c.n} of ${c.of} readings · ${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'} · ${s.pos?'held':'not bought'}${live.call?.held?aged(live.call.age):''}</small>`+
       `<i>display only · details ↓</i>`);
   }
   // One reading of the call. A row with weight 0 is shown but never counted, and says so; the total itself is the model's.
@@ -191,8 +213,8 @@
     topCall(c,a,s,tones[c.tone]||'quiet',price);
     set(callBox,`<div class="ins-call-main"><span class="ins-call-badge ${tones[c.tone]||'quiet'}" title="${esc(callTip(c))}">${esc(c.badge)}${esc(price)}</span>`+
       `<div class="ins-call-total"><b class="ins-${c.bucket==='none'?'quiet':tone(Math.round(c.total))}">${c.bucket==='none'?'—':whole(c.total)}</b><small>total · −100 to +100</small></div>`+
-      `<div class="ins-call-meter" aria-hidden="true"><u></u>${pos==null?'':`<i style="left:${pos.toFixed(1)}%"></i>`}</div>`+
-      `<div class="ins-call-count"><b>${c.n} of ${c.of}</b> readings<small>${leg} · ${where}${live.call.held?aged(live.call.age):''}</small></div>${short}</div>`+
+      `<div class="ins-call-meter" aria-hidden="true">${(d=>d&&d.missing&&pos!=null?`<s style="left:${((d.lo+100)/2).toFixed(1)}%;width:${((d.hi-d.lo)/2).toFixed(1)}%"></s>`:'')(model.callDepth?.(c))}<u></u>${pos==null?'':`<i style="left:${pos.toFixed(1)}%"></i>`}</div>`+
+      `<div class="ins-call-count"><b>${c.n} of ${c.of}</b> readings ${pips(c)}${movedMark()}<small>${leg} · ${where}${live.call.held?aged(live.call.age):''}</small></div>${short}</div>`+
       `<div class="ins-badges ins-call-chips">${chips}</div>${other}${recordLine(s)}`+
       `<div class="ins-call-note">A display. It trades nothing${s.pos?' and sells nothing: the exit rules decide':''}.</div>`);
   }
--- insight-model.js
+++ insight-model.js
@@ -496,6 +496,31 @@
     const total=n ? 100*sum/wsum : null;
     return {total,n,of,holding,rows,...callState(total,n,holding)};
   }
+  // How solid a total is, for the eye only (docs/194 3.1). Nothing here changes the total, its weights or its badge.
+  // marks: one per counted reading, in the fixed order: 1 for, -1 against, 0 answered neither way, null no answer.
+  // lo..hi: where the total would stand if every missing reading answered fully against or fully for.
+  // thin: three or fewer readings take a side, however many answered.
+  function callDepth(c) {
+    const r=(c?.rows||[]).filter(x=>x.weight>0);
+    if(!r.length) return null;
+    const got=r.filter(x=>x.x!=null), sum=got.reduce((n,x)=>n+x.weight*x.x,0), all=r.reduce((n,x)=>n+x.weight,0);
+    const miss=all-got.reduce((n,x)=>n+x.weight,0);
+    const marks=r.map(x=>({id:x.id,label:x.label,way:x.x==null?null:x.x>.05?1:x.x<-.05?-1:0}));
+    const up=marks.filter(m=>m.way===1).length, down=marks.filter(m=>m.way===-1).length;
+    return {marks,up,down,neither:got.length-up-down,missing:r.length-got.length,thin:up+down<=3,
+      lo:100*(sum-miss)/all,hi:100*(sum+miss)/all};
+  }
+  // The part of a move between two totals that comes only from readings leaving or joining. null when the same
+  // readings answered both times, or when that part is under three points.
+  function callMoved(a,b) {
+    if(!a || !b || a.holding!==b.holding || !num(a.total) || !num(b.total)) return null;
+    const had=new Map(a.rows.filter(x=>x.weight>0&&x.x!=null).map(x=>[x.id,x])), has=b.rows.filter(x=>x.weight>0&&x.x!=null);
+    const both=has.filter(x=>had.has(x.id)), joined=has.filter(x=>!had.has(x.id)), left=[...had.values()].filter(x=>!has.some(y=>y.id===x.id));
+    if(!both.length || !joined.length && !left.length) return null;
+    const w=both.reduce((n,x)=>n+x.weight,0), mean=pick=>100*both.reduce((n,x)=>n+x.weight*pick(x),0)/w;
+    const by=mean(x=>had.get(x.id).x)-a.total + b.total-mean(x=>x.x);
+    return Math.abs(by)>=3 ? {by,left:left.map(x=>x.label),joined:joined.map(x=>x.label)} : null;
+  }
   // One badge, three states. STAY AWAY while holding sells nothing: the exit rules decide.
   function callState(total,n,holding) {
     if(!(n>=CALL.min) || !num(total)) return {bucket:'none',badge:'NOT ENOUGH READINGS',tone:'quiet'};
@@ -1093,5 +1118,5 @@
     }
     return 'waiting for clean inputs';
   }
-  window.ApexEvidence={CALL,callTotal,callState,callRecord,steady,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
+  window.ApexEvidence={CALL,callTotal,callDepth,callMoved,callState,callRecord,steady,steadyKey,guardCause,create,assess,validLag,describe,dials,brief,context,peerView:peers,bookName,THIN,sig,pct,sideName,split,budgets:Object.freeze(owners.map(x=>x[2]))};
 })();
--- insights.css
+++ insights.css
@@ -210,6 +210,12 @@
 .ins-call-meter u { position:absolute; left:50%; top:-4px; bottom:-4px; width:1px; background:#d6e5ee; opacity:.55; }
 .ins-call-meter i { position:absolute; top:-5px; width:6px; height:20px; margin-left:-3px; border-radius:3px; background:#f1f8ff; box-shadow:0 0 0 2px #0d2230; transition:left .25s ease; }
 .ins-call-count { font-size:14px; color:#d6e5ee; }
+.ins-call-meter s { position:absolute; top:0; bottom:0; border-radius:999px; box-shadow:inset 0 0 0 2px #e2edf3; background:repeating-linear-gradient(135deg,rgba(226,237,243,.45) 0 3px,transparent 3px 7px); }
+.ins-pips { display:inline-flex; gap:3px; margin:0 6px; vertical-align:middle; }
+.ins-pips i { font-style:normal; font-size:15px; line-height:1; width:14px; text-align:center; }
+.ins-pips .up { color:#3ddc97; } .ins-pips .down { color:#ff6b5e; } .ins-pips .mid { color:#ffc24b; } .ins-pips .off { color:#b9cdd8; }
+.ins-thin,.ins-moved { display:inline-block; padding:1px 7px; border-radius:5px; font-size:12.5px; font-weight:700; margin-right:6px; }
+.ins-thin { background:#ffc24b; color:#10202b; } .ins-moved { color:#cfe6ff; box-shadow:inset 0 0 0 1px #6cb8ff; }
 .ins-call-count b { font:700 16px var(--num); }
 .ins-call-main > .need { font:600 13px/1.4 var(--txt); padding:3px 9px; border-radius:999px; background:#372d20; color:#ffcf8d; }
 .ins-call-chips { margin:8px 0 4px; }
