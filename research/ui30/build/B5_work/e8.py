import io
def patch(p,pairs):
    s=io.open(p,encoding='utf8',newline='').read(); assert '\r' not in s,p
    for a,b in pairs:
        assert s.count(a)==1,(p,s.count(a),a[:90]); s=s.replace(a,b)
    io.open(p,'w',encoding='utf8',newline='').write(s)
patch('apex/static/held.js',[
("""  // 25 Dec: the strip keeps its place. The last figures of the same fill stay, dated, for up to three minutes; with no trade,
  // or another fill, the cells are emptied and one line says so.
  let kept=null;
  function rest(p){
    const id=p?JSON.stringify([p.strike,p.rr,p.t_in??p.time_in]):null, ps=window.PanelState;
    if(panel.hidden)panel.hidden=false;
    if(kept&&id===kept.id&&(ps?ps.set(panel,'old',{id,at:kept.at,max:180,why:'The six readings of this trade have not arrived.'}):true))return;
    kept=null;
    ps?.set(panel,p?'waiting':'none',{word:'NO TRADE',why:p?'The six readings of this trade have not arrived.':'Shown while a trade is on.'});
    put(title,p?'Waiting for the six readings':'No trade on');
""","""  // 25 Dec: the strip keeps its place. The last figures of the same fill stay, dated, however long the wait; with no trade, or
  // another fill, the cells are emptied and one line says so. insights.js hands over null both while flat and in a pause:
  // the live card's view says which of the two it is.
  let kept=null;
  const LATE='The six readings of this trade have not arrived.';
  const trade=()=>{try{return window.ApexTrade?.view?.()||null;}catch{return null;}};
  function rest(p,paused){
    const id=p?JSON.stringify([p.strike,p.rr,p.t_in??p.time_in]):null, ps=window.PanelState, v=p?null:trade();
    const same=!!kept&&(p?id===kept.id:v?v.status==='held'&&v.strike===kept.strike&&v.side===kept.side&&(v.fill==null||v.fill===kept.fill):paused);
    if(panel.hidden)panel.hidden=false;
    if(same&&(ps?ps.set(panel,paused?'paused':'old',{id:kept.id,at:kept.at,max:Infinity,why:LATE}):true))return;
    kept=null;
    const on=!!p||v?.status==='held';
    ps?.set(panel,on?'waiting':'none',{word:'NO TRADE',why:on?LATE:'Shown while a trade is on.'});
    put(title,on?'Waiting for the six readings':'No trade on');
"""),
("""  rest(null);
  window.showHeldEvidence=frame=>{""","""  rest(null);
  // A sale during a pause: insights.js does not call again until the pause ends.
  document.addEventListener?.('apex:trade',e=>{if(kept&&e.detail&&e.detail.status!=='held')rest(null);});
  window.showHeldEvidence=frame=>{"""),
("      rest(p&&!p.unresolved&&!p.adjustment?p:null);\n","      rest(p&&!p.unresolved&&!p.adjustment?p:null,!frame);\n"),
("    kept={id,at};\n    window.PanelState?.set(panel,'live',{id,at,max:180});","    kept={id,at,strike:p.strike,side:p.rr,fill:p.t_in??p.time_in};\n    window.PanelState?.set(panel,'live',{id,at,max:Infinity});"),
])
patch('apex/static/voice.js',[
('stateOf.set(el, "old", { id, at: el._at, max: 180, why:','stateOf.set(el, "old", { id, at: el._at, max: Infinity, why:'),
('stateOf.set(el, "live", { id: el._id, at: s.published_s, max: 180 });','stateOf.set(el, "live", { id: el._id, at: s.published_s, max: Infinity });'),
])
