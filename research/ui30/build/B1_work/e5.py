exec(open('e1.py',encoding='utf8').read().split("sub('insight-model.js'")[0])
f=R+'insights.js'; b=open(f,encoding='utf8',newline='').read()
def cut(a,z,new=''):
    global b
    assert b.count(a)==1 and b.count(z)>=1,(a[:50],b.count(a),b.count(z)); i=b.index(a); j=b.index(z,i); b=b[:i]+new+b[j:]
cut("  function cheaper(s,a) {","  function steadyNow() {")
cut("  function steadyNow() {","  // ---- What the live card draws","""  // The six-row score in the fold: a valid one stays, with its age, while the next is momentarily missing.
  function steadyNow() {
    live={score:null};
    if(!frame || !state || !model?.steady) return;
    const a=frame.current, at=Number.isFinite(a.at)?a.at:state.published_s;
    live.score=model.steady(keepScore,model.steadyKey(state,a),at,a.score!=null?{score:a.score,grade:a.grade,coverage:a.coverage}:null);
    keepScore=live.score.keep;
  }
""")
cut("  // The same call, one line, at the top","  // Old tab journals also contain")
cut("  // The last call stays on a pause","  function pause(message","  let paintedFor=null;   // the option the fold was last drawn for\n")
cut("  // The total as printed: a whole number","  // The call's own record. One versioned key")
open(f,'w',encoding='utf8',newline='').write(b)
sub('insights.js',[
("""  // The page draws the one total in #liveCard from view() below. The two older boxes serve only a page without it.
  const card=el('liveCard'), callBox=card?null:el('insCall'), fold=el('insDetails'), callTop=card?null:el('posCall');
""","  const fold=el('insDetails');\n"),
("let keepScore=null, keepCall=null, keepOther=null, wordCall=null, wordOther=null, live={score:null,call:null,other:null};","let keepScore=null, live={score:null};"),
(",frame?{value:live.call?.value||live.now}:null);",");"),
("    try { renderCall(); } catch { if(callBox) set(callBox,''); if(callTop) callTop.hidden=true; }\n",""),
("(over||!callBox?recordLine(state):'')","recordLine(state)"),
("    // After the close the call is gone; what it did stays readable here.\n    const over=paused&&(state?.phase==='CLOSED'||state?.feed==='DONE');\n","    // What the word was at each purchase, and how those trades ended, stands here all day.\n"),
("if(ended && !callBox) try","if(ended) try"),
("restCall(message,ended); set(el('insHeadline')","set(el('insHeadline')"),
("    live={score:null,call:null,other:null};\n    restCall(message,ended);\n","    live={score:null};\n"),
("catch{ live={score:null,call:null,other:null}; }","catch{ live={score:null}; }"),
("      if(!callBox) try{recordUpdate","      try{recordUpdate"),
("""        // The one call sits on the position card, which the original view keeps. It stays current there.
        watch.hidden=true;paintKey='';
        try { renderCall(); } catch { topCall(null); }
""","""        // The live card stands outside this panel and stays current from view().
        watch.hidden=true;paintKey='';
"""),
("live.call?.value?.bucket,!!live.call?.held,live.other?.value?.bucket,","!!live.score?.held,"),
("  callTop?.addEventListener('click',()=>jump('insCall'));\n",""),
("[card?'liveCard':'insCall',","['liveCard',"),
("el('insContent').hidden=classic||ended;watch.hidden=classic||ended;","el('insContent').hidden=classic||ended||!!bad;watch.hidden=classic||ended||!!bad;"),
])
f=R+'dashboard-health.js'; b=open(f,encoding='utf8',newline='').read()
cut("    // What the one total and call must say on the page","    const roster=blocked")
open(f,'w',encoding='utf8',newline='').write(b)
sub('dashboard-health.js',[
(",original=false,call=null){",",original=false){"),
("mask,total?.badge,total?.value,a?.grade","mask,a?.grade"),
("current={total,expected","current={expected"),
("const want=!live?c.total:!mine?null:","const want=!mine?null:"),
("(live?['[data-live=\"word\"]','[data-live=\"total\"]','[data-live=\"leg\"]']:['.ins-call-badge','.ins-call-total b','.ins-call-count b','.ins-call-count small']).map(part)","['[data-live=\"word\"]','[data-live=\"total\"]','[data-live=\"leg\"]'].map(part)"),
("const call=live||$('insCall'), folded","const call=live, folded"),
])
f=R+'dashboard-health.js'; b=open(f,encoding='utf8',newline='').read()
i=b.index("    const callRight=live ?"); j=b.index("    const callShown=",i)
b=b[:i]+"""    const callRight=!!want && txt(callParts[0])===want.badge && txt(callParts[1])===want.value && txt(callParts[2]).toUpperCase().includes(want.leg);
"""+b[j:]
open(f,'w',encoding='utf8',newline='').write(b)
