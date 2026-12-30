// Two independent Nifty futures histories. Rendering never samples prices, requests
// data, changes trade scores, or starts its own timers.
((root) => {
  'use strict';
  const finite = Number.isFinite, positive = n => finite(n) && n > 0;
  const price = new Intl.NumberFormat('en-IN', {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const labels = ['S/R score', 'Time · IST', 'Nifty spot', 'Futures', 'Futures level', 'Level strength'];
  // 29 Dec: the table shows the measured S/R score (−100 to +100). The weighted points (15 × score × coverage ÷ 100) are a second
  // list behind the button, never the default: the owner read them as the score. Coverage stands under each score as its own figure.
  const names = {false:'S/R score', true:'Weighted points /15'};
  const share = q => finite(q) && q > 0 && q <= 1 ? Math.round(100*q)+'% covered' : '';
  const states = {live:'Live', paused:'Paused', old:'Stale', waiting:'Waiting', closed:'Closed'};
  const px = n => positive(n) ? price.format(n) : '—';
  const clock = t => new Date(Math.floor(t * 1000) + 19800000).toISOString().slice(11,23);
  const timeOK = t => positive(t) && t < 1e11;
  const signed = n => +n.toFixed(2) === 0 ? '0.00' : (n > 0 ? '+' : '−') + Math.abs(n).toFixed(2);
  const tone = n => !finite(n) || +n.toFixed(2) === 0 ? 'even' : n > 0 ? 'up' : 'down';
  const put = (el, text) => { if (el.textContent !== text) el.textContent = text; };
  const tag = (el, key, v) => { if (el.dataset[key] !== v) el.dataset[key] = v; };
  const hide = (el, v) => { if (el.hidden !== v) el.hidden = v; };
  let ui;
  function mount(doc) {
    if (!doc?.getElementById) return;
    const el=id=>doc.getElementById(id);
    const ids=['topSRJump','topSR','topSRInfo','srHistory','srHistoryState','srHistoryEmpty','srCoverage','srRankClock'];
    const nodes=ids.map(el);
    const parts=['srSupports','srResistances'].map(id=>[el(id)?.tBodies[0],el(id+'Count'),el(id+'Wait')]);
    if (nodes.some(x=>!x) || parts.some(p=>p.some(x=>!x))) return;
    const [jump,score,info,panel,status,empty,coverage,rankClock]=nodes;
    const child=(parent,type,cls)=>{
      const n=doc.createElement(type);
      n.className=cls;
      parent.appendChild(n);
      return n;
    };
    const tracks=parts.map(([body,count,wait])=>{
      const slots=Array.from({length:5},(_,rank)=>{
        const tr=child(body,'tr','sr-row');
        tr.hidden=true;
        let cover;
        const [value,time,spot,fut,level,strength]=labels.map((label,i)=>{
          const td=child(tr,'td','sr-col-'+i);
          if(!i) child(td,'span','sr-rank').textContent=String(rank+1);
          const name=child(td,'span','sr-label');
          name.textContent=label;
          name.setAttribute('aria-hidden','true');
          const figure=child(td,'span',i===5?'sr-weight':'sr-val');
          if(!i) cover=child(td,'span','sr-cover');
          return figure;
        });
        return {tr,time,level,strength,value,cover,spot,fut};
      });
      return {count,wait,slots};
    });
    const mode=el('srRankMode');
    if(mode) mode.onclick=()=>{ui.byPoints=!ui.byPoints;render(ui.last);};
    const heads=['srSupports','srResistances'].map(id=>el(id)?.querySelector?.('th'));
    return {jump,score,info,panel,status,empty,coverage,rankClock,tracks,mode,heads,byPoints:false};
  }
  function fill(slot,p,zone,weighted) {
    if (slot.last===p && slot.weighted===weighted) return;
    slot.last=p;
    slot.weighted=weighted;
    if(!p){hide(slot.tr,true); return;}
    put(slot.time,clock(p.at));
    put(slot.level,px(zone?.level));
    put(slot.strength,zone?String(zone.strength)+'/100':'—');
    const rank=weighted?p.points:p.value;
    put(slot.value,signed(rank));
    if(slot.value.previousElementSibling)put(slot.value.previousElementSibling,names[weighted]);
    put(slot.cover,share(p.quality));
    tag(slot.cover,'depth',!share(p.quality)?'none':p.quality<.2?'thin':p.quality<.5?'partial':'broad');
    tag(slot.value,'tone',tone(rank));
    slot.value.title='S/R score '+signed(p.value)+(finite(p.quality)?' · '+(100*p.quality).toFixed(1)+'% covered':'')+(finite(p.points)?' · weighted '+signed(p.points)+' of 15 points':'');
    put(slot.spot,px(p.spot));
    slot.spot.title=positive(p.spot)?'Nifty spot at this observation':'No verified Nifty spot at this observation';
    put(slot.fut,px(p.fut));
    hide(slot.tr,false);
  }
  function render(data={}) {
    const {rows,support,resistance,supportPoints,resistancePoints,quality,now,last,state,source,reason,rankSource,frozen,partial}=data;
    if (!ui) ui=mount(root.document);
    if (!ui) return;
    ui.last=data;
    const available=Array.isArray(supportPoints)&&Array.isArray(resistancePoints);
    const weighted=!!(ui.mode && available && ui.byPoints);
    if(ui.mode){
      hide(ui.mode,!available);
      const state=String(weighted);
      if(ui.mode.getAttribute('aria-pressed')!==state)ui.mode.setAttribute('aria-pressed',state);
      put(ui.mode,weighted?'Show S/R score':'Show weighted points');
      for(const head of ui.heads)if(head)put(head,names[weighted]);
    }
    const input=Array.isArray(rows)?rows:[];
    const valid=p=>timeOK(p?.at) && finite(p.value) && Math.abs(p.value)<=100 &&
      (!timeOK(now) || p.at<=now);
    const head=valid(input[0]) ? input[0] : null;
    const seen=head && timeOK(last) && last>=head.at && (!timeOK(now) || last<=now) ? last : head?.at;
    const stamp=seen ? clock(seen).slice(0,8) : '';
    let stage=Object.hasOwn(states,state) ? state : 'waiting';
    if (stage==='live' && !head) stage='waiting';
    if (stage==='live' && (!timeOK(now) || now-seen>5)) stage='old';
    const details=[states[stage],stamp].filter(Boolean).join(' · ');
    tag(ui.jump,'state',stage);
    tag(ui.jump,'tone',tone(head?.value));
    tag(ui.panel,'state',stage);
    put(ui.score,head ? signed(head.value) : '—');
    put(ui.info,details);
    put(ui.status,[source,details+(stamp?' IST':'')].filter(Boolean).join(' · '));
    const note=typeof reason==='string' ? reason.trim() : '';
    const message=note || (stage==='closed'?'No measured readings recorded for this session.':
      stage==='paused'?'Market data paused. Waiting for a fresh reading.':'Waiting for the first measured S/R score.');
    hide(ui.empty,!!head && !note);
    if (!ui.empty.hidden) put(ui.empty,message);
    const covered=positive(quality)&&quality<=1&&head;
    put(ui.coverage,covered ? (stage==='live'?'Now ':'Last ')+(100*quality).toFixed(1)+'% covered' : '');
    tag(ui.coverage,'depth',!covered?'none':quality<.2?'thin':quality<.5?'partial':'broad');
    let missingSpot=false;
    function paint(track,list,key){
      const dir=key==='support'?1:-1;
      let n=0;
      for(const slot of track.slots) {
        const row=list?.[n], zone=row?.[key];
        const field=weighted?'points':'value';
        const ok=valid(row) && dir*row[field]>0 && (!n || dir*(row[field]-list[n-1][field])<0);
        fill(slot,ok?row:null,zone,weighted);
        if(ok) {n++; if(!positive(row.spot))missingSpot=true;}
      }
      put(track.count,n+' of 5');
      hide(track.wait,n>0);
      if(!n)put(track.wait,(frozen||stage==='closed'?'No recorded ':'Waiting for a ')+(dir===1?'positive':'negative')+
        (weighted?' weighted reading':' score')+' with at least 20% coverage.');
    }
    paint(ui.tracks[0],weighted?supportPoints:support,'support');
    paint(ui.tracks[1],weighted?resistancePoints:resistance,'resistance');
    put(ui.rankClock,[rankSource, frozen?'Frozen at 15:00 IST':'09:15 – 15:00 IST','Ranks require ≥20% coverage',
      missingSpot?'Spot — means no verified spot at capture':'',partial?'Gaps recorded':''].filter(Boolean).join(' · '));
  }
  root.ApexSRView=Object.freeze({render});
})(window);
