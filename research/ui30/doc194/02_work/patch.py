import pathlib
S=pathlib.Path(__file__).parent/'copy/static'
def sub(f,pairs):
    b=(S/f).read_bytes(); crlf=b'\r\n' in b; t=b.decode('utf8').replace('\r\n','\n')
    for a,z in pairs:
        assert t.count(a)==1,(f,t.count(a),a[:70]); t=t.replace(a,z)
    (S/f).write_bytes((t.replace('\n','\r\n') if crlf else t).encode('utf8'))
# ---- 1. health check
sub('dashboard-health.js',[
("  function report(s,frame,reason='',original=false){","  function report(s,frame,reason='',original=false,call=null){"),
("    const roster=blocked?null:","    // What the one total and call must say on the page, worked out here from the model's own object (docs/194).\n"
"    const c0=call?.value, whole=n=>finite(n)?(Math.round(n)>0?'+':Math.round(n)<0?'−':'')+Math.abs(Math.round(n)):'—';\n"
"    const right=!!c0&&!!a&&c0.holding===!!p&&(!p||a.strike===p.strike&&a.side===p.rr);\n"
"    const total=!right?null:{none:c0.bucket==='none',badge:c0.badge,value:c0.bucket==='none'?'—':whole(c0.total),\n"
"      count:c0.n+' of '+c0.of,leg:(a.strike??'—')+' '+(a.side==='CE'?'Call':'Put')+' · '+(p?'held':'candidate'),version:window.ApexEvidence?.CALL?.version};\n"
"    const roster=blocked?null:"),
("value:sig(r.value),points:sig(r.quality?r.points:null),","value:sig(r.value),\n"
"      // held.js writes words for this one row (docs/187 item 8): expect the same words, or every quiet second is a false alarm\n"
"      points:r.id==='sellers'&&!r.quality?'no data':r.id==='sellers'&&typeof r.value==='number'&&Math.abs(r.value)<.005?'quiet':sig(r.quality?r.points:null),"),
("[reason,original,blocked,mask,a?.grade,","[reason,original,blocked,mask,total?.badge,total?.value,a?.grade,"),
("    current={expected,headline,","    current={total,expected,headline,"),
("    const callShown=folded && c.computed && shown(call) && !!call.querySelector?.('.ins-call-badge');",
"""    // Right words, right number, right contract, each part visible. A badge alone proves nothing.
    const part=q=>call?.querySelector?.(q), want=c.total, txt=n=>n?.textContent?.trim()??'';
    const callParts=['.ins-call-badge','.ins-call-total b','.ins-call-count b','.ins-call-count small'].map(part);
    const callRight=!!want && (txt(callParts[0])===want.badge||txt(callParts[0]).startsWith(want.badge+' · near ')) &&
      txt(callParts[1])===want.value && txt(callParts[2])===want.count && txt(callParts[3]).startsWith(want.leg);
    const callShown=folded && c.computed && shown(call) && callRight && callParts.every(shown);"""),
("painted && (folded?inside(call)===true:","painted && (folded?callParts.every(n=>inside(n)===true):"),
("      folded?'total and call shown · six rows folded':'score rows rendered');",
 "      folded?(want.none?'no call yet · '+want.count+' readings':'total and call shown')+' · six rows folded':'score rows rendered');"),
("statusText=!focus?'tab hidden':reason||(!painted?'waiting for score display':",
 "statusText=!focus?'tab hidden':reason||(!painted?(folded&&c.computed&&want&&shown(call)&&!callRight?'WRONG CALL ON SCREEN':'waiting for score display'):"),
("      markSecond(r,sec,eligible,painted,c.mask,","      // Folded rows are worked out, not seen: they never count as six numbers on screen.\n      markSecond(r,sec,eligible&&!folded,painted,c.mask,"),
("        c.mask.split('').forEach(","        if(folded){\n          if(r.callAt!==sec){r.callAt=sec;r.call=(r.call||0)+1;if(want.none)r.noCall=(r.noCall||0)+1;if(onScreen===true)r.callView=(r.callView||0)+1;}\n        }else{\n        c.mask.split('').forEach("),
("r.firstGrade??=c.t;r.gradeCheck??=now;}\n","r.firstGrade??=c.t;r.gradeCheck??=now;}\n        }\n"),
("        if(onScreen&&c.mask==='111111'&&c.qualified","        if(!folded&&onScreen&&c.mask==='111111'&&c.qualified"),
("+availability(r)+guardNote(r);","+'\\nOne call, checked word for word · right on screen '+(r.call||0)+'s · of these no call yet '+(r.noCall||0)+'s · in viewport '+(r.callView||0)+'s'+availability(r)+guardNote(r);"),
])
# ---- 2. five research panels: never vanish
sub('session-panel.js',[
("          s.published_s-p.at>2.2||!Array.isArray(p.candidates))return f;","          s.published_s-p.at>4.5||!Array.isArray(p.candidates))return f;   // context only; a score still needs the exact stamp"),
("""  function clear(){
    last=null;host.hidden=true;fill(el('Watch'),'');
    for(const id of Object.keys(panels))if(id!=='Watch'&&el(id))el(id).hidden=true;
  }""",
"""  // docs/194: the six folds keep their places. The last picture stays with its age while the day, expiry and trade are
  // the same (60 s at most); otherwise the body says what it waits for. Nothing here reaches the score.
  const five=Object.keys(panels).filter(id=>id!=='Watch');
  const owner=s=>JSON.stringify([s?.now?.slice(0,10),s?.w0,s?.pos?[s.pos.key,s.pos.t_in]:null]);
  let shownAt=null;
  function rest(state,why,s){
    const ps=window.PanelState;
    host.hidden=false;last=null;
    for(const id of five){
      const e=el(id);if(!e)continue;
      e.hidden=false;
      if(!ps?.set(e,state,{id:owner(s),at:shownAt??undefined,max:60,why}))fill(e.lastElementChild,note(why));
    }
  }
  function clear(state='waiting',why='Waiting for the next reading.',s=null){
    fill(el('Watch'),'');if(!s)shownAt=null;
    rest(state,why,s);
  }"""),
("      if(s.mode!=='live'){clear();return;}","      if(s.mode!=='live'){clear('none','Live sessions only.');return;}"),
("""        clear();host.hidden=false;
        last=[s,{}];
        if(el('Health'))el('Health').hidden=false;
        detail('Health');
        const why=""","""        const why="""),
("fail?'session observer unavailable':'waiting for a matching session snapshot';\n",
 "fail?'session observer unavailable':'waiting for a matching session snapshot';\n        rest(shownAt==null?'waiting':'old',why,s);last=[s,{}];\n        detail('Health');\n"),
("      last=[s,f];\n      fill(el('Pulse'),pulse(f.pack,f));\n      for(const id of Object.keys(panels)){if(el(id))el(id).hidden=false;detail(id);}\n    }catch{clear();}",
 "      last=[s,f];shownAt=f.pack.at;\n      fill(el('Pulse'),pulse(f.pack,f));\n      for(const id of Object.keys(panels)){if(el(id)){el(id).hidden=false;if(id!=='Watch')window.PanelState?.set(el(id),'live',{id:owner(s),at:f.pack.at});}detail(id);}\n    }catch{clear('failed','This panel could not be drawn.');}"),
])
# ---- 3. pause keeps places, focus and open folds; premiums stay; the menu always lands somewhere
sub('insights.js',[
("    window.DashboardHealth?.report(state,frame,reason,classic);","    window.DashboardHealth?.report(state,frame,reason,classic,frame?{value:live.call?.value||live.now}:null);"),
("  function pause(message=",
 "  // The last call stays on a pause, dated and without its colour, for the same contract and fill only.\n"
 "  let callOf=null;\n"
 "  function restCall(message,ended){\n"
 "    let id=null;try{id=callOf&&!ended&&!state?.pos?.unresolved&&!state?.pos?.adjustment&&!state?.pos?.stale?model.steadyKey(state,callOf):null;}catch{ /* nothing is kept */ }\n"
 "    const how=ended?'none':'paused',o={id,why:message,word:'session closed'};\n"
 "    if(callBox && !window.PanelState?.set(callBox,how,o)) {set(callBox,'');window.PanelState?.set(callBox,how,o);}\n"
 "    if(callTop && (callTop.hidden || !window.PanelState?.set(callTop,how,o))) topCall(null);\n"
 "  }\n  function pause(message="),
("    if(paused===message){ set(","    const ended=state?.phase==='CLOSED'||state?.feed==='DONE';\n    if(paused===message){ restCall(message,ended); set("),
("    if(callBox) set(callBox,'');\n    topCall(null);\n    if(!local) {","    restCall(message,ended);\n    if(!local) {"),
("      `<div class=\"ins-call-note\">A display. It trades nothing${s.pos?' and sells nothing: the exit rules decide':''}.</div>`);\n",
 "      `<div class=\"ins-call-note\">A display. It trades nothing${s.pos?' and sells nothing: the exit rules decide':''}.</div>`);\n"
 "    callOf={strike:a.strike,side:a.side};\n"
 "    const how=c.bucket==='none'?'waiting':live.call.held&&live.call.age>callCfg.age_s?'old':'live',mark={id:model.steadyKey(s,a),at:live.call.keep?.at??a.at,why:c.n+' of '+c.of+' readings'};\n"
 "    for(const box of [callBox,callTop]) window.PanelState?.set(box,how,mark);\n"),
("      el('insOptions').hidden=true;\n",""),
("    window.SessionPanel?.clear();\n    heldStrip(null);",
 "    window.SessionPanel?.clear(ended?'none':'paused',message,state);\n    heldStrip(null);"),
("'insReadout','insLedgerBody','insBasketRows',","'insReadout','insLedgerBody',"),
("    el('insContent').hidden=!local;watch.hidden=true;","    el('insContent').hidden=classic||ended;watch.hidden=classic||ended;\n    window.PanelState?.set(el('insDetails'),ended?'none':'paused',{why:message});"),
("      el('insBasket').hidden=true;\n",""),
("    heldStrip(s.pos?frame:null);","    window.PanelState?.set(el('insDetails'),'live',{id:'rows'});\n    heldStrip(s.pos?frame:null);"),
("""      el('insBasket').hidden=!!state.pos;
      if(state.pos) set(el('insBasketRows'),'');
      else basketRows();""","""      // docs/194: on a purchase the table stays as it stood before the fill, dated and not clickable.
      el('insBasket').hidden=false;
      if(!state.pos){
        for(const b of el('insBasketRows')?.querySelectorAll?.('button')||[]) b.disabled=false;
        basketRows();
      }else if(!el('insBasketRows')._html) set(el('insBasketRows'),'<p>This page opened during the trade: no table from before it.</p>');
      else for(const b of el('insBasketRows')?.querySelectorAll?.('button')||[]) if(!b.disabled) b.disabled=true;
      if(state.pos) window.PanelState?.set(el('insBasket'),'none',{word:'before the buy',why:'Prices and readings as they stood before the purchase.'});
      else window.PanelState?.set(el('insBasket'),'live',{id:'flat'});"""),
("      o.disabled=!target || !!target.closest('[hidden]') || (paused && ids.includes(o.value));",
 "      o.disabled=!target;                       // docs/194: a hidden panel is named with its reason; the jump lands on its home\n      const gone=!!target?.closest('[hidden]') || (paused && ids.includes(o.value));"),
("titles.get(o.value)+(o.disabled?' · '+why:'')","titles.get(o.value)+(gone||!target?' · '+why:'')"),
("        o.value==='insBasket' && state?.pos?'while flat only':'waiting';","        paused?'paused':'waiting';"),
("""    if (id==='marketEvidence' && classic) view(false);
    const node=el(id);
    if(!node || node.closest('[hidden]')) return;""","""    let node=el(id);
    if (classic && node && (host.contains(node)||node===watch)) view(false);
    // Never a dead link: a hidden panel leads to the nearest thing on screen that holds it, else to the position.
    while(node?.closest('[hidden]')) node=node.closest('[hidden]').parentElement;
    if(!node || node.tagName==='MAIN' || node===document.body) node=el('posband');
    if(!node) return;"""),
])
sub('index.html',[('<link rel="stylesheet" href="/static/session-panel.css">','<link rel="stylesheet" href="/static/session-panel.css">\n<link rel="stylesheet" href="/static/panel-state.css">'),
('<script src="/static/session-panel.js" defer></script>','<script src="/static/panel-state.js" defer></script>\n<script src="/static/session-panel.js" defer></script>')])
sub('insights.css',[("body.stale #peerBooks,body.stale #insContent,body.stale #insWatch { display:none; }","body.stale #peerBooks { display:none; }")])
print('ok')
