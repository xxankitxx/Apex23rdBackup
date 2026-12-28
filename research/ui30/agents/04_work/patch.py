p='D:/ApexOptions/apex/static/insights.js'
s=open(p,encoding='utf8',newline='').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("let keepScore=null, keepCall=null, keepOther=null,","""// Holding only. The last total is kept on screen through a pause, dimmed and with its age, for this long.
  const LAST_S=60;
  let lastTotal=null;
  function lastCall() {
    const s=state, p=s?.pos, k=lastTotal;
    if(!k || !p || p.unresolved || p.stale || p.adjustment || s.phase==='CLOSED' || s.feed==='DONE' ||
       k.key!==model.steadyKey(s,k.a)) return null;
    const age=(performance.now()-k.seen)/1000;
    return age>=0 && age<=LAST_S ? {...k,age} : null;
  }
  function paintLast() {
    const k=lastCall();
    if(!k){ if(callBox) set(callBox,''); topCall(null); return; }
    const leg=esc(k.a.strike)+' '+(k.a.side==='CE'?'Call':'Put'), age=Math.round(k.age);
    if(callTop){
      callTop.hidden=false;
      callTop.title='No new total while the data is paused. This is the last one, not a current reading.';
      set(callTop,`<span class="ins-call-badge quiet">PAUSED · LAST TOTAL</span><b class="ins-quiet">${whole(k.c.total)}</b><small>${age}s old · ${k.c.n} of ${k.c.of} readings · ${leg} · held</small>`);
    }
    if(callBox) set(callBox,`<div class="ins-call-main"><span class="ins-call-badge quiet">PAUSED · LAST TOTAL</span><div class="ins-call-total"><b class="ins-quiet">${whole(k.c.total)}</b><small>${age}s old, not current</small></div></div>`);
  }
  let keepScore=null, keepCall=null, keepOther=null,""")
rep("    live.now=c;\n","    live.now=c;\n    if(state.pos && c?.n>0 && Number.isFinite(c.total)) lastTotal={key,c,a:{strike:a.strike,side:a.side},seen:Math.min(arrived,performance.now())};\n    else if(!state.pos) lastTotal=null;\n")
# a number from fewer than three readings: drawn grey, said to be too few, no call
rep("""    const s=state, a=frame.current;
    const c=live.call.value||live.now||""","""    const s=state, a=frame.current;
    const c=live.call.value||(live.now?.bucket==='none'&&live.now.n>0?{...live.now,badge:`ONLY ${live.now.n} OF ${live.now.of} READINGS · no call`}:live.now)||""")
rep("${c.bucket==='none'?'—':whole(c.total)}</b>`+\n","${whole(c.total)}</b>`+\n")
rep("${c.bucket==='none'?'—':whole(c.total)}</b><small>total","${whole(c.total)}</b><small>total")
rep("if(paused===message){ set(el('insHeadline'),esc(headline)); proof(headline); return; }","if(paused===message){ set(el('insHeadline'),esc(headline)); if(!local)paintLast(); proof(headline); return; }")
rep("    if(callBox) set(callBox,'');\n    topCall(null);\n    if(!local) {","    paintLast();\n    if(!local) {")
open('insights.patched.js','w',encoding='utf8',newline='').write(s)
