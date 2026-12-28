// The held strip uses the same frame and pre-trigger record as LIVE. No
// separate market subscription, clock, storage or forecast is involved.
(() => {
  'use strict';
  const panel=document.getElementById('heldcard');
  if(!panel) return;
  const title=document.createElement('strong'), note=document.createElement('span');
  const intro=document.createElement('div');
  intro.append(title,note);
  const cells=Array.from({length:6},()=>{
    const box=document.createElement('div'), label=document.createElement('small');
    const prior=document.createElement('span'), current=document.createElement('b');
    box.append(label,prior,' → ',current);
    return {box,label,prior,current};
  });
  panel.replaceChildren(intro,...cells.map(c=>c.box));
  const put=(el,value)=>{ if(el.textContent!==value) el.textContent=value; };
  // 25 Dec: the strip keeps its place. The last figures of the same fill stay, dated, however long the wait; with no trade, or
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
    put(note,'The six market readings, at entry and now');
    for(const c of cells){put(c.prior,'—');put(c.current,'—');if(c.current.className)c.current.className='';}
  }
  rest(null);
  // A sale during a pause: insights.js does not call again until the pause ends.
  document.addEventListener?.('apex:trade',e=>{if(kept&&e.detail&&e.detail.status!=='held')rest(null);});
  window.showHeldEvidence=frame=>{
    const held=frame?.reviews?.find(r=>r.held);
    const a=frame?.current, p=held?.trade;
    if(!p || p.unresolved || p.adjustment || !a || a.rows?.length!==cells.length ||
       !Number.isFinite(a.strike) || a.strike!==p.strike || a.side!==p.rr ||
       !['CE','PE'].includes(a.side)) {
      rest(p&&!p.unresolved&&!p.adjustment?p:null,!frame);
      return;
    }
    const prior=held.entry?.factors, hasEntry=Array.isArray(prior)&&prior.length===cells.length&&prior.some(Number.isFinite);
    const sig=window.ApexEvidence.sig;
    put(title,`${a.strike} ${a.side==='CE'?'CALL':'PUT'}${p.mark_stale?' · old price':''}`);
    put(note,hasEntry?'Points at entry → now':'Points now (entry not recorded)');
    cells.forEach((c,i)=>{
      const row=a.rows[i], points=row.quality ? row.points : null;
      put(c.label,row.label);
      put(c.prior,hasEntry?sig(prior[i]):'—');
      // docs/187 item 8: seller pressure says what a blank or a zero means; its arithmetic is unchanged
      put(c.current,row.id!=='sellers'?sig(points):!row.quality?'no data':
        typeof row.value==='number'&&Math.abs(row.value)<.005?'no side':sig(points));
      const tone=points>0?'up':points<0?'down':'';
      if(c.current.className!==tone) c.current.className=tone;
    });
    if(panel.hidden) panel.hidden=false;
    const id=JSON.stringify([p.strike,p.rr,p.t_in??p.time_in]),at=a.at??frame.at;
    kept={id,at,strike:p.strike,side:p.rr,fill:p.t_in??p.time_in};
    window.PanelState?.set(panel,'live',{id,at,max:Infinity});
  };
})();
