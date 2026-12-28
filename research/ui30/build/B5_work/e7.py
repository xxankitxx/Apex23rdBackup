import io
p='apex/static/session-panel.js'; s=io.open(p,encoding='utf8',newline='').read(); assert '\r' not in s
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
def span(a,b,new):
    global s
    i=s.index(a); assert s.count(a)==1,a; j=s.index(b,i); s=s[:i]+new+s[j:]

# 1. the block above the folds: one line and six cells, always the same height; its sentences go into a fold of their own
span("  function pulse(p,f){","  function Room(d,f){","""  // One line and six cells, the same height whatever arrives, so nothing under it moves. The sentences are in the last fold.
  function pulse(from,why){
    const f=from?.[1],p=f?.pack,c=p?.analysis.counts;
    const bucket=!p?null:p.held?c.fill:c.byReference?.[f.current.side],of=bucket?.expected??bucket?.n;
    return '<small>'+esc(p?'Snapshot of '+clock(p.at)+' IST · how often each reading was there '+
      (p.held?'since the buy':'today, for the nearest '+(f.current.side==='CE'?'call':'put')):why)+'</small>'+
      '<div class="sessionRates">'+names.map((k,i)=>'<span>'+k+' <b>'+(p?ratio(bucket?.factors?.[i],of):'–')+'</b></span>').join('')+'</div>';
  }
  function remarks(from){
    const f=from?.[1],p=f?.pack;
    if(!p)return {n:0,html:''};
    const {analysis:d,health:h}=p,warn=d.warnings||[];
    let out=note('Snapshot of '+clock(p.at)+' IST. The score never uses an older snapshot than its own second.');
    if(warn.length)out+='<div class="sessionWarn">'+warn.map(note).join('')+'</div>';
    if(h.failures||h.skipped||h.capped)out+=note(h.skipped+' dashboard publications skipped · '+h.failures+' observer errors'+(h.capped?' · daily recording limit reached':'')+'. See Availability.');
    if(d.comparison?.covered>0){
      const m=d.comparison;
      out+=note((p.held?'Held contract':'ATM call')+' · 1m balance change '+signed(m.changed)+
        ' pts. At equal factor budgets '+signed(m.shared)+' pts, budget change '+signed(m.mix)+
        ' pts. Instrument overlap is unknown.');
    }
    if(d.peak)out+=note('Best observed full-size bid sweep ₹'+fmt(d.peak.price)+' at '+clock(d.peak.at)+' IST · net ₹'+signed(d.peak.netRs)+' · '+(d.peak.basis||'basis not stated')+(ok(d.peak.sourceRs)?' · at the rule price before charges ₹'+signed(d.peak.sourceRs):'')+'.');
    const active=d.rows.find(r=>r.k===f.current.strike+'|'+f.current.side);
    if(active?.why)out+=note(leg(active.k)+' · '+active.why);
    if(d.opinion)out+=note(d.opinion);
    if(d.distress?.length)out+=note('Premium up through the prior ask while OI fell · '+d.distress.map(x=>leg(x.k)+' ('+signed(x.oi)+
      (Number.isSafeInteger(x.checks)&&Number.isSafeInteger(x.of)?' · '+x.checks+'/'+x.of+' covering checks'+(x.cover?' · '+x.cover:''):'')+')').join(', ')+
      '. Covering is one reading consistent with this. The seller is unknown.');
    return {n:warn.length,html:out};
  }
""")

# 2. the first line of the comparison came and went with every exact snapshot and pushed the table: it is always there now
one("""    const current=ok(f.sessionStamp);
    let out=current?'':note('Earlier or unmatched observer reading. Prices, grades and ranks below describe that snapshot only. Check the current LIVE bid and size separately.');
""","""    let out=note('Prices, grades and ranks are those of the snapshot. The live card has the current bid.');
""")
one("      [current?'Rank':'Then rank','Contract',","      ['Rank','Contract',")

