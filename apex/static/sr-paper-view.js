// One observer, two paper ledgers. This view only paints verified snapshots.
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
  let ui;
  function mount(doc){
    const host=doc?.getElementById?.('srPaper');
    if(!host)return;
    function child(parent,tag,cls,value){
      const n=doc.createElement(tag);
      if(cls)n.className=cls;
      if(value)n.textContent=value;
      parent.appendChild(n);return n;
    }
    host.textContent='';
    const heading=child(host,'div','sp-head');
    child(heading,'h2','sp-heading','S/R extremes · Shadow');
    const label=child(heading,'span','sp-label','All-in paper books · after charges');
    const comparison=child(heading,'span','sp-compare');
    const pair=child(host,'div','sp-pair');
    const raw=book(false), weighted=book(true);
    const coverage=child(host,'div','sp-coverage');
    return {raw,weighted,comparison,coverage,label};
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
  function render(snapshot,now,ended=false,other=null,interrupted=false,observer=null){
    if(!ui)ui=mount(root.document);
    if(!ui)return;
    const left=paint(ui.raw,snapshot,now,ended),right=paint(ui.weighted,other,now,ended);
    if(!left&&!right&&ui.observer===observer&&ui.interrupted===interrupted)return;
    ui.observer=observer;ui.interrupted=interrupted;
    const seen=observer?.rankReadings;
    text(ui.label,'All-in paper books · after charges'+
      (Number.isSafeInteger(seen)&&seen>=0?(seen?' · '+seen.toLocaleString('en-IN')+' eligible readings · last '+time(observer.lastRankAt):
        ended?' · No eligible S/R readings':' · Waiting for eligible S/R readings'):''));
    const flags=[];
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
