// Read the observer's one paper account. Rendering cannot issue an order,
// recompute a signal, or open another account in a second tab.
((root) => {
  'use strict';
  const finite=Number.isFinite, epoch=t=>finite(t)&&t>0&&t<1e11;
  const local=t=>new Date(Math.floor(t*1000)+19800000).toISOString();
  const time=t=>epoch(t)?local(t).slice(11,19):'—';
  const money=new Intl.NumberFormat('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
  const sign=x=>x<0?'−':x>0?'+':'';
  const cash=(v,signed=true)=>finite(v)?(signed?sign(v):v<0?'−':'')+'₹'+money.format(Math.abs(v)):'—';
  const score=v=>finite(v)?sign(v)+Math.abs(v).toFixed(2):'—';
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
    const fold=child(host,'details'),top=child(fold,'summary');
    child(top,'strong','sp-title','S/R extremes · Shadow');
    const state=child(top,'b','sp-state'),booked=child(top,'span','sp-booked'),
      open=child(top,'span','sp-open'),asOf=child(top,'span','sp-asof');
    const note=child(top,'span','sp-note'),warning=child(top,'span','sp-warning');
    const body=child(fold,'div','sp-body'),stats=child(body,'div','sp-stats'),
      current=child(body,'div','sp-current');
    child(body,'p','sp-key','Independent paper experiment · separate from Shadow 24. The observer estimates full-size fills from displayed quotes. Booked results include charges. Open estimates can change before a sale.');
    const caption=child(body,'h4','sp-caption'),list=child(body,'ol','sp-list');
    const rows=Array.from({length:10},()=>{
      const row=child(list,'li');
      const cells=['b','span','span','span','b','span'].map(t=>child(row,t));
      return {row,cells};
    });
    return {top,state,booked,open,asOf,note,warning,stats,current,caption,rows};
  }
  function render(snapshot,now,ended=false){
    if(!ui)ui=mount(root.document);
    if(!ui)return;
    const x=snapshot;
    const valid=x?.v===1&&epoch(now)&&epoch(x.at)&&x.at<=now&&
      local(x.at).slice(0,10)===x.day&&local(now).slice(0,10)===x.day;
    const u=ui, s=valid?x:null, p=s?.disabled?null:s?.pos, waiting=s?.disabled?null:s?.pending, a=s?.disabled?null:s?.arm;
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
    text(u.state,stage+(active?' · '+leg(active)+' · S/R '+score(active.score):''));
    const net=s&&!s.disabled&&finite(s.cash)&&finite(s.start)?Math.round((s.cash-s.start)*100)/100:null;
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
      if(prev&&prev.t_in===t.t_in&&prev.t_out===t.t_out&&prev.strike===t.strike&&prev.rr===t.rr&&
        prev.expiry===t.expiry&&prev.score===t.score&&prev.qty===t.qty&&prev.entry===t.entry&&
        prev.exit===t.exit&&prev.net===t.net&&prev.fees===t.fees&&prev.peak===t.peak&&prev.peakAt===t.peakAt&&
        prev.trigger===t.trigger&&prev.quality===t.quality&&prev.confirmation===t.confirmation&&prev.reason===t.reason)return;
      slot.prev=t;
      const entries=[leg(t)+' · '+(t.expiry||'—'),time(t.t_in)+' → '+time(t.t_out),
        'S/R '+score(t.score)+' · '+count(t.qty)+' units',cash(t.entry,false)+' → '+cash(t.exit,false),
        'Net '+cash(t.net),[t.reason||'Exit reason unavailable','Fees '+cash(t.fees,false),best(t),provenance(t)].filter(Boolean).join(' · ')];
      cells.forEach((cell,j)=>text(cell,entries[j]));tone(cells[4],t.net);
    });
  }
  root.ApexSRPaperView=Object.freeze({render});
})(window);