# 3. what is drawn when
span("  function detail(id){","  function backupCharts(s) {","""  // docs/194: the folds keep their places and their last picture, however long the wait, while the day, the expiry and the
  // trade are the same. The time of the snapshot stands above them and in every body. One slow or refused answer of the
  // observer turns several publications away (measured 25 Dec: 2 to 17 s), so up to CALM seconds nothing on the page changes;
  // then the one label says OLD or PAUSED with the time. Another trade empties them at once, except the two that do not
  // depend on a trade. Nothing here reaches the score.
  const CALM=10, MARKET=['Breadth','Risk'], day=s=>JSON.stringify([s?.now?.slice(0,10),s?.w0]);
  const owner=s=>JSON.stringify([day(s),s?.pos?[s.pos.key,s.pos.t_in]:null]);
  let kept=null, who=null, now=null, reason='', late='', timer=0;      // kept: the newest snapshot. who: the trade on the page
  const mine=id=>!!kept&&!!who&&(MARKET.includes(id)?kept.day===who.day:kept.id===who.id);
  const extra=(()=>{                                                    // the sentences, last so that opening it moves nothing
    try{const e=document.createElement('details');e.id='sessionNotes';e.innerHTML='<summary>Warnings and notes<span></span></summary><div></div>';host.append(e);return e;}
    catch{return null;}
  })();
  function detail(id){
    const e=el(id);if(!e)return;
    const watch=id==='Watch',body=watch?e:e.lastElementChild,from=mine(id)?kept.from:id==='Health'?now:null;
    if(!from){fill(body,watch?'':note(reason));return;}
    if(!(watch?e.parentElement.open:e.open))return;
    const [s,f]=from;
    try{fill(body,(f.pack?note('Snapshot of '+clock(f.pack.at)+' IST'+(late?' · '+late:'')):'')+panels[id](f.pack?.analysis,f,s));}
    catch{fill(body,note('Detail unavailable for this snapshot.'));}
  }
  for(const id of Object.keys(panels)){
    const e=el(id);
    (id==='Watch'?e?.parentElement:e)?.addEventListener('toggle',()=>detail(id));
  }
  function draw(state,why,word){
    host.hidden=false;
    for(const id of Object.keys(panels)){const e=el(id);if(e?.hidden)e.hidden=false;detail(id);}
    const from=mine('Room')?kept.from:null,r=remarks(from),label=extra?.querySelector?.('summary span');
    fill(el('Pulse'),pulse(from,why));
    fill(extra?.lastElementChild,r.html||note(why||'Nothing yet.'));fill(label,r.n?r.n+(r.n===1?' warning':' warnings'):'');
    window.PanelState?.set(host,state,{id:who.id,at:from?kept.at:undefined,max:Infinity,why,word});
  }
  function rest(state,why,s){
    clearTimeout(timer);
    who={id:owner(s),day:day(s)};reason=why;
    const over=state==='none'||state==='failed';
    if(over)kept=null;
    const left=mine('Room')?CALM-(performance.now()-kept.born)/1000:0;
    if(left>0){timer=setTimeout(()=>rest(state,why,s),left*1000+20);timer?.unref?.();return;}
    now=s?[s,{}]:null;late=why.replace(/\\.$/,'');
    draw(state,why,s?.phase==='CLOSED'||s?.feed==='DONE'?'session closed':undefined);
  }
  function clear(state='waiting',why='Waiting for the next reading.',s=null){rest(state,why,s);}
  function paint(s,f){
    try{
      if(s.mode!=='live'){rest('none','Live sessions only.',s);return;}
      if(!f.pack||!mayUseObserver(s)){
        rest('old',s.pos?.mark_stale?'The held option has no fresh price.':fail?'The observer did not answer.':'Waiting for a snapshot of '+(s.pos?'this trade.':'this minute.'),s);
        return;
      }
      const id=owner(s),p=kept?.from[1];
      if(!late && kept?.id===id && who?.id===id && p.pack===f.pack && p.sessionStamp===f.sessionStamp &&
         p.current.at===f.current.at && p.current.side===f.current.side && p.current.strike===f.current.strike)return;
      clearTimeout(timer);
      who={id,day:day(s)};late='';now=[s,f];
      kept={...who,at:f.pack.at,born:performance.now()-1000*Math.max(0,s.published_s-f.pack.at),from:now};
      draw('live','');
    }catch{rest('failed','This panel could not be drawn.',s);}
  }
  try{rest('waiting','Waiting for the first snapshot.',null);}catch{ /* the first paint draws it */ }
""")
one("busy=false,due=-Infinity,last=null,fail=false;","busy=false,due=-Infinity,fail=false;")
io.open(p,'w',encoding='utf8',newline='').write(s)
