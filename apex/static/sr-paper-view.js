// One observer, eight paper ledgers. This view never owns a position.
((root) => {
  'use strict';
  const finite=Number.isFinite, epoch=t=>finite(t)&&t>0&&t<1e11;
  const local=t=>new Date(Math.floor(t*1000)+19800000).toISOString();
  const time=t=>epoch(t)?local(t).slice(11,19):'—';
  const money=new Intl.NumberFormat('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
  const sign=x=>x<0?'−':x>0?'+':'';
  const cash=(v,signed=true)=>finite(v)?(signed?sign(v):v<0?'−':'')+'₹'+money.format(Math.abs(v)):'—';
  const score=v=>finite(v)?sign(v)+Math.abs(v).toFixed(2):'—';
  const basis=(p,weighted)=>weighted?'Weighted '+score(p.points)+' pts · Raw '+score(p.score):
    'S/R '+score(p.score)+(finite(p.points)?' · '+score(p.points)+' pts':'');
  const provenance=p=>[epoch(p.trigger)?'Signal '+time(p.trigger):'',
    finite(p.quality)&&p.quality>0&&p.quality<=1?(p.quality*100).toFixed(1)+'% covered':'',
    epoch(p.confirmation)?'Confirmed '+time(p.confirmation):''].filter(Boolean).join(' · ');
  const best=p=>'Best open estimate '+cash(p.peak)+(epoch(p.peakAt)?' at '+time(p.peakAt):'');
  const count=n=>Number.isSafeInteger(n)&&n>=0?n:'—';
  const leg=x=>x&&finite(x.strike)&&['CE','PE'].includes(x.rr)?
    x.strike+(x.rr==='CE'?' CALL':' PUT'):'Contract unavailable';
  const text=(n,s)=>{if(n.textContent!==s)n.textContent=s;};
  const tone=(n,x)=>{
    const t=finite(x)&&x!==0?(x>0?'up':'down'):'even';
    if(n.dataset.tone!==t)n.dataset.tone=t;
  };
  const show=(n,v)=>{if(n.hidden===!!v)n.hidden=!v;};
  // The level books. Each line is what the owner reads at a glance: no rule text beyond one line.
  const CARDS=[['srLevel','Buy at the level','Futures reaches a strong tested level → buy the bounce'],
    ['srAgree','Level and score agree','Same touch, only when the S/R score points the same way'],
    ['srTrap','Failed break','Level breaks, price is back within 5 min → buy the come-back']];
  const points=new Intl.NumberFormat('en-IN',{maximumFractionDigits:2});
  const at=p=>(p.side==='support'?'Support ':'Resistance ')+(finite(p.level)?points.format(p.level):'—')+
    (finite(p.strength)?' · strength '+p.strength:'');
  const mark=(n,k,v)=>{if(n.dataset[k]!==v)n.dataset[k]=v;};
  function fold(button,target,label){
    // A button, not a second kind of <details>: the pair's own two disclosures stay the only ones.
    target.hidden=true;button.type='button';
    const set=open=>{target.hidden=!open;button.setAttribute?.('aria-expanded',String(open));
      button.textContent=(open?'▾ ':'▸ ')+label();};
    button.relabel=()=>{const s=(target.hidden?'▸ ':'▾ ')+label();if(button.textContent!==s)button.textContent=s;};
    button.addEventListener?.('click',()=>set(target.hidden));
    set(false);
  }
  let ui;
  function mount(doc){
    let host=doc?.getElementById?.('srPaper');
    if(!host)return;
    function child(parent,tag,cls,value){
      const n=doc.createElement(tag);
      if(cls)n.className=cls;
      if(value)n.textContent=value;
      parent.appendChild(n);return n;
    }
    host.textContent='';
    const top=child(host,'div','lb-head');
    child(top,'h2','lb-heading','S/R level books · Shadow');
    child(top,'span','lb-label','Three paper books · all-in · after charges');
    child(top,'span','lb-exits','Sells: level gives way · target · stop · half of best gain back · time limit');
    const coverage=child(top,'div','sp-coverage'),market=child(top,'div','pl-market');
    const row=child(host,'div','lb-row');
    const cards=CARDS.map(([field,name,rule])=>{
      const card=child(row,'article','lb-card'),head=child(card,'div','lb-top');
      card.dataset.book=field;
      child(head,'strong','lb-name',name);
      const badge=child(head,'b','lb-badge');
      child(card,'div','lb-rule',rule);
      const nums=child(card,'div','lb-nums'),booked=child(nums,'span','lb-booked'),tally=child(nums,'span','lb-tally'),
        open=child(nums,'span','lb-open');
      const line=child(card,'div','lb-line'),warning=child(card,'div','lb-warning');
      const more=child(card,'button','lb-more'),list=child(card,'ol','lb-list');
      const u={field,card,badge,booked,tally,open,line,warning,more,list,count:0,sig:''};
      u.rows=Array.from({length:5},()=>{
        const li=child(list,'li');
        return {row:li,cells:['b','span','span','span','b','span'].map(t=>child(li,t)),prev:null};
      });
      fold(more,list,()=>'Latest closes'+(u.count?' · '+u.count:''));
      return u;
    });
    const older=child(host,'button','lb-older'),host0=host;
    host=child(host0,'div','lb-old');
    fold(older,host,()=>'Score-record pair (older)');
    const heading=child(host,'div','sp-head');
    child(heading,'h2','sp-heading','S/R extremes · Shadow');
    const label=child(heading,'span','sp-label','All-in paper books · after charges');
    const comparison=child(heading,'span','sp-compare');
    const pair=child(host,'div','sp-pair');
    const raw=book(false), weighted=book(true);
    const lab=child(host0,'div','pl-lab'),head=child(lab,'div','lb-head');
    child(head,'h2','lb-heading','When the pair is quiet');
    child(head,'span','lb-label','Paper only · separate all-in accounts · never add these results');
    const status=child(head,'div','pl-market'),detail=child(lab,'div','pl-detail'),grid=child(lab,'div','lb-row');
    const stages=[['expansion','1   Premium after costs','Can the move cover spread, depth, decay and fees?'],
      ['continuation','2   Add trend confirmation','Does the move have breadth, bank or finance support and order flow?'],
      ['protection','3   Protect gains earlier','Same entry test, tighter exit when the move weakens.']].map(([id,title,rule])=>{
        const cell=child(grid,'div','lb-card pl-card');
        child(cell,'strong','lb-name',title);child(cell,'div','lb-rule',rule);
        const nums=child(cell,'div','lb-nums');
        return {id,net:child(nums,'b','lb-booked'),stats:child(nums,'span','lb-tally'),why:child(cell,'div','lb-line'),
          trade:child(cell,'div','pl-close')};
      });
    const review=child(lab,'div','pl-review');
    const panels=['Opportunity watch','Last 60-second forecast','Later full-size bids'].map(title=>{
      const box=child(review,'div','pl-test');
      child(box,'strong','pl-heading',title);
      return {value:child(box,'b','pl-value'),detail:child(box,'div','pl-note')};
    });
    const studyRow=child(lab,'div','pl-studies');
    const studies=['Why the pair waited','Failed breaks · new entries','Protecting gains · earlier exits'].map(title=>{
      const box=child(studyRow,'div','pl-test');
      child(box,'strong','pl-heading',title);
      return {value:child(box,'b','pl-value'),detail:child(box,'div','pl-note')};
    });
    return {raw,weighted,comparison,coverage,label,cards,market,status,detail,stages,panels,studies};
    function book(weighted){
      const fold=child(pair,'details'),top=child(fold,'summary');
      fold.dataset.book=weighted?'weighted':'raw';
      child(top,'strong','sp-title',weighted?'Coverage-weighted':'Raw score');
      const state=child(top,'b','sp-state'),booked=child(top,'span','sp-booked'),
        open=child(top,'span','sp-open'),asOf=child(top,'span','sp-asof');
      const note=child(top,'span','sp-note'),warning=child(top,'span','sp-warning');
      const body=child(fold,'div','sp-body'),stats=child(body,'div','sp-stats'),
        current=child(body,'div','sp-current');
      child(body,'p','sp-key','Independent paper experiment · separate from Shadow 24. '+
        (weighted?'Ranks raw × coverage × 15 / 100. ':'Ranks signed Nifty scores before weighting. ')+
        'A new top-five extreme needs futures confirmation and an option bid above the original ask. Fills use visible quantities. Open values are estimates.');
      const caption=child(body,'h4','sp-caption'),list=child(body,'ol','sp-list');
      const rows=Array.from({length:10},()=>{
        const row=child(list,'li');
        const cells=['b','span','span','span','b','span'].map(t=>child(row,t));
        return {row,cells};
      });
      return {top,state,booked,open,asOf,note,warning,stats,current,caption,rows,weighted};
    }
  }
  // A session-level sum across the two books would count the same capital twice.
  // Compare only like-for-like booked changes. Keep unsettled and open P&L separate.
  function sameSettings(raw,weighted){
    if(raw.ranking!=='raw'||raw.start!==weighted.start||raw.start<=0||
      typeof raw.policy!=='string'||raw.policy.length>256)return false;
    try{
      const rules=JSON.parse(raw.policy);
      return Array.isArray(rules)&&rules.length===8&&rules[0]===raw.start&&
        weighted.policy===JSON.stringify([...rules,'weighted']);
    }catch{return false;}
  }
  function compare(a,b,finished){
    const raw=a.last, weighted=b.last;
    if(!raw||!weighted)return 'Waiting for both books';
    if(raw.disabled||weighted.disabled)return 'Comparison unavailable · book stopped';
    if(a.stale||b.stale)return 'Comparison paused · stale readings';
    if(raw.at!==weighted.at||!!raw.ended!==!!weighted.ended||!raw.stream||raw.stream!==weighted.stream)
      return 'Waiting for the same observation';
    if(raw.warning||weighted.warning)return 'Partial record · comparison withheld';
    if(raw.pos||weighted.pos||raw.pending||weighted.pending)
      return finished?'Unsettled at close · comparison withheld':'Compare once both books are flat';
    if(finished&&(!raw.ended||!weighted.ended))return 'Awaiting both closing records';
    if(!finite(a.net)||!finite(b.net)||!sameSettings(raw,weighted))return 'Account settings unverified';
    if(![raw,weighted].every(x=>[x.closed,x.wins,x.losses].every(v=>count(v)!=='—')&&
      x.wins+x.losses<=x.closed&&finite(x.fees)&&x.fees>=0&&
      (x.closed>0||x.cash===x.start&&x.fees===0)))return 'Totals unverified';
    if(!raw.closed&&!weighted.closed)return 'No closed trades';
    return 'Booked · weighted minus raw '+cash(Math.round((b.net-a.net)*100)/100);
  }
  function forwardPanel(x,now,ended){
    const o=x?.forward;
    const valid=o&&o.day===x.day&&o.at<=now&&!o.disabled&&(o.at===x.at||o.ended);
    const showRow=(i,value,detail)=>{text(ui.panels[i].value,value);text(ui.panels[i].detail,detail);};
    if(!valid){
      showRow(0,o?.disabled?'Evidence unavailable':'Waiting for observer','Independent diagnostics only');
      showRow(1,'—','Needs a new all-in ask after a signal');
      showRow(2,'—','No verified marks');
      return;
    }
    const ago=now-o.at,tag=o.ended?'Session ended':ended?'Close unverified':ago>5?'Last update '+time(o.at):o.status;
    const q=o.last,m=q?.model,pattern={breakout:'Range break',rotation:'Range turn',covering:'Possible covering'};
    const limited=o.interruptions||o.partial;
    const coverage=[o.marked,o.marked180,o.missing,o.quoted].every(n=>Number.isSafeInteger(n)&&n>=0);
    const observed=o.marked+o.marked180,scheduled=2*o.quoted;
    const health=coverage&&scheduled>=observed+o.missing?
      observed+'/'+scheduled+' bids measured · '+(scheduled-observed-o.missing)+' pending'+
        (o.gapMarks?' · '+count(o.gapMarks)+' across futures pauses':''):'';
    showRow(0,count(o.opportunities)+' signals · '+count(o.quoted)+' priced',
      [tag,ago<=5&&!ended&&!o.ended?o.oi:'',limited?'Partial session':'',o.priorMissing?'Since restart':'',
        health].filter(Boolean).join(' · '));
    showRow(1,q?[time(q.signal),pattern[q.pattern],leg(q)].join(' · '):o.opportunities?'Last forecast unavailable':'No candidate yet',
      !q?'Tests later quotes after costs':q.miss||(!m?(ago>5||ended||o.ended?'Ask unverified':'Waiting for a later ask'):
        [cash(q.entry,false)+' × '+q.qty,m.why||'Median '+cash(m.expected)+' · IV unchanged '+cash(m.stable),
          finite(m.need)?'Needs '+points.format(m.need)+' futures pts at flat IV':'',q.why].filter(Boolean).join(' · ')));
    showRow(2,o.marked?count(o.positive)+' of '+count(o.marked)+' positive at 60s':'No 60s marks yet',
      (o.marked180?count(o.positive180)+' of '+count(o.marked180)+' positive at 180s · ':'')+
      count(o.missed)+' unfilled · '+count(o.missing)+' missing marks · '+count(o.entryPairs)+' delayed, '+count(o.limitPairs)+' limit and '+
      count(o.exitPairs)+' exit comparisons. Observations may overlap. No booked P&L.');
  }
  function studyPanel(x,now,ended){
    const o=x?.studies;
    const write=(i,value,note)=>{text(ui.studies[i].value,value);text(ui.studies[i].detail,note);};
    if(!o||o.disabled||o.day!==x.day||!epoch(o.at)||o.at>now||o.at!==x.at&&!o.ended){
      const tag=o?.disabled?'Observation stopped':'Awaiting observations';
      write(0,tag,'One sample per idle minute inside buying hours.');
      write(1,tag,'A futures reversal needs basket and option confirmation.');
      write(2,tag,'Only a later full-size bid can price an earlier sale.');
      return;
    }
    const stale=now-o.at>5||ended;
    const tag=(o.ended?'Closed · ':stale?'Last seen '+time(o.at)+' · ':'')+
      (o.partial||o.broken?'Partial session · ':'');
    const a=o.entry,c=a?.counts,b=o.exit;
    const states=o.latest?.books?.map(v=>(v.book==='apex_edge'?'Pullback':'Opening range')+' · '+
      v.state+(finite(v.points)?' ('+v.points+' pts)':'')).join(' / ');
    write(0,tag+count(o.minutes)+' idle samples',
      states?o.latest.minute+' · '+states+' · '+count(o.unknown)+' samples incomplete.':'No observed idle minute yet.');
    const why=Object.entries(a?.refused||{}).sort((u,v)=>v[1]-u[1])[0];
    const reason=k=>({staleFutures:'waiting for a fresh futures trade',minute_avwap:'AVWAP not confirmed',
      minute_pairPriority:'original pair using capital',minute_basket:'incomplete stock evidence',
      minute_warmup:'building five minutes',improvement:'basket change too small',breadth:'too few stocks supporting',
      regressedPrint:'out-of-order futures time',avwap:'AVWAP not confirmed'}[k]||
      k.replace(/^minute_/,'').replace(/[A-Z]/g,c=>' '+c.toLowerCase()));
    write(1,tag+(o.trial?'Trial':'Calibration')+' · '+count(c?.signals)+' signals',
      [a?.status,count(c?.breaches)+' breaks, '+count(c?.recoveries)+' recoveries, '+count(c?.filled)+' full buys',
       why?'Most frequent check · '+reason(why[0])+' × '+why[1]:'',
       o.changed?'Study version changed. Previous evidence kept separate.':
         o.trial?'Matched controls · '+count(c?.matched)+(Number.isInteger(o.prior)?
           ' · '+o.prior+'/30 enrolled at last close':''):'Trial waits for a verified 60s and 180s record.'].filter(Boolean).join(' · '));
    write(2,tag+'Triggers '+count(b?.signalled)+' · trades '+count(b?.opened),
      [b?.status,count(b?.matched)+' matched, '+count(b?.unknown)+' unknown',
        b?.segmentedFills?count(b.segmentedFills)+' of those matches followed a gap':'',
        'Comparison only. The original trade keeps its exit.'].filter(Boolean).join(' · '));
  }
  function research(now,ended,level,lab){
    const source=level?.srLevel,m=source?.market,last=m?.last;
    const market=m?.counts&&source.day===local(now).slice(0,10)&&source.at<=now&&!source.disabled;
    text(ui.market,!market?'':[(now-source.at>5&&!source.ended?'Last observation · ':'')+
      count(m.episodes)+' level visits',count(m.counts.touch)+' touches',count(m.counts.rejection)+' rejections',
      count(m.counts.failedBreak)+' failed breaks',last?time(last.at)+' '+last.kind+' at '+points.format(last.level):'',
      m.gaps?m.gaps+' gaps':''].filter(Boolean).join(' · '));
    const x=lab&&lab.day===local(now).slice(0,10)&&epoch(lab.at)&&lab.at<=now&&local(lab.at).slice(0,10)===lab.day?lab:null;
    const beforeOpen=!ended&&time(now)<'09:15:00';
    forwardPanel(x,now,ended);
    studyPanel(x,now,ended);
    const stale=x&&!x.ended&&now-x.at>5;
    const label=x?.disabled?'Observer stopped':x?.ended?'Session ended':ended?'Close unverified':stale?'Stale':x?.awaitingPrice?'Waiting for futures':
      x?.ready?'Watching':'Collecting 3 minutes';
    text(ui.status,!x?(ended?'No closing observation received':beforeOpen?'Before market open · readings start at 09:15 IST':
      'Waiting for this session’s evidence observer'):[
      label+' · '+time(x.at),'Pair '+(x.live?.state||'unknown'),count(x.breaks)+' breaks',
      ...(x.live?.books||[]).map(b=>(b.book==='apex_edge'?'Pullback':b.book==='spot_orb45'?'Opening range':b.book)+' · '+b.state),
      x.interruptions?x.interruptions+' interruptions':'',x.warning].filter(Boolean).join(' · '));
    const c=x?.latest,e=c?.econ;
    text(ui.detail,!x||x.disabled?'':c?['Last break '+time(c.signal)+' · '+leg(c),finite(e?.mid)?
      '1 min net scenarios on starting cash · low '+cash(e.low)+' / middle '+cash(e.mid)+' / high '+cash(e.high):'',
      e?.why||c.confirm?.reason||'Passed the market checks', 'Scenarios only. Fills require later quotes.'].filter(Boolean).join(' · '):
      x.ended||ended?'No recorded break.':stale?'Waiting for a fresh observation.':
      'Watching for a new break of the prior minute’s range. The pair keeps priority.');
    for(const u of ui.stages){
      const a=x?.[u.id],ok=a&&a.ranking===u.id&&a.at===x.at&&!a.disabled&&!x.disabled;
      const n=ok&&finite(a.cash)&&finite(a.start)?a.cash-a.start:null,p=ok&&a.pos;
      text(u.net,finite(n)?cash(n)+' booked':'—');tone(u.net,n);
      text(u.stats,ok?count(a.losses)+' lost · '+count(a.wins)+' won · '+count(a.skipped)+' skipped':'');
      const current=p&&finite(p.net)&&epoch(p.markAt)&&now>=p.markAt&&now-p.markAt<=3&&!ended&&!stale&&!x.ended;
      text(u.why,!ok?a?.warning||(x?.disabled||a?.disabled?'Account stopped':ended||x?.ended?'No verified close':
        !x&&beforeOpen?'':!x?'Waiting for observer':stale?'Last snapshot is stale':'Account missing from this update'):[
        p?(ended||x.ended?'Unresolved ':'Open ')+leg(p)+(current?' '+cash(p.net):''):'',
        p?.liveConflict?'Overlaps pair':'',stale?'Last update':a.why,a.lastSkip&&a.lastSkip!==a.why?'Last skip · '+a.lastSkip:'',
        a.warning].filter(Boolean).join(' · '));
      const last=ok&&a.trades?.[0];
      text(u.trade,p&&current?'Best open '+cash(p.peak)+(p.protection?.at===a.at?' · Protect near '+cash(p.protection.floor):''):
        last?['Last '+leg(last),time(last.t_out),cash(last.net),last.reason,last.liveConflict?'Overlapped pair':''].filter(Boolean).join(' · '):'');
    }
  }
  function render(snapshot,now,ended=false,other=null,interrupted=false,observer=null,level=null,lab=null){
    if(!ui)ui=mount(root.document);
    if(!ui)return;
    for(const u of ui.cards)card(u,level?.[u.field],now,ended);
    if(epoch(now))research(now,ended,level,lab);
    const left=paint(ui.raw,snapshot,now,ended),right=paint(ui.weighted,other,now,ended);
    const stale=!!observer&&!ended&&now-observer.lastAt>5;
    if(!left&&!right&&ui.observer===observer&&ui.interrupted===interrupted&&ui.stale===stale&&ui.end===ended)return;
    ui.stale=stale;ui.end=ended;
    ui.observer=observer;ui.interrupted=interrupted;
    const seen=observer?.rankReadings;
    text(ui.label,'All-in paper books · after charges'+
      (Number.isSafeInteger(seen)&&seen>=0?(seen?' · '+seen.toLocaleString('en-IN')+' eligible readings · last '+time(observer.lastRankAt):
        ended?' · No eligible S/R readings':' · Waiting for eligible S/R readings'):''));
    const flags=[];
    if(stale)flags.push('last observation '+time(observer.lastAt));
    if(epoch(observer?.firstAt)){
      const first=local(observer.firstAt);
      if(first.slice(11,23)>'09:15:05.000')flags.push('late start '+time(observer.firstAt));
      if(ended&&epoch(observer.lastAt)&&/^\d\d:\d\d$/.test(observer.close)&&
          observer.lastAt+2<Date.parse(first.slice(0,10)+'T'+observer.close+':00+05:30')/1000)
        flags.push('early end '+time(observer.lastAt));
    }
    if(ended&&seen===0)flags.push('no eligible readings');
    for(const [n,label] of [[observer?.guardCount,'guard pause'],[observer?.gapCount,'stream break'],
                            [observer?.restarts,'restart'],[observer?.publicationGaps,'publication gap'],
                            [observer?.rejected,'rejected publication']]){
      if(n>0)flags.push(n+' '+label+(n===1?'':'s'));
    }
    if(interrupted&&!flags.length)flags.push('observer gaps');
    const difference=compare(ui.raw,ui.weighted,ended);
    text(ui.comparison,(flags.length&&difference.startsWith('Booked')?'Observed only · ':'')+difference);
    text(ui.coverage,flags.length?'Partial coverage · '+flags.join(' · ')+'. Totals use recorded closes only.':'');
  }
  function card(u,x,now,ended){
    const valid=x?.v===1&&x.book===u.field&&epoch(now)&&epoch(x.at)&&x.at<=now&&
      local(x.at).slice(0,10)===x.day&&local(now).slice(0,10)===x.day;
    const s=valid?x:null, off=!s||!!s.disabled, p=off?null:s.pos, wait=off?null:s.pending, w=off?null:s.watch;
    const finished=!!(ended||s?.ended), stale=!!s&&!finished&&now-s.at>5;
    const live=p&&finite(p.net)&&epoch(p.markAt)&&p.markAt<=s.at&&now-p.markAt<=3&&!stale&&!finished;
    const trades=!off&&Array.isArray(s.trades)?s.trades:[], last=trades[0];
    const sold=last&&!p&&!wait&&!finished&&!stale&&s.at-last.t_out<=60;
    // Flat seconds differ only in their clock. Nothing below is rebuilt for them.
    const sig=!s?'none'+finished:[s.revision,s.disabled,s.warning,stale,finished,live,sold,
      p?p.net+'/'+p.peak+'/'+p.trough:'',w?w.level+w.side+w.strength+w.state:'',p||wait||last||w?'':s.why].join('|');
    if(u.sig===sig)return;
    u.sig=sig;
    const state=!s?'off':s.disabled?'off':stale?'stale':p?'hold':wait?'buy':finished?'off':sold?'sold':w?'watch':'flat';
    mark(u.card,'state',state);
    text(u.badge,!s?(finished?'No record':'Waiting'):s.disabled?'Stopped':stale?'Stale · '+time(s.at):
      finished&&p?'Unresolved '+leg(p):finished&&!s.ended?'Close unverified':
      p?(wait?'Selling ':'Holding ')+leg(p):wait?'Buying '+leg(wait):finished?'Session ended':
      sold?'Sold · '+(last.reason||'—'):w?'Watching '+points.format(w.level)+' '+w.side+(w.state==='broken'?' · broken':''):'Flat');
    tone(u.badge,sold?last.net:null);
    const net=!off&&finite(s.cash)&&finite(s.start)?Math.round((s.cash-s.start)*100)/100:null;
    text(u.booked,off?(s?'Booked —':''):cash(net)||'');tone(u.booked,net);
    text(u.tally,off?'':count(s.wins)+' won – '+count(s.losses)+' lost');
    text(u.open,p?'Open '+(live?cash(p.net):'—'):'');tone(u.open,live?p.net:null);
    text(u.line,off?(s?'':'No matching record for this session'):
      p?['Bought '+cash(p.entry,false)+' · '+time(p.t_in),live&&finite(p.bid)?'Bid '+cash(p.bid,false):'',
        finite(p.peak)?'Best '+cash(p.peak):'',finite(p.trough)?'Worst '+cash(p.trough):'',at(p),
        finite(p.line)?'Out if futures '+(p.rr==='CE'?'under ':'over ')+points.format(p.line):'',
        wait?.reason||''].filter(Boolean).join(' · '):
      wait?[wait.reason,at(wait),'waiting for a full-size ask'].filter(Boolean).join(' · '):
      last?['Last '+leg(last),time(last.t_in)+' → '+time(last.t_out),cash(last.net),last.reason].filter(Boolean).join(' · '):
      w?at(w):(s.why||''));
    text(u.warning,s?.warning||'');show(u.warning,s?.warning);
    u.count=off?0:count(s.closed)==='—'?0:s.closed;
    show(u.more,trades.length);u.more.relabel();
    if(!trades.length&&!u.list.hidden)u.list.hidden=true;
    u.rows.forEach((slot,i)=>{
      const t=trades[i];
      show(slot.row,t);
      if(!t){
        if(slot.prev)slot.cells.forEach(n=>text(n,''));
        slot.prev=null;return;
      }
      if(slot.prev===t||slot.prev&&slot.prev.t_in===t.t_in&&slot.prev.t_out===t.t_out&&slot.prev.net===t.net)return;
      slot.prev=t;
      const entries=[leg(t)+' · '+(t.reason||'—'),time(t.t_in)+' → '+time(t.t_out),
        at(t)+(finite(t.score)?' · score '+score(t.score):'')+(finite(t.quality)?' · '+Math.round(t.quality*100)+'% covered':''),
        cash(t.entry,false)+' → '+cash(t.exit,false)+' · '+count(t.qty)+' units',cash(t.net),
        ['Charges '+cash(t.fees,false),finite(t.peak)?'Best '+cash(t.peak):'',finite(t.trough)?'Worst '+cash(t.trough):'',
          finite(t.fut)?'Futures at signal '+points.format(t.fut):''].filter(Boolean).join(' · ')];
      slot.cells.forEach((cell,j)=>text(cell,entries[j]));tone(slot.cells[4],t.net);
    });
  }
  function paint(u,x,now,ended){
    const valid=x?.v===1&&(u.weighted?x.ranking==='weighted':x.ranking==='raw'||x.ranking===undefined)&&
      epoch(now)&&epoch(x.at)&&x.at<=now&&
      local(x.at).slice(0,10)===x.day&&local(now).slice(0,10)===x.day;
    const s=valid?x:null, p=s?.disabled?null:s?.pos, waiting=s?.disabled?null:s?.pending, a=s?.disabled?null:s?.arm;
    const finished=!!(ended||s?.ended), stale=!!s&&!finished&&now-s.at>5;
    const mark=p&&!s.disabled&&finite(p.net)&&epoch(p.markAt)&&p.markAt<=s.at&&now-p.markAt<=3&&!stale&&!finished;
    if(u.last===s&&u.at===s?.at&&u.stale===stale&&u.finished===finished&&u.mark===!!mark)return;
    u.last=s;u.at=s?.at;u.stale=stale;u.finished=finished;u.mark=!!mark;
    const action=waiting?.action==='sell'?'Exit pending':p?'Holding':waiting?.action==='buy'?'Buy pending':a?'Watching':'Flat';
    const active=p||waiting||a;
    const stage=!s?(finished?'Session ended · unavailable':'Awaiting observer'):
      s.disabled?(s.pos?'Stopped · unresolved':'Stopped'):
      finished?(p?'Session ended · unresolved':'Session ended'):stale?'Stale · last '+action.toLowerCase():action;
    const flagged=!!(stale||s?.disabled||s?.warning||finished&&p);
    if(u.top.dataset.flagged!==String(flagged))u.top.dataset.flagged=String(flagged);
    text(u.state,stage+(active?' · '+leg(active)+' · '+basis(active,u.weighted):''));
    const net=s&&!s.disabled&&finite(s.cash)&&finite(s.start)?Math.round((s.cash-s.start)*100)/100:null;
    u.net=net;
    text(u.booked,s?.disabled?'Booked unavailable':s?'Booked '+cash(net):'');tone(u.booked,net);
    text(u.open,s?.disabled&&s.pos?'Open estimate unavailable':p?(mark?'Open est. '+cash(p.net):'Open estimate unavailable'):s&&!s.disabled?count(s.closed)+' closed':'');
    tone(u.open,mark?p.net:null);
    text(u.asOf,s?time(s.at)+' IST':'');
    text(u.note,s?(stale||finished?'Last update · ':'')+(s.why||waiting?.reason||'Waiting for a new extreme.'):
      'No matching observer snapshot for this session.');
    text(u.warning,s?.warning||'');show(u.warning,s?.warning);
    text(u.stats,s&&!s.disabled?['Start '+cash(s.start,false),'Booked balance '+cash(s.cash,false),
      'Closed fees '+cash(s.fees,false),count(s.closed)+' closed',count(s.wins)+' won',count(s.losses)+' lost',
      count(s.signals)+' signals',count(s.skipped)+' skipped'].join(' · '):'');
    text(u.current,p?[p.expiry,count(p.qty)+' units',provenance(p),'Bought '+time(p.t_in)+' at '+cash(p.entry,false),
      best(p),mark?'Marked '+time(p.markAt):'',
      waiting?'Exit requested '+time(waiting.at)+' · '+(waiting.reason||''):''].filter(Boolean).join(' · '):
      waiting?'Requested '+time(waiting.at)+' · '+(waiting.reason||''):
      a?'Watching since '+time(a.at)+' · '+a.expiry+' · Futures '+(finite(a.fut)?money.format(a.fut):'—'):'');
    const trades=!s?.disabled&&Array.isArray(s?.trades)?s.trades:[];
    text(u.caption,!s||s.disabled?'':trades.length?'Recent closes · newest first · IST':s.closed?'Closed trade detail unavailable':'No trades closed yet');
    u.rows.forEach((slot,i)=>{
      const {row,cells}=slot;
      const t=trades[i];
      show(row,t);
      if(!t){
        if(slot.prev)cells.forEach(n=>text(n,''));
        slot.prev=null;return;
      }
      // Most publications retain exactly the same settled rows.
      const prev=slot.prev;
      if(prev&&prev.points===t.points&&prev.t_in===t.t_in&&prev.t_out===t.t_out&&prev.strike===t.strike&&prev.rr===t.rr&&
        prev.expiry===t.expiry&&prev.score===t.score&&prev.qty===t.qty&&prev.entry===t.entry&&
        prev.exit===t.exit&&prev.net===t.net&&prev.fees===t.fees&&prev.peak===t.peak&&prev.peakAt===t.peakAt&&
        prev.trigger===t.trigger&&prev.quality===t.quality&&prev.confirmation===t.confirmation&&prev.reason===t.reason)return;
      slot.prev=t;
      const entries=[leg(t)+' · '+(t.expiry||'—'),time(t.t_in)+' → '+time(t.t_out),
        basis(t,u.weighted)+' · '+count(t.qty)+' units',cash(t.entry,false)+' → '+cash(t.exit,false),
        'Net '+cash(t.net),[t.reason||'Exit reason unavailable','Fees '+cash(t.fees,false),best(t),provenance(t)].filter(Boolean).join(' · ')];
      cells.forEach((cell,j)=>text(cell,entries[j]));tone(cells[4],t.net);
    });
    return true;
  }
  root.ApexSRPaperView=Object.freeze({render});
})(window);
