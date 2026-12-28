--- insight-levels.js
+++ insight-levels.js
@@ -127,11 +127,14 @@
     const hard=[s.now.slice(0,10),s.w0,s.mode].join('/');
     const soft=[s.reconnects,s.blackout?.gaps_today].join('/');
     let d=desks.get(id);
+    // The feed keeps a price whose exchange stamp is up to two seconds older (feed_core.py px_ok).
+    // Such a print is out of order, not a new session: ignore it and keep every dated test.
+    if (d && d.hard === hard && d.soft === soft && now < d.t && d.t - now <= 2) return d;
     if (!d || d.hard !== hard || now < d.t) {
       d = {hard,soft,t:-1,serial:0,zones:[],bars:[],diff:[],pair:null,hist:[],gaps:0,since:now,gapAt:null,
         vol:new Map(),volS:0,ttq:null,book:new Map(),ladder:[],up:null,down:null,speed:null};
       desks.set(id,d);
-    } else if (d.soft !== soft || now - d.t > 5 || d.hold) {
+    } else if (d.soft !== soft || now - d.t > 5 && !ctx?.heard || d.hold) {
       // Reconnect or gap. Unseen prices cannot resolve a retest, so every
       // rolling input restarts. A level that held on one side and is now
       // clearly through on the other was broken while unobserved.
@@ -378,6 +381,9 @@
     const t=s.fut_trade_stamp_s;
     const elapsed=clock(s.now.slice(11,16))+Number(s.now.slice(-2))-OPEN;
     const opened=Math.floor(s.published_s)-elapsed;
+    // The exchange stamp runs up to two seconds ahead of this clock (engine: no trade age then).
+    // The price has already arrived, so it is dated at the publication and is not a gap.
+    if (s.fut_trade_age_s==null && valid(t) && t>s.published_s && t-s.published_s<=2) return fresh(s.fut_age);
     return fresh(s.fut_age) && fresh(s.fut_trade_age_s) &&
       (t===undefined || (valid(t) && t>=opened && fresh(s.published_s-t)));
   }
@@ -420,11 +426,17 @@
       }
     };
     let room=null,obstacle=null,d=null,candidates=0;
+    // No trade for a few seconds while quotes keep arriving hides no price: only silence is a gap.
+    const quoted=Number.isFinite(s.fut_age)&&s.fut_age>=0&&s.fut_age<=5, chart=desks.get('FUT');
+    if(chart){
+      if(!quoted||now-(chart.heard??now)>5||now<chart.heard)chart.hold=true;
+      chart.heard=now;
+    }
     if(valid(s.fut_ltp)&&futureFresh(s)) {
-      const lag=s.fut_trade_stamp_s==null ? 0 : Math.floor(s.published_s)-Math.floor(s.fut_trade_stamp_s);
+      const lag=s.fut_trade_stamp_s==null ? 0 : Math.max(0,Math.floor(s.published_s)-Math.floor(s.fut_trade_stamp_s));
       const current=!!source && valid(source.made) && source.made<=s.published_s && s.published_s-source.made<=3.5 &&
         source.generation===s.reconnects;
-      d=observe(s,now-lag,s.fut_ltp,'FUT',{lines:more?.matrix?.rows?.[0]?.slice(1),pivots:more?.futurePivots,
+      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:!!chart,lines:more?.matrix?.rows?.[0]?.slice(1),pivots:more?.futurePivots,
         depth:current?source.context?.depth?.['NIFTY|FUT']:null});
       active.add('FUT');
       account(d,direction,.6);
@@ -500,11 +512,8 @@
           sigma?v.distance/sigma:null,tallyOf(v),lastSeen(v),v.approach,v.strength,
           Math.round(100*v.depth),standing(v)])});
     }else{
-      // A look without a fresh futures price is an unobserved interval for
-      // that chart: its next sample restarts the rolling inputs and cannot
-      // settle a visit opened before it. Completed tests stay (docs 183 E-02).
-      const idle=desks.get('FUT');
-      if(idle)idle.hold=true;
+      // Whether this look is an unobserved interval was settled above from
+      // the quote: completed tests stay in every case (docs 183 E-02).
       items.push('Fresh Nifty futures last trade or quote age unavailable.');
       badges.push({text:'Futures price not fresh — levels paused',tone:'need'});
     }
