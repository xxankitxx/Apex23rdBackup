--- insight-model.js
+++ insight-model.js
@@ -383,7 +383,8 @@
   const CALL=Object.freeze({
     // Goes up by one with EVERY change to a weight, a threshold, a scale or a reader below.
     // Trades taken under different versions are counted apart, never together.
-    version:3,      // 3 (24 Dec): the forecast is read while holding under either engine label
+    version:4,      // 4 (docs/194): every reading has an age limit; books = those holding now; the lean is read as numbers
+                    // 3 (24 Dec): the forecast is read while holding under either engine label
     // Equal weights, except two that are shown and not counted (weight 0, from version 2;
     // research/live23dec/L/SCORES.md). Reach is below zero on nearly every entry because its
     // target is twice as far as its stop. The win chance is one number per book at entry.
@@ -395,6 +396,9 @@
     min:3,          // fewer readings than this: NOT ENOUGH READINGS
     hold_s:5,       // a valid reading stays on screen this long when the next is momentarily invalid
     age_s:2,        // a held reading older than this shows its age
+    // How old a reading may be and still count, in seconds: about two of its writer's periods, so one missed write
+    // never blinks it and a stopped writer never counts. premium and desks are stamped by the minute.
+    old:Object.freeze({forecast:5,voice:5,sidewatch:150,premium:180,card:12,desks:180,lab:10}),
     // The size of a reading that counts as fully for (+1) or fully against (-1).
     full:Object.freeze({forecast:.25,reach:50,desks:3,premium:.5,lean:.5})
   });
@@ -405,6 +409,13 @@
   const HELD_ONLY=new Set(['winchance','reach','conditions','books','desks']);
   const unit=x=>Math.max(-1,Math.min(1,x));
   const num=x=>typeof x==='number' && valid(x);
+  // Live only: a source with a time must be young enough and not from the future. Without a time the caller's own test stands.
+  const young=(s,at,limit)=>s.mode!=='live' || !num(at) || !num(s.published_s) || s.published_s-at<=limit && at-s.published_s<=5;
+  // The same for a source stamped only 'HH:MM' (the minute it describes).
+  const youngMinute=(s,t,limit)=>{
+    const a=/^(\d\d):(\d\d)/.exec(typeof t==='string'?t:''), b=/^(\d\d):(\d\d)/.exec(typeof s.now==='string'?s.now.slice(11):'');
+    return s.mode!=='live' || !a || !b || Math.abs((b[1]-a[1])*3600+(b[2]-a[2])*60)<=limit;
+  };
   // Each reader returns a number in -1…+1, or null when it has nothing to say.
   // `x` is the set of side-file payloads the tab has. The observer reads the same files
   // itself while a trade is held (session_evidence.cjs, panelData).
