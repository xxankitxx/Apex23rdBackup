exec(open('e1.py',encoding='utf8').read().split("sub('insight-model.js'")[0])
sub('insights.js',[
("  const callBox=el('insCall'), fold=el('insDetails'), callTop=el('posCall');\n",
"""  // The page draws the one total in #liveCard from view() below. The two older boxes serve only a page without it.
  const card=el('liveCard'), callBox=card?null:el('insCall'), fold=el('insDetails'), callTop=card?null:el('posCall');
"""),
("""  function saleTick() {
    if(!saleBox || !model?.saleLine) return;
    const s=state, held=s?.mode==='live' && !!s.pos;
    const now=saleClock?saleClock.t+(performance.now()-saleClock.p)/1000:NaN;
    const v=model.saleLine(sale,held?s:null,held?frame?.pack:null,now);
    sale=v.keep; saleBox.hidden=!held;
""","""  // Seconds on the market clock: the last publication's own time plus the time since it came.
  const clockNow=()=>saleClock?saleClock.t+(performance.now()-saleClock.p)/1000:NaN;
  function saleTick() {
    if(!model?.saleLine) return;
    const s=state, held=s?.mode==='live' && !!s.pos;
    const v=model.saleLine(sale,held?s:null,held?frame?.pack:null,clockNow());
    sale=v.keep;
    if(!saleBox) return;
    saleBox.hidden=!held;
"""),
("tag(v.score)+' · '+esc(v.grade)","tag(v.score)+' · '+esc(model.gradeWord(v.grade))"),
("tag(kept.value.score)+' · '+esc(kept.value.grade)+aged","tag(kept.value.score)+' · '+esc(model.gradeWord(kept.value.grade))+aged"),
("""  // The total as printed. A total that has not reached a line never prints as the line: +19.6, not +20.
  const shownTotal=n=>{
    const line=Number.isFinite(n) && [callCfg.take,callCfg.away].find(v=>Math.round(n)===v && Math.abs(n)<Math.abs(v));
    return line ? (n>0?'+':'−')+(Math.floor(Math.abs(n)*10+1e-9)/10).toFixed(1) : whole(n);
  };
""","""  // The total as printed: a whole number that never prints as a line it has not reached (+19.6 is +19).
  const shownTotal=n=>{
    if(!Number.isFinite(n)) return whole(n);
    let v=Math.round(n);
    if(n<callCfg.take && v>=callCfg.take) v=callCfg.take-1;
    if(n>callCfg.away && v<=callCfg.away) v=callCfg.away+1;
    return whole(v);
  };
"""),
("const recordKey='apex.liveCall.v'+(model?.CALL?.version||1);","const recordKey='apex.liveCall.v'+(model?.CALL?.version||1)+(model?.turned?.().length?'.'+model.turned().join('.'):'');"),
("{take:'TAKE',cheaper:'CHEAPER',away:'AWAY'}[b]+' '+rupees","{take:'TAKE',cheaper:'NO CLEAR LEAD',away:'STAY AWAY'}[b]+' '+rupees"),
("`TAKE ${c.take[0]} won of ${c.take[1]} · CHEAPER ${c.cheaper[0]} won of ${c.cheaper[1]} · AWAY ${c.away[0]} won of ${c.away[1]}`","`TAKE ${c.take[0]} won of ${c.take[1]} · NO CLEAR LEAD ${c.cheaper[0]} won of ${c.cheaper[1]} · STAY AWAY ${c.away[0]} won of ${c.away[1]}`"),
("Fewer than ${callCfg.min} readings give no call.`;\n","Fewer than ${callCfg.min} readings give no word.`;\n"),
("""  // One mark a reading, always in the same order""","""@@CUT@@  // One mark a reading, always in the same order"""),
("  // The same call, one line, at the top of the position card (first screen).","@@END@@  // The same call, one line, at the top of the position card (first screen)."),
("badge:'NOT ENOUGH READINGS'","badge:'TOO FEW ANSWERS'"),
("return tag(e.score)+' '+esc(e.grade);","return tag(e.score)+' '+esc(model.gradeWord(e.grade));"),
(":'thin · '}${number(x.coverage)} covered${x.score!=null?' · '+esc(x.grade):''}`",":'thin · '}${number(x.coverage)} covered${x.score!=null?' · '+esc(model.gradeWord(x.grade)):''}`"),
("' '+esc(e.revisedFrom.grade)","' '+esc(model.gradeWord(e.revisedFrom.grade))"),
("return 'Mixed at entry. No decisive","return 'No clear side at entry. No decisive"),
("(over?recordLine(state):'')","(over||!callBox?recordLine(state):'')"),
("${a.score!=null?esc(a.grade):'Withheld'}","${a.score!=null?esc(model.gradeWord(a.grade)):'Withheld'}"),
("`${tag(a.score)} <strong>${esc(a.grade)}</strong>`","`${tag(a.score)} <strong>${esc(model.gradeWord(a.grade))}</strong>`"),
("""    const headline=Number.isFinite(left)""","""    // The same trade (or the same option when flat): the last picture stays, dated. Another one, a sale, a closed
    // session or a position that cannot be verified: nothing of it may stay.
    const over=state?.phase==='CLOSED'||state?.feed==='DONE', bad=state?.pos&&(state.pos.unresolved||state.pos.adjustment||state.pos.stale);
    let same=false; try{same=!over&&!bad&&!!paintedFor&&paintedFor.key===model.steadyKey(state,paintedFor);}catch{ /* cleared below */ }
    const headline=Number.isFinite(left)"""),
("    if(paused===message){ restCall(message,ended); set(el('insHeadline'),esc(headline)); proof(headline); return; }\n    paused=message; frame=null;\n    // A pause is a break: nothing is held across it.\n    keepScore=keepCall=keepOther=null; live={score:null,call:null,other:null};\n",
"""    if(paused===message && (same||!paintedFor)){ restCall(message,ended); set(el('insHeadline'),esc(headline)); proof(headline); announce(); return; }
    if(ended && !callBox) try{recordUpdate(state,calc?.review(state));}catch{ /* the record keeps what it has */ }
    paused=message; frame=null;
    // Nothing is counted from before the pause. The keys keep an earlier figure to its own contract and fill.
    live={score:null,call:null,other:null};
"""),
("""    for(const id of ['insAnchors','insReadout','insLedgerBody','insPositioning','insRequirements'])
      if(el(id)) set(el(id),'');
    for(const card of cards){
""","""    if(!same){
    paintedFor=null;
    for(const id of ['insAnchors','insReadout','insLedgerBody','insPositioning','insRequirements'])
      if(el(id)) set(el(id),'');
    for(const card of cards){
"""),
("""      set(card.lastElementChild,esc(message));
    }
""","""      set(card.lastElementChild,esc(message));
    }
    }
"""),
("window.PanelState?.set(el('insDetails'),ended?'none':'paused',{why:message});\n    if(local){","window.PanelState?.set(el('insDetails'),ended?'none':'paused',{why:message,word:'session closed',id:paintedFor?.key,at:paintedFor?.at});\n    if(local && !same){"),
("menuKey='';menu();proof(headline);\n","menuKey='';menu();proof(headline);announce();\n"),
("      pause('State updates paused · waiting for a fresh market snapshot');\n    }\n  }","      pause('State updates paused · waiting for a fresh market snapshot');\n    }\n    announce();\n  }"),
("window.PanelState?.set(el('insDetails'),'live',{id:'rows'});","paintedFor={strike:a.strike,side:a.side,key:model.steadyKey(s,a),at:a.at};\n    window.PanelState?.set(el('insDetails'),'live',{id:paintedFor.key,at:a.at});"),
("    try{steadyNow();}catch{ /* the reading itself is unaffected */ }\n    delayedPaint();","    try{steadyNow();}catch{ /* the reading itself is unaffected */ }\n    try{remember();}catch{ /* the last kept answer stands */ }\n    delayedPaint();announce();"),
("      try{steadyNow();}catch{ live={score:null,call:null,other:null}; }\n","      try{steadyNow();}catch{ live={score:null,call:null,other:null}; }\n      try{remember();}catch{ /* the last kept answer stands, with its age */ }\n      try{saleTick();}catch{ /* the kept figure grows old */ }\n      if(!callBox) try{recordUpdate(s,frame.reviews);}catch{ /* the record keeps what it has */ }\n      announce();\n"),
("['insCall','One total and one call'],","[card?'liveCard':'insCall','One total and one word'],"),
("  for(const node of document.querySelectorAll('main > section')) {","  for(const node of document.querySelectorAll('main > section, main section[aria-label]')) {"),
("    if(!visited.has(node.id)) links.push([node.id,","    if(!visited.has(node.id) && visited.add(node.id)) links.push([node.id,"),
("    if(node.tagName==='DETAILS') node.open=true;\n","    // Folds inside folds: every closed one above the target opens first.\n    for(let d=node.parentElement?.closest?.('details');d;d=d.parentElement?.closest?.('details')) d.open=true;\n    if(node.tagName==='DETAILS') node.open=true;\n"),
("window.ApexInsights={update,pause,checkAge,show(){jump('marketEvidence');}};","window.ApexInsights={update,pause,checkAge,view:viewNow,show(){jump('marketEvidence');}};"),
("  let callOf=null;\n","  let callOf=null, paintedFor=null;\n"),
])
b=open(R+'insights.js',encoding='utf8',newline='').read()
i,j=b.index('@@CUT@@'),b.index('@@END@@')
b=b[:i]+open('view.js',encoding='utf8').read()+b[j+7:]
open(R+'insights.js','w',encoding='utf8',newline='').write(b)
