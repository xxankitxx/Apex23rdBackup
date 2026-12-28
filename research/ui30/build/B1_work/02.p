--- dashboard-health.js
+++ dashboard-health.js
@@ -44,7 +44,7 @@
     }
     return missing;
   }
-  function report(s,frame,reason='',original=false){
+  function report(s,frame,reason='',original=false,call=null){
     if(!s?.now)return;
     const p=s.pos,a=frame?.current,t=s.published_s;
     const dayKey=s.now.slice(0,10);
@@ -58,22 +58,29 @@
     // a current account state. Local scorer failures are independent.
     const blocked=s.mode==='live'&&(s.feed!=='LIVE'||!!s.blackout?.on||!!s.conductor?.inputs?.paused||
       !!p?.unresolved||!!p?.adjustment||!!p?.stale||s.health?.lag_s>5||!finite(t)||t<=0);
+    // What the one total and call must say on the page, worked out here from the model's own object (docs/194).
+    const c0=call?.value, whole=n=>finite(n)?(Math.round(n)>0?'+':Math.round(n)<0?'−':'')+Math.abs(Math.round(n)):'—';
+    const right=!!c0&&!!a&&c0.holding===!!p&&(!p||a.strike===p.strike&&a.side===p.rr);
+    const total=!right?null:{none:c0.bucket==='none',badge:c0.badge,value:c0.bucket==='none'?'—':whole(c0.total),
+      count:c0.n+' of '+c0.of,leg:(a.strike??'—')+' '+(a.side==='CE'?'Call':'Put')+' · '+(p?'held':'candidate'),version:window.ApexEvidence?.CALL?.version};
     const roster=blocked?null:window.ApexPeers?.flatStatus?.(s);
-    const state=[reason,original,blocked,mask,a?.grade,$('peerBooks')?.dataset.state,roster?.status].join('|');
+    const state=[reason,original,blocked,mask,total?.badge,total?.value,a?.grade,$('peerBooks')?.dataset.state,roster?.status].join('|');
     const receipt=newFrame ? (receipts.get(s)??Date.now()/1000) : current.receipt;
     const age=newFrame ? (finite(s.gateway_time_s)?Math.max(0,s.gateway_time_s-t):0):current.age;
     const firstProblem=rows.filter(r=>!r.quality).map(r=>r.label+' · '+String(r.reason||r.detail||'waiting').slice(0,94));
     const source=frame?.sessionStamp?'Observer':'Tab';
     const end=Date.parse(dayKey+'T'+(s.expiry_close||s.fo_close||'15:45')+':00+05:30')/1000-1;
     const sig=window.ApexEvidence?.sig, prior=frame?.reviews?.find(r=>r.held)?.entry?.factors;
-    const expected=rows.map((r,i)=>({label:r.label,value:sig(r.value),points:sig(r.quality?r.points:null),prior:sig(prior?.[i])}));
+    const expected=rows.map((r,i)=>({label:r.label,value:sig(r.value),
+      // held.js writes words for this one row (docs/187 item 8): expect the same words, or every quiet second is a false alarm
+      points:r.id==='sellers'&&!r.quality?'no data':r.id==='sellers'&&typeof r.value==='number'&&Math.abs(r.value)<.005?'quiet':sig(r.quality?r.points:null),prior:sig(prior?.[i])}));
     // Mirrors insights.js exactly: a thin covered budget is stated in words, with no headline number.
     const thin=finite(window.ApexEvidence?.THIN)?window.ApexEvidence.THIN:25;
     const headline=!a?'':a.score!=null?a.grade:a.coverage>=thin?'Observed points · ungraded':
       a.coverage>0?'Too little evidence · '+sig(a.net)+' on '+(finite(a.coverage)?Number(a.coverage.toFixed(1)):'—')+' covered':'Awaiting inputs';
     const amount=!a||!a.coverage?'':a.score!=null?sig(a.score):a.coverage>=thin?sig(a.net):'';
     const contract=a?(a.strike??'—')+' '+a.side+' · '+(p?.mark_stale?'Held · stale mark':p?'Held':'Estimate')+' · '+(a.qty??'—')+' units':'';
-    current={expected,headline,amount,contract,publication:s,end,id,label,day:dayKey,mode:s.mode,receipt,age,t,clock:s.now.slice(11),holding:!!p,
+    current={total,expected,headline,amount,contract,publication:s,end,id,label,day:dayKey,mode:s.mode,receipt,age,t,clock:s.now.slice(11),holding:!!p,
       blocked,activity:s.conductor?.inputs?.activity,roster,
       closed:s.feed==='DONE'||s.phase==='CLOSED',reason,original,mask,source,state,
       computed:rows.length===6&&a.at===t&&(!p||a.strike===p.strike&&a.side===p.rr&&a.qty===p.qty),
@@ -185,7 +192,7 @@
         '  ·  held cells '+frac(r.heldCells||0,r.peerEligible)+'  ·  complete peers '+frac(r.peers,r.peerEligible)+'  ·  first peer check '+clock(r.peerCheck)+'  ·  pre-trigger '+(r.matched?'captured':'unverified'):'')+
       (r.held?'  ·  complete peers in viewport '+frac(r.peerView||0,r.peerEligible)+
         '  ·  six + grade + peers in viewport '+frac(r.allView||0,r.peerEligible):'')+
-      '  ·  longest display gap '+r.longest+'s'+availability(r)+guardNote(r);
+      '  ·  longest display gap '+r.longest+'s'+'\nOne call, checked word for word · right on screen '+(r.call||0)+'s · of these no call yet '+(r.noCall||0)+'s · in viewport '+(r.callView||0)+'s'+availability(r)+guardNote(r);
   }
   const sample=safe(()=>{
     pending=false;
@@ -225,7 +232,12 @@
     // 23 Dec (docs/187 item 6): with the six rows folded away, the one total and its
     // call are what must be on screen. An open fold is checked row by row as before.
     const call=$('insCall'), folded=$('insDetails')?.open===false;
-    const callShown=folded && c.computed && shown(call) && !!call.querySelector?.('.ins-call-badge');
+    // Right words, right number, right contract, each part visible. A badge alone proves nothing.
+    const part=q=>call?.querySelector?.(q), want=c.total, txt=n=>n?.textContent?.trim()??'';
+    const callParts=['.ins-call-badge','.ins-call-total b','.ins-call-count b','.ins-call-count small'].map(part);
+    const callRight=!!want && (txt(callParts[0])===want.badge||txt(callParts[0]).startsWith(want.badge+' · near ')) &&
+      txt(callParts[1])===want.value && txt(callParts[2])===want.count && txt(callParts[3]).startsWith(want.leg);
+    const callShown=folded && c.computed && shown(call) && callRight && callParts.every(shown);
     const painted=focus&&!hidden&&!expired&&(folded?callShown:inDom&&scoreParts.every(shown));
     const cells=c.holding?[...$('heldcard').querySelectorAll(':scope > div > b')]:[];
     const heldShown=!c.holding || !expired && c.computed && shown($('heldcard')) && cells.length===6 &&
@@ -239,11 +251,11 @@
     const peerShown=focus&&!original&&!expired&&shown(peer) && (peers!=='complete' ||
       window.ApexPeers?.matches?.(c.publication)===true && peerParts.length>0 && peerParts.every(shown));
     const inside=focus&&(painted||peerShown)?visibleArea():()=>null;
-    const onScreen=painted && (folded?inside(call)===true:scoreParts.every(n=>inside(n)===true));
+    const onScreen=painted && (folded?callParts.every(n=>inside(n)===true):scoreParts.every(n=>inside(n)===true));
     const peerOnScreen=peerShown && inside(peer)===true && peerParts.every(n=>inside(n)===true);
-    const statusText=!focus?'tab hidden':reason||(!painted?'waiting for score display':
+    const statusText=!focus?'tab hidden':reason||(!painted?(folded&&c.computed&&want&&shown(call)&&!callRight?'WRONG CALL ON SCREEN':'waiting for score display'):
       !heldShown?'held changes unavailable':onScreen===false?'scores below or above viewport':
-      folded?'total and call shown · six rows folded':'score rows rendered');
+      folded?(want.none?'no call yet · '+want.count+' readings':'total and call shown')+' · six rows folded':'score rows rendered');
     if(!problem&&focus&&!hidden&&(!painted||!heldShown))health=statusText;
     const peerStatus=c.closed?'Session ended':expired?'Conductor status unverified':
       c.holding?'Peers '+(peerShown?peers:'unavailable'):c.roster?.status||'Flat · no peer reference';
@@ -278,7 +290,8 @@
       const r=records.get(c.id)||{label:c.label,held:c.holding,fullBoxCheck:true,flags:{},firstNumber:Array(6).fill(null),
         eligible:0,visible:0,qualified:0,complete:0,peerEligible:0,peers:0,longest:0,viewport:0};
       const eligible=focus&&!hidden;
-      markSecond(r,sec,eligible,painted,c.mask,
+      // Folded rows are worked out, not seen: they never count as six numbers on screen.
+      markSecond(r,sec,eligible&&!folded,painted,c.mask,
         c.holding&&c.qualified&&onScreen&&peerOnScreen&&peers==='complete');
       if(eligible && r.slot!==sec){r.slot=sec;r.eligible++;}
       if(c.holding&&focus&&!original&&r.peerSlot!==sec){r.peerSlot=sec;r.peerEligible++;}
@@ -287,9 +300,13 @@
         r.firstShown??=c.t;r.firstCheck??=now;
         if(r.paint!==sec){r.paint=sec;r.visible++;}
         if(onScreen===true&&r.view!==sec){r.view=sec;r.viewport++;}
+        if(folded){
+          if(r.callAt!==sec){r.callAt=sec;r.call=(r.call||0)+1;if(want.none)r.noCall=(r.noCall||0)+1;if(onScreen===true)r.callView=(r.callView||0)+1;}
+        }else{
         c.mask.split('').forEach((v,i)=>{if(v==='1')r.firstNumber[i]??=now;});
         if(c.mask==='111111'&&r.all!==sec){r.all=sec;r.complete++;}
         if(c.qualified&&r.grade!==sec){r.grade=sec;r.qualified++;r.firstGrade??=c.t;r.gradeCheck??=now;}
+        }
         if(r.gap!=null)r.recovered=c.t;
       }
       if(eligible&&!painted){r.gap??=sec;r.longest=Math.max(r.longest,sec-r.gap+1);}
@@ -299,7 +316,7 @@
       }
       if(c.holding&&peerOnScreen&&peers==='complete'){
         if(r.peerViewSlot!==sec){r.peerViewSlot=sec;r.peerView=(r.peerView||0)+1;}
-        if(onScreen&&c.mask==='111111'&&c.qualified&&r.allViewSlot!==sec){
+        if(!folded&&onScreen&&c.mask==='111111'&&c.qualified&&r.allViewSlot!==sec){
           r.allViewSlot=sec;r.allView=(r.allView||0)+1;
         }
       }
--- insights.js
+++ insights.js
@@ -57,7 +57,7 @@
     catch { hidePeers(); }
   }
   function proof(reason=''){
-    window.DashboardHealth?.report(state,frame,reason,classic);
+    window.DashboardHealth?.report(state,frame,reason,classic,frame?{value:live.call?.value||live.now}:null);
   }
 
   function labels(v,kept) {
@@ -195,6 +195,9 @@
       `<div class="ins-call-count"><b>${c.n} of ${c.of}</b> readings<small>${leg} · ${where}${live.call.held?aged(live.call.age):''}</small></div>${short}</div>`+
       `<div class="ins-badges ins-call-chips">${chips}</div>${other}${recordLine(s)}`+
       `<div class="ins-call-note">A display. It trades nothing${s.pos?' and sells nothing: the exit rules decide':''}.</div>`);
+    callOf={strike:a.strike,side:a.side};
+    const how=c.bucket==='none'?'waiting':live.call.held&&live.call.age>callCfg.age_s?'old':'live',mark={id:model.steadyKey(s,a),at:live.call.keep?.at??a.at,why:c.n+' of '+c.of+' readings'};
+    for(const box of [callBox,callTop]) window.PanelState?.set(box,how,mark);
   }
 
   // Old tab journals also contain the six weighted contributions. Only use
@@ -435,9 +438,15 @@
     const a=frame.current, e=frame.reviews.find(x=>x.held)?.entry;
     el('insOptions').hidden=!!state.pos;
     if(el('insBasket')) {
-      el('insBasket').hidden=!!state.pos;
-      if(state.pos) set(el('insBasketRows'),'');
-      else basketRows();
+      // docs/194: on a purchase the table stays as it stood before the fill, dated and not clickable.
+      el('insBasket').hidden=false;
+      if(!state.pos){
+        for(const b of el('insBasketRows')?.querySelectorAll?.('button')||[]) b.disabled=false;
+        basketRows();
+      }else if(!el('insBasketRows')._html) set(el('insBasketRows'),'<p>This page opened during the trade: no table from before it.</p>');
+      else for(const b of el('insBasketRows')?.querySelectorAll?.('button')||[]) if(!b.disabled) b.disabled=true;
+      if(state.pos) window.PanelState?.set(el('insBasket'),'none',{word:'before the buy',why:'Prices and readings as they stood before the purchase.'});
+      else window.PanelState?.set(el('insBasket'),'live',{id:'flat'});
     }
     if(el('insRequirements')) set(el('insRequirements'),checks(a));
     if (!state.pos) {
@@ -504,6 +513,14 @@
     if(s.conductor?.inputs?.paused)return 'Scores paused · conductor inputs paused';
     return 'Scores paused · waiting for fresh evidence';
   }
+  // The last call stays on a pause, dated and without its colour, for the same contract and fill only.
+  let callOf=null;
+  function restCall(message,ended){
+    let id=null;try{id=callOf&&!ended&&!state?.pos?.unresolved&&!state?.pos?.adjustment&&!state?.pos?.stale?model.steadyKey(state,callOf):null;}catch{ /* nothing is kept */ }
+    const how=ended?'none':'paused',o={id,why:message,word:'session closed'};
+    if(callBox && !window.PanelState?.set(callBox,how,o)) {set(callBox,'');window.PanelState?.set(callBox,how,o);}
+    if(callTop && (callTop.hidden || !window.PanelState?.set(callTop,how,o))) topCall(null);
+  }
   function pause(message='Scores paused · waiting for fresh evidence',local=false,left=null){
     clearTimeout(queued);queued=null;paintKey='';
     if(!local)hidePeers();
@@ -511,20 +528,20 @@
     // is conditional on fresh inputs and never predicts entry permission.
     const headline=Number.isFinite(left)&&left>=0 ? message+
       (left>0?' · '+Math.ceil(left)+'s of clean data still needed':' · awaiting guard release') : message;
-    if(paused===message){ set(el('insHeadline'),esc(headline)); proof(headline); return; }
+    const ended=state?.phase==='CLOSED'||state?.feed==='DONE';
+    if(paused===message){ restCall(message,ended); set(el('insHeadline'),esc(headline)); proof(headline); return; }
     paused=message; frame=null;
     // A pause is a break: nothing is held across it.
     keepScore=keepCall=keepOther=null; live={score:null,call:null,other:null};
-    if(callBox) set(callBox,'');
-    topCall(null);
+    restCall(message,ended);
     if(!local) {
       // docs/183 C-01. A pause loses market continuity, not the day. The
       // calculators keep dated, completed evidence and drop the rest.
       try { calc && (calc.interrupt ?? calc.reset)('page pause'); } catch { calc=null; }
     }
-    window.SessionPanel?.clear();
+    window.SessionPanel?.clear(ended?'none':'paused',message,state);
     heldStrip(null);
-    for(const id of ['insAnchors','insReadout','insLedgerBody','insBasketRows','insPositioning','insRequirements'])
+    for(const id of ['insAnchors','insReadout','insLedgerBody','insPositioning','insRequirements'])
       if(el(id)) set(el(id),'');
     for(const card of cards){
       const mark=card.querySelector('b');
@@ -533,10 +550,9 @@
       set(card.lastElementChild,esc(message));
     }
     set(el('insHeadline'),esc(headline));
-    el('insContent').hidden=!local;watch.hidden=true;
+    el('insContent').hidden=classic||ended;watch.hidden=classic||ended;
+    window.PanelState?.set(el('insDetails'),ended?'none':'paused',{why:message});
     if(local){
-      el('insOptions').hidden=true;
-      el('insBasket').hidden=true;
       set(el('insReadout'),'Grade withheld · '+esc(message));
     }
     try{history();}catch{set(el('insHistory'),'Entry review unavailable.');}
@@ -554,6 +570,7 @@
     if(classic || document.hidden){proof();return;}
     const s=state, a=frame.current;
     painted=performance.now();
+    window.PanelState?.set(el('insDetails'),'live',{id:'rows'});
     heldStrip(s.pos?frame:null);
     el('insContent').hidden=false; watch.hidden=false;
     const count=s.mode==='live' && a.rows[1]?.scope ? ' · Nifty '+esc(a.rows[1].scope) : '';
@@ -705,11 +722,12 @@
     for(const o of nav.options) {
       if(!o.value || o===toggle) continue;
       const target=el(o.value);
-      o.disabled=!target || !!target.closest('[hidden]') || (paused && ids.includes(o.value));
+      o.disabled=!target;                       // docs/194: a hidden panel is named with its reason; the jump lands on its home
+      const gone=!!target?.closest('[hidden]') || (paused && ids.includes(o.value));
       const why=classic && target && (host.contains(target)||target===watch)?'original view':
         !state?.pos && ['peerBooks','heldcard','agree','tcard','cmt'].includes(o.value)?'flat':
-        o.value==='insBasket' && state?.pos?'while flat only':'waiting';
-      const title=titles.get(o.value)+(o.disabled?' · '+why:'');
+        paused?'paused':'waiting';
+      const title=titles.get(o.value)+(gone||!target?' · '+why:'');
       if(o.text!==title) o.text=title;
     }
   }
@@ -725,9 +743,12 @@
   }
   function jump(id) {
     if (id==='view') {view(!classic);return;}
-    if (id==='marketEvidence' && classic) view(false);
-    const node=el(id);
-    if(!node || node.closest('[hidden]')) return;
+    let node=el(id);
+    if (classic && node && (host.contains(node)||node===watch)) view(false);
+    // Never a dead link: a hidden panel leads to the nearest thing on screen that holds it, else to the position.
+    while(node?.closest('[hidden]')) node=node.closest('[hidden]').parentElement;
+    if(!node || node.tagName==='MAIN' || node===document.body) node=el('posband');
+    if(!node) return;
     // Chrome can preserve the old scroll anchor as a neighbouring card expands.
     // Suspend it only for this explicit jump, then restore normal reading behaviour.
     const root=document.documentElement;
--- insights.css
+++ insights.css
@@ -129,7 +129,7 @@
   .ins-swings :is(th,td) small { font-size:clamp(10px,2.9vw,12px); }
 }
 #insAnchors { display:grid; grid-template-columns:1fr 1fr; gap:18px; padding:8px 0; }
-body.stale #peerBooks,body.stale #insContent,body.stale #insWatch { display:none; }
+body.stale #peerBooks { display:none; }
 @media(max-width:1390px) {
   #insFactors { grid-template-columns:repeat(3,minmax(0,1fr)); }
 }
