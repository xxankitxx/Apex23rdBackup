  // ---- What the live card draws: view() and the event `apex:view` -----------------------------------------------
  // One memory for each option looked at: contract, fill and number of sales. An answer is never carried to another.
  // In it a figure stays with its age; it is never blanked and never shown as new.
  const NINE=[['evidence','Market evidence','Price levels, stocks and orders'],['forecast','Option forecast','What this option is likely to do next'],
    ['conditions','Market push','Nifty, banks and big stocks'],['sidenow','Day direction','The day so far'],
    ['books','Other books','What the other books took'],['sidewatch','Option chart','The two option charts'],
    ['premium','Option holding up','Whether an option is dearer than it should be'],['desks','Past patterns','How trades like this one went'],
    ['lab','Next 2 minutes','Where Nifty leans for two minutes']];
  const NOT_FLAT=new Set(['conditions','books','desks']), OLD_S=60, LINE_S=5, LIGHT_S=10, MOVED_S=10;
  const memory=new Map(); let pick=null, told='', fault=false;
  const one=n=>Number.isFinite(n)?Math.round(n*10)/10+0:null, words={take:'for',cheaper:'split',away:'against'};
  // Reads one option once a publication: its total, its steadied word and its small lines.
  function note(a) {
    const s=state, key=model.steadyKey(s,a), at=Number.isFinite(a?.at)?a.at:s.published_s;
    let m=memory.get(key);
    if(!m){
      m={key,rows:new Map(),lines:{}};
      memory.set(key,m);
      while(memory.size>8) memory.delete(memory.keys().next().value);
    }
    if(m.seen!=null && at<m.seen) return m;
    let c=null; try { c=model.callTotal(s,a,window.apexPanelData); } catch { c=null; }
    m.seen=at; m.answers=c?c.n:0; m.asked=c?c.of:0;
    const w=model.steadyWord(m.word,key,at,c); m.word=w.keep;
    if(c && c.n>0){
      const share=model.callShares(c), moved=m.call?model.callMoved(m.call,c):null;
      if(moved) m.moved={at,...moved};
      m.at=at; m.call=c; m.said=w.call||c; m.share=share; m.depth=model.callDepth(c);
      for(const r of c.rows) if(r.weight>0 && r.x!=null) m.rows.set(r.id,{x:r.x,points:share.by[r.id]??0,at});
    }
    const rows=Array.isArray(a.rows)?a.rows:[], quiet=(k,v)=>{
      const was=m.lines[k];
      if(v && (!was || was.v===v || at-was.changed>=LINE_S)) m.lines[k]={v,at,changed:was?.v===v?was.changed:at};
    };
    quiet('stocks',rows[1]?.quality?rows[1].face:''); quiet('queue',rows[2]?.quality?rows[2].face:'');
    // Lights: one that goes blind for a moment keeps its last answer for ten seconds.
    const steps=rows[0]?.facts?.steps;
    if(Array.isArray(steps)) m.steps=steps.slice(0,4).map((x,i)=>{
      const was=m.steps?.[i];
      return x.state==='blind' && was && was.state!=='blind' && was.label===x.label && at-was.at<=LIGHT_S ? was : {label:x.label,state:x.state,at};
    });
    for(const [k,v] of [['levels',rows[4]?.facts?.ruler],['oi',rows[3]?.facts?.oi],['tilt',rows[5]?.facts?.tilt]]) if(v) m[k]={v,at};
    const q=frame?.pack?.analysis?.queue, r=q?.result, p=s.pos;
    if(p && q?.held===true && q.k===p.strike+'|'+p.rr && q.qty===p.qty && Number.isFinite(r?.buyFee) && Number.isFinite(r?.sellFees))
      m.cost={rs:Math.round((r.buyFee+r.sellFees)*100)/100,points:Math.round((r.buyFee+r.sellFees)/p.qty*100)/100};
    return m;
  }
  // Flat: the at-the-money call and put. The one shown changes at once for a clear lead (15 points), else after 10 s.
  function remember() {
    fault=false;
    const s=state;
    if(!frame || !s || !model?.callShares) return;
    if(s.pos){ pick=null; note(frame.current); return; }
    const near=rr=>[frame.current,frame.other].find(v=>v?.side===rr && v.strike===s.atm) ||
      frame.candidates?.get(`NIFTY|OPT|${s.w0}|${s.atm}|${rr}`) || [frame.current,frame.other].find(v=>v?.side===rr);
    const both={CE:near('CE'),PE:near('PE')}, mem={}, at=s.published_s;
    for(const rr of ['CE','PE']) if(both[rr]) mem[rr]=note(both[rr]);
    const total=rr=>mem[rr]?.at===mem[rr]?.seen && Number.isFinite(mem[rr]?.call?.total) ? mem[rr].call.total : -Infinity;
    const best=total('PE')>total('CE')?'PE':'CE';
    let rr=pick?.side, since=null;
    if(!rr || !both[rr]) rr=both[best]?best:both.CE?'CE':'PE';
    else if(best!==rr && total(best)>total(rr)){
      since=pick.since??at;
      if(total(best)-total(rr)>=15 || at-since>=10){ rr=best; since=null; }
    }
    const v=both[rr], o=both[rr==='CE'?'PE':'CE'];
    pick=v?{side:rr,strike:v.strike,since,other:o?{side:o.side,strike:o.strike}:null}:null;
  }
  const signOf=x=>x>.05?'with':x<-.05?'against':'neither';
  function viewNow() {
    const s=state, p=s?.pos||null, now=clockNow(), closed=s?.phase==='CLOSED'||s?.feed==='DONE';
    const bad=!!p && !!(p.unresolved||p.adjustment||p.stale), leg=p?{strike:p.strike,side:p.rr}:pick;
    let key=null; try { key=s&&leg?model.steadyKey(s,leg):null; } catch { key=null; }
    const m=closed||bad||!key?null:memory.get(key), has=Number.isFinite(m?.at);
    const age=at=>Number.isFinite(at)&&Number.isFinite(now)?Math.max(0,now-at):null, old=has?age(m.at):null;
    const state1=closed?'none':!has?(fault?'failed':'waiting'):old==null||old>OLD_S?'old':paused||old>5?'paused':'live';
    const enough=has && m.call.n>=callCfg.min, said=enough?m.said:null, fresh=has&&old!=null&&old<=5;
    const why=typeof paused==='string'?paused.replace(/^(Scores|State updates) paused · /,'').replace(/^data guard · /,'data check · '):'';
    let line='';
    if(closed) line='session closed';
    else if(bad) line='position not verified';
    else if(!has) line=why||'waiting for the first answers';
    else if(state1!=='live') line=why||'no new answer';
    else if(!enough) line=m.call.n+' of '+m.call.of+' answered';
    else if(said.crossing) line='at the '+whole(said.crossing)+' line';
    else if(m.moved && m.seen-m.moved.at<=MOVED_S){
      const list=m.moved.left.length?m.moved.left:m.moved.joined;
      line=whole(m.moved.by)+': '+(m.moved.left.length&&m.moved.joined.length?'answers changed':(list.length===1?list[0]:list.length+' answers')+(m.moved.left.length?' left':' joined'));
    }
    const rows=NINE.map(([id,name,what])=>{
      const base={id,name,points:null,value:null,state:'waiting',ageMs:null,counted:false,say:what};
      if(closed || !p && NOT_FLAT.has(id)) return {...base,state:'none'};
      const r=has?m.rows.get(id):null;
      if(!r) return base;
      const counted=r.at===m.at, a=age(r.at);
      return {...base,points:r.points,value:Math.round(r.x*1000)/1000,state:counted&&state1!=='old'?state1:'old',ageMs:a==null?null:Math.round(1000*a),counted,
        say:what+': '+{with:'for this option',against:'against this option',neither:'no side'}[signOf(r.x)]};
    });
    const mem=x=>x?{...x.v,ageMs:age(x.at)==null?null:Math.round(1000*age(x.at))}:null;
    const said1=(k,none)=>({line:has&&old<=OLD_S&&m.lines[k]&&age(m.lines[k].at)<=OLD_S?m.lines[k].v:none});
    const cash=typeof s?.now==='string' && s.now.slice(11,16)>='15:30';
    const ours=!!sale && !!p && !bad && !closed && sale.key===JSON.stringify([p.key,p.t_in,p.qty]), sAge=ours?age(sale.at):null;
    const o=!p&&!closed&&pick?.other?memory.get(model.steadyKey(s,pick.other)):null, oFresh=o&&Number.isFinite(o.at)&&age(o.at)<=5;
    return Object.freeze({key:closed||bad?null:key,held:!!p,fill:Number.isFinite(p?.t_in)?p.t_in:null,strike:leg?.strike??null,side:leg?.side??null,
      expiry:p?.expiry||s?.w0||null,at:has?m.at:null,ageMs:old==null?null:Math.round(1000*old),state:state1,
      total:has?one(m.call.total):null,shown:has?whole(m.share.total):'–',
      word:!has||state1==='old'?'':said?said.badge:'TOO FEW ANSWERS',tone:said&&fresh?words[said.bucket]||'none':'none',
      answered:has?m.call.n:0,possible:has?m.call.of:p?NINE.length:NINE.length-NOT_FLAT.size,thin:has?!!m.depth?.thin:false,note:line,
      lo:has&&m.depth?one(m.depth.lo):null,hi:has&&m.depth?one(m.depth.hi):null,
      rows,sale:ours?{net:sale.net,units:sale.units,of:sale.qty,ageMs:sAge==null?null:Math.round(1000*sAge),state:sAge!=null&&sAge<=(model.SALE?.fresh_s??3)?'live':'old',est:sale.est}:null,
      cost:has&&p&&m.cost?m.cost:null,avwap:has&&m.steps?m.steps.map(x=>({label:x.label,state:x.state})):[],
      stocks:said1('stocks',closed||cash?'Cash market closed at 15:30':'Waiting for the stocks'),queue:said1('queue',closed?'Session closed':'Waiting for order changes'),
      levels:has?mem(m.levels):null,oi:has?mem(m.oi):null,tilt:has?mem(m.tilt):null,
      other:oFresh?{strike:pick.other.strike,side:pick.other.side,shown:whole(o.share.total),word:o.call.n>=callCfg.min?o.said.badge:'TOO FEW ANSWERS',tone:o.call.n>=callCfg.min?words[o.said.bucket]||'none':'none'}:null});
  }
  // Tells the card. On every change, and once a second while what is shown is growing old.
  function announce() {
    try {
      const v=viewNow(), quiet=JSON.stringify(v,(k,x)=>k==='ageMs'||k==='at'?undefined:x)+(v.state==='live'?v.at:Math.floor((v.ageMs??0)/1000));
      if(quiet===told) return;
      told=quiet;
      if(typeof document.dispatchEvent==='function' && typeof CustomEvent==='function') document.dispatchEvent(new CustomEvent('apex:view',{detail:v}));
    } catch(err) { console.warn('Live view unavailable',err); }
  }