@@ -421,6 +432,7 @@
       return c[1]?.[1]!=null && c[2]?.[1]!=null && num(t) && num(st) && t>=0 && st>=0 && t+st<=100 ? unit((t-st)/CALL.full.reach) : null;
     },
     forecast:(s,a)=>{
+      if(!young(s,s.forecast?.t,CALL.old.forecast)) return null;
       const rows=Array.isArray(s.forecast?.rows) ? s.forecast.rows.filter(r=>r && r.side===a.side) : [];
       // The engine labels a held contract "exe" while it would still buy it (pred.py, "exe" wins), so holding accepts both.
       const at=tag=>rows.find(r=>r.strike===a.strike && r.tag===tag);
@@ -429,53 +441,56 @@
     },
     conditions:s=>{
       const list=s.voice?.hold?.cond?.readings;
-      if(!Array.isArray(list) || !list.length) return null;
+      if(!Array.isArray(list) || !list.length || !young(s,s.voice.t,CALL.old.voice)) return null;
       let w=0,g=0;
       for(const r of list){ if(r?.dir>0)w++; else if(r?.dir<0)g++; }
       return (w-g)/list.length;
     },
     sidenow:(s,a)=>{
       const n=s.voice?.now;
-      if(!n || typeof n!=='object') return null;
+      if(!n || typeof n!=='object' || !young(s,s.voice.t,CALL.old.voice)) return null;
       if(n.side!=='CE' && n.side!=='PE') return 0;
       return num(n.score) ? (n.side===a.side?1:-1)*Math.min(4,Math.abs(n.score))/4 : null;
     },
     books:(s,a,x)=>{
+      // One population only: every other book, and only those HOLDING a side now. A book that has sold is not a vote.
+      // The account's own other book is on its own line of the panel; it never stands in for this list (docs/194).
       const v=x?.agree;
-      if(v && Array.isArray(v.agree) && Array.isArray(v.disagree) && v.agree.length+v.disagree.length>0)
-        return (v.agree.length-v.disagree.length)/(v.agree.length+v.disagree.length);
-      const rows=a?.context?.peers?.rows;
-      if(!Array.isArray(rows)) return null;
-      const f=rows.filter(r=>r.state==='for').length, g=rows.filter(r=>r.state==='against').length;
+      if(!v || !Array.isArray(v.agree) || !Array.isArray(v.disagree)) return null;
+      const f=v.agree.filter(r=>r?.held===true).length, g=v.disagree.filter(r=>r?.held===true).length;
       return f+g ? (f-g)/(f+g) : null;
     },
     sidewatch:(s,a,x)=>{
       const v=x?.side;
       if(!v || v.ok!==true || typeof s.now!=='string' || v.day!==s.now.slice(0,10) ||
-         num(v.made) && num(s.published_s) && s.mode==='live' && Math.abs(s.published_s-v.made)>200) return null;
+         !young(s,v.made,CALL.old.sidewatch)) return null;
       const w=a.side==='CE'?v.calls:v.puts;
       return w==='clear'?1:w==='away'?-1:w==='unsettled'?0:null;
     },
     premium:(s,a,x)=>{
       const v=x?.hold;
-      if(!v || v.ok!==true || !Array.isArray(v.events) || typeof s.now!=='string' || v.day && v.day!==s.now.slice(0,10)) return null;
+      if(!v || v.ok!==true || !Array.isArray(v.events) || typeof s.now!=='string' || v.day && v.day!==s.now.slice(0,10) ||
+         !youngMinute(s,v.t,CALL.old.premium)) return null;
       const live=v.events.filter(e=>e && e.active), own=live.some(e=>e.side===a.side), opp=live.some(e=>e.side!==a.side);
       return own===opp ? (own?0:null) : (own?1:-1)*CALL.full.premium;
     },
     desks:(s,a,x)=>{
       const v=x?.card;
-      if(!v || v.ready!==true || !Array.isArray(v.desks)) return null;
+      if(!v || v.ready!==true || !Array.isArray(v.desks) ||
+         !young(s,v.made,CALL.old.card) || !youngMinute(s,v.t,CALL.old.desks)) return null;
       let more=0,fewer=0,all=0;
       for(const d of v.desks) for(const r of d?.readings||[]){ all++; if(r?.verdict==='more')more++; else if(r?.verdict==='fewer')fewer++; }
       return all ? unit((fewer-more)/CALL.full.desks) : null;
     },
     lab:(s,a,x)=>{
-      const way=(x?.lab?.plain?.rows||[]).find(r=>r?.k==='way');
-      const m=way && /(no lean|(slight|clear) lean (up|down))/i.exec(String(way.text));
-      if(!m) return null;
-      if(!m[2]) return 0;
-      const size=m[2].toLowerCase()==='clear'?1:CALL.full.lean, up=m[3].toLowerCase()==='up';
-      return (up===(a.side==='CE')?1:-1)*size;
+      // The forecaster's own numbers for the next 2 minutes (1 when 2 is past the close), cut where its sentence is cut
+      // (forecast_lab/core.py: LEAN_SD .15, clear from .35). Never its words.
+      const p=x?.lab;
+      if(!p || p.ok===false || p.stale || p.warm || !Array.isArray(p.path) || !young(s,p.t,CALL.old.lab)) return null;
+      const w=p.path.find(r=>r?.h===120) || p.path.find(r=>r?.h===60);
+      if(!w || !num(w.mu) || !num(w.sd) || w.sd<=0) return null;
+      const z=w.mu/w.sd, size=Math.abs(z);
+      return size<.15 ? 0 : (z>0===(a.side==='CE')?1:-1)*(size>=.35?1:CALL.full.lean);
     }
   };
   // The total for the side of reading `a` (the held contract, or the candidate when flat).
--- insights.js
+++ insights.js
@@ -161,6 +161,7 @@
     callTop.title=callTip(c);
     set(callTop,`<span class="ins-call-badge ${tone}">${esc(c.badge)}${esc(price)}</span>`+
       `<b class="ins-${c.bucket==='none'?'quiet':Math.round(c.total)>0?'plus':Math.round(c.total)<0?'minus':'quiet'}">${c.bucket==='none'?'—':whole(c.total)}</b>`+
+      (a.depthShort?'<span class="need" title="The visible bids do not take the whole quantity.">thin bids</span>':a.essential===false?'<span class="need" title="Bids for the whole quantity are not confirmed now.">sale size not checked</span>':'')+
       `<small>total of ${c.n} of ${c.of} readings · ${esc(a.strike??'—')} ${a.side==='CE'?'Call':'Put'} · ${s.pos?'held':'not bought'}${live.call?.held?aged(live.call.age):''}</small>`+
       `<i>display only · details ↓</i>`);
   }