--- insight-flows.js
+++ insight-flows.js
@@ -87,14 +87,27 @@
       if(Math.max(age,t-stamp)+(prior.skew??0)>135)chains.length=0;
       return;
     }
+    if (prior && stamp === prior.echo) return;
     if (prior && stamp>prior.stamp && stamp-prior.stamp<1) {chains.length=0;return;}
-    if (prior && stamp - prior.stamp > 200) chains.length = 0;
     const pairs = new Map();
     for (const row of s.chain) {
       if (!Array.isArray(row)) continue;
       const [k, c, p] = row;
       if (positive(k)) pairs.set(k, !pairs.has(k) && units(c) && units(p) ? [c, p] : null);
     }
+    // The broker can answer a new poll with the old numbers (24 Dec 2026, 10:53 to 11:11). A whole
+    // chain that repeats to the unit is the same observation: it keeps its first stamp and grows old.
+    if (prior) {
+      let legs=0, moved=false;
+      for (const [k,v] of pairs) {
+        const old=prior.pairs.get(k);
+        if (!v || !old) continue;
+        legs+=2;
+        if (v[0]!==old[0] || v[1]!==old[1]) { moved=true; break; }
+      }
+      if (!moved && legs>=20) { prior.echo=stamp; return; }
+      if (stamp - prior.stamp > 200) chains.length = 0;
+    }
     const ref=positive(s.spot)?s.spot:positive(s.fut)?s.fut:s.atm;
     if(!positive(ref)){ chains.length=0; return; }
     const index=ref/step, floor=Math.floor(index);
@@ -598,6 +611,8 @@
       current.levels={above:top(above),below:top(below),ref:current.ref,expiry:s.w0};
     }
     const levels={...current.levels,age};
+    if (elapsed>=180) return {...missing('OI not updated','The broker has repeated the same open interest for '+age+'s.'),levels,
+      facts:oiFacts([{text:'Same OI repeated for '+age+'s · no OI reading',tone:'need'}],{oi_polls:polls.length,oi_age_s:age})};
     if (!prior) return {...missing('One chain only', receipt + '. Waiting for another independent observation.'),levels,
       facts:oiFacts([{text:'One poll only · '+age+'s old · waiting for the next',tone:'need'}],{oi_polls:1,oi_age_s:age})};
     const change = net(current, prior, k);
--- insights.js
+++ insights.js
@@ -452,7 +452,9 @@
       text(b,sig(r.value)); b.className='ins-'+tone(r.value);
       const scope=r.scope ? r.scope+' · ' : '';
       // docs/187 item 8: seller pressure says what its zero means. Its arithmetic is unchanged.
-      const state6=r.id!=='sellers' ? '' : !r.quality ? 'no data · ' : typeof r.value==='number' && Math.abs(r.value)<.005 ? 'quiet · no seller stress seen · ' : '';
+      const rec6=r.facts?.record, split6=rec6 && (Math.round(rec6.sell_value_moving)||Math.round(rec6.sell_value_fixed));
+      const state6=r.id!=='sellers' ? '' : !r.quality ? 'no data · ' : typeof r.value==='number' && Math.abs(r.value)<.005 ?
+        (split6 ? 'unclear · two methods disagree · ' : 'no side · wing prices level · ') : '';
       text(c.querySelector('small'),state6+scope+(r.quality ? `${sig(r.points)} pts · ${number(r.quality*r.budget)}/${r.budget} covered`:awaiting(r)));
       if(c.open) detail(c,r);
     });
