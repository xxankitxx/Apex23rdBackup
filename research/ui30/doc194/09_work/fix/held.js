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
  window.showHeldEvidence=frame=>{
    const held=frame?.reviews?.find(r=>r.held);
    const a=frame?.current, p=held?.trade;
    if(!p || p.unresolved || p.adjustment || !a || a.rows?.length!==cells.length ||
       !Number.isFinite(a.strike) || a.strike!==p.strike || a.side!==p.rr ||
       !['CE','PE'].includes(a.side)) {
      if(!panel.hidden) panel.hidden=true;
      return;
    }
    const prior=held.entry?.factors, hasEntry=Array.isArray(prior)&&prior.length===cells.length&&prior.some(Number.isFinite);
    const sig=window.ApexEvidence.sig;
    put(title,`Held · ${a.strike} ${a.side}${p.mark_stale?' · stale mark':''}`);
    put(note,hasEntry?'Weighted points · pre-trigger → now':'Entry unavailable · current points only');
    cells.forEach((c,i)=>{
      const row=a.rows[i], points=row.quality ? row.points : null;
      put(c.label,row.label);
      put(c.prior,hasEntry?sig(prior[i]):'—');
      // docs/187 item 8: seller pressure says what a blank or a zero means; its arithmetic is unchanged
      put(c.current,row.id!=='sellers'?sig(points):!row.quality?'no data':
        typeof row.value==='number'&&Math.abs(row.value)<.005?
          (Math.round(row.facts?.record?.sell_value_moving)||Math.round(row.facts?.record?.sell_value_fixed)?'unclear':'no side'):sig(points));
      const tone=points>0?'up':points<0?'down':'';
      if(c.current.className!==tone) c.current.className=tone;
    });
    if(panel.hidden) panel.hidden=false;
  };
})();
