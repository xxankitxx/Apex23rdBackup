// Read a completed nightly snapshot. Never subscribe to market updates or run a strategy in this panel.
(function (root) {
  'use strict';
  const views = { summary:'Findings', round:'Challengers', cases:'Trades', scores:'Evidence', shadow:'Shadow 24', next:'Ideas' };
  const tests = { days:'Different on at least 8 days', better:'More days ahead than behind',
    money:'More net profit', without_best:'Ahead without the best day', losing:'No more losing days', profit:'Positive net profit' };
  const months = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
  const num = Number.isFinite;
  const inr = new Intl.NumberFormat('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
  const esc = str => String(str).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
  const txt = (str, alt='—') => typeof str === 'string' && str.trim() ? esc(str) : num(str) ? String(str) : alt;
  const arr = a => Array.isArray(a) ? a : [];
  const objects = a => arr(a).filter(x => x && typeof x === 'object' && !Array.isArray(x));
  const lines = a => arr(a).filter(x => typeof x === 'string' && x.trim());
  const book = s => typeof s==='string' && root.ApexBooks?.short ? root.ApexBooks.short(s) : s;
  const plain = s => typeof s!=='string' ? '' : s
    .replace(/regime: quant veto \(falling knife: domino z ([+\-.\d]+) < ([+\-.\d]+)\)/g,
      'Market filter · directional pressure $1 below $2')
    .replace(/regime: quant veto/g,'Market filter blocked entry')
    .replace(/summit: /g,'Account rule · ')
    .replace(/NIFTY\|OPT\|(\d{4}-\d{2}-\d{2})\|(\d+)\|(PE|CE)\b/g,(_,date,strike,right)=>`${strike} ${right==='PE'?'PUT':'CALL'} · ${day(date)}`)
    .replace(/\b(\d+) (CE|PE)\b/g,(_,strike,right)=>`${strike} ${right==='PE'?'PUT':'CALL'}`)
    .replace(/\b(?:sweep|touch)\/(?:sweep|touch)\b/g,s=>s.split('/').map(x=>x==='sweep'?'depth':'top quote').join(' / '))
    .replace(/\b[a-z]\w*_\w+\b/g,book);
  const validDay = d => typeof d==='string' && /^\d{4}-\d{2}-\d{2}$/.test(d) && num(Date.parse(d)) && new Date(d).toISOString().startsWith(d);
  const day = d => validDay(d) ? `${Number(d.slice(8))} ${months[Number(d.slice(5,7))-1]} ${d.slice(0,4)}` : '—';
  const valid = d => d && d.schema===1 && validDay(d.day) && d.live && typeof d.live==='object' && !Array.isArray(d.live);
  const n = x => Number.isSafeInteger(x) && x>=0 ? x : '—';
  const age = d => validDay(d) ? Math.floor((Date.now()+19800000)/86400000) - Math.floor(Date.parse(d)/86400000) : NaN;
  const count = (x,one,many=one+'s') => `${n(x)} ${x===1?one:many}`;
  const amount = x => num(x) ? '₹'+inr.format(Math.abs(x)) : '—';
  const money = x => !num(x) ? '—' : `<span class="ev-${x>0?'gain':x<0?'loss':'even'}">${x>0?'+':x<0?'−':''}${amount(x)}</span>`;
  const note = x => `<p class="ev-note">${x}</p>`;
  const list = a => `<ul>${lines(a).map(s=>`<li>${esc(plain(s))}</li>`).join('')}</ul>`;
  const disclosure = (heading,html) => `<details><summary>${heading}</summary>${html}</details>`;
  const block = (heading,html) => `<div class="ev-block"><h3>${heading}</h3>${html}</div>`;
  const metric = (label,value,extra) => `<div class="ev-metric"><small>${label}</small><b>${value}</b><span>${extra}</span></div>`;

  // Tables turn into labelled rows on small screens. All user and file content is escaped before interpolation.
  function table(label,heads,rows) {
    return `<table aria-label="${esc(label)}"><thead><tr>${heads.map(s=>`<th scope="col">${esc(s)}</th>`).join('')}</tr></thead><tbody>`+
      rows.map(cells=>`<tr><th scope="row">${cells[0]}</th>${cells.slice(1).map((s,i)=>`<td data-label="${esc(heads[i+1])}">${s}</td>`).join('')}</tr>`).join('')+
      '</tbody></table>';
  }

  function overview(d) {
    const r=d.round||{}, a=d.live, done=n(r.done), target=n(r.sessions);
    const progress = num(done) && num(target) && target>0 ? `<progress value="${Math.min(done,target)}" max="${target}" aria-label="Sessions in this comparison"></progress>` : '';
    const depth = a.trades===0 ? 'No closed trades' : num(a.depth_trades) && num(a.trades) ? a.depth_trades===a.trades ? 'Both sides covered' : 'Some prices estimated' : 'Coverage unknown';
    const body = [
      metric('Paper net after charges',money(a.net_rs),`${n(a.won)} won · ${n(a.lost)} lost`),
      metric('Full depth · both sides',`${n(a.depth_trades)} / ${n(a.trades)}`,depth),
      metric('Largest booked fall',amount(a.drawdown_rs),'Below peak at close · '+amount(a.giveback_rs)),
      metric('Winners of 20%+',n(a.runners),'After charges')
    ].join('');
    // One glance: can the day be trusted, how far the round is, and each session's result as a box.
    const gaps=lines(d.issues).length, trusted=a.valid===true;
    const counted=done===0?'Pre-round':Array.isArray(r.eligible_dates)&&!r.eligible_dates.includes(d.day)?'Excluded':'Counted';
    const badge=`<span class="ev-badge ev-${!trusted?'bad':gaps||counted==='Excluded'?'warn':'ok'}">${!trusted?'Day not reconciled':counted+(gaps?` · ${gaps} to check`:' · clean')}</span>`;
    const old=age(d.day);
    const chip=`<span data-review-age class="ev-badge ev-${old>=2?'warn':'plain'}"${old>=1?'':' hidden'}>${old>=1?'Report is '+count(old,'day')+' old':''}</span>`;
    const est=num(a.depth_trades)&&num(a.trades)&&a.trades>a.depth_trades?`<span class="ev-badge ev-warn">${a.trades-a.depth_trades} of ${a.trades} trades at estimated prices</span>`:'';
    const inRound=objects(d.trend).filter(t=>validDay(t.day)&&validDay(r.from)&&t.day>=r.from);
    const cells=num(target)&&target>0&&target<=60?Array.from({length:target},(_,i)=>{
      const slot=arr(r.scheduled_days)[i], t=slot?inRound.find(x=>x.day===slot):inRound[i];
      const excluded=Array.isArray(r.eligible_dates)&&!r.eligible_dates.includes(slot||t?.day);
      const c=!t&&!slot?'none':excluded||t?.valid!==true||!num(t.net_rs)?'gap':t.net_rs>0?'gain':t.net_rs<0?'loss':'even';
      return `<i class="ev-box ev-box-${c}" title="${c==='none'?'Session '+(i+1):day(slot||t?.day)+(c==='gap'?' · not counted':' · '+(t.net_rs<0?'−':'+')+amount(t.net_rs))}"></i>`;
    }).join(''):'';
    const strip=cells?`<div class="ev-strip" role="img" aria-label="Round sessions: green profit, red loss, grey not counted, empty still to come">${cells}</div>`:'';
    return `<div class="ev-head"><div><h2>Continuous improvement</h2><strong>${day(d.day)} · ${txt(a.name,'Live account')}</strong>
      <div class="ev-badges">${badge}${est}${chip}${lines(d.urgent).length?'<span class="ev-badge ev-bad">Timing alert · see Findings</span>':''}</div></div>
      <div class="ev-round"><b>${txt(r.name,'Comparison')} · ${done} of ${target} sessions</b>${progress}${strip}
      <small>${done===0?'Starts '+day(r.from):r.over===true?'Round closed · your review':`${n(r.eligible_days)} fully recorded · ${n(r.clean_days_needed)} needed · read at the end`}</small></div></div>
      <div class="ev-totals">${body}</div>`;
  }

  function findings(d) {
    const good=lines(d.highlights), gaps=lines(d.issues), week=lines(d.weekly);
    const first = (arr,empty) => arr.length ? list(arr.slice(0,4))+(arr.length>4?disclosure(`Show ${arr.length-4} more`,list(arr.slice(4))):'') : note(empty);
    const trend=objects(d.trend).slice().reverse();
    const days=trend.length?disclosure(`Session record · ${trend.length}`,table('Recent sessions',
      ['Session','Net','Trades','Full depth','20%+','Booked fall'],
      trend.map(t=>[day(t.day),money(t.net_rs),n(t.trades),n(t.depth_trades),n(t.runners),amount(t.drawdown_rs)]))):'';
    return `<div class="ev-insights">${block('What changed',first(good,'No findings recorded.'))}
      ${block('Where evidence is thin',first(gaps,'No issues listed. Coverage still depends on the saved data.'))}</div>`+
      (week.length ? disclosure('Weekly review',list(week)) : '') + days;
  }

  function comparison(d) {
    const r=d.round||{}, rows=objects(r.rows), history=objects(r.history);
    const names=a=>lines(a).map(x=>esc(book(x))).join(' · ');
    const verdict=r.over===true ? (lines(r.confirmed).length ? `Two matching rounds · ${names(r.confirmed)} · review execution` :
      lines(r.passed).length ? `Six tests passed · ${names(r.passed)} · ${rows.some(c=>lines(c.guard_notes).length)?'objections block confirmation for affected books':'needs a matching round'}` : 'No challenger passed · the live account stays') :
      r.done===0 ? `No sessions counted yet · begins ${day(r.from)}` : `Counting · the result is read once, after session ${n(r.sessions)}`;
    const closed=r.over===true;
    const header = `<h3>${verdict}</h3>`+note(closed?'Compared on shared days after charges. Confirmation requires two matching rounds without objections. The adjusted test is a gate and can miss real improvements in short samples. No automatic switch.':
      'Leads, test results and daily differences stay hidden until the round ends, so nobody acts on half a result. Only the count of sessions is shown.')+
      (closed&&num(r.eligible_days)&&r.eligible_days>0?note(`Live account · ${money(r.live_net_rs)} · ${count(r.live_losing_days,'losing day')}`):'')+
      (lines(r.issues).length?disclosure(`Excluded live sessions · ${lines(r.issues).length}`,list(r.issues)):'');
    const html=rows.map(c=>{
      const ready = closed&&num(c.days)&&c.days>0;
      const missing=num(c.missing_days)&&c.missing_days>0;
      const name=txt(c.name,txt(root.ApexBooks?.name?.(c.account)||c.account));
      const description=root.ApexBooks?.what?.(c.account);
      const diff=ready?money(c.ahead_rs):'—';
      const status=ready?txt(c.status,'Awaiting review'):r.done===0?'Waiting for the first session':closed?'No matched days':`Counting · ${n(c.days)} sessions recorded`;
      const evidence=`<div class="ev-breakdown">${[
        metric('Matched net',money(c.net_rs),`${count(c.days,'shared day')} · ${n(c.losing_days)} losing`),
        metric('Lead without best day',money(c.ahead_without_best_rs),'Best relative day removed'),
        metric('Full depth',`${n(c.depth_trades)} / ${n(c.trades)}`,`${count(c.runners,'winner')} of 20%+`),
        metric('Largest booked fall',amount(c.drawdown_rs),'Within a session')
      ].join('')}</div>`;
      const hints=Object.keys(tests).concat(Object.keys(c.tests||{}).filter(k=>!Object.hasOwn(tests,k)));
      const checks=hints.map(k=>{
        const result=ready && typeof c.tests?.[k]==='boolean' ? (c.tests[k]?'Yes':'No'):'—';
        return `<li><b>${result}</b> ${Object.hasOwn(tests,k)?tests[k]:esc(k.replaceAll('_',' '))}</li>`;
      }).join('');
      const daily=objects(c.daily);
      const byDay=closed&&daily.length ? disclosure(`Day by day · ${daily.length} compared`,table('Shared daily results',
        ['Session','Live net','Challenger net','Difference'],daily.map(x=>[day(x.day),money(x.live_rs),money(x.net_rs),money(x.delta_rs)]))):'';
      const risk=num(c.matched_live_runners)?note(`Live winners of 20%+ · ${n(c.matched_live_runners)}. Missed or below 20% · ${n(c.lost_runners)}. ${count(c.displaced,'live entry','live entries')} had no exact match. Top-quote estimates · ${n(c.touch_legs)} buys and sales.`):'';
      const stress=num(c.stressed_ahead_rs)?note(`If estimated legs on both accounts cost more · ${objects(c.stress_table).map(s=>txt(s.bps)+' bp '+money(s.ahead_rs)).join(' · ')||'25 bp '+money(c.stressed_ahead_rs)} relative to live.${num(c.estimated_pct)?` ${c.estimated_pct}% of this account's buys and sales were estimates.`:''}${num(c.matched_live_estimated_pct)?` Live · ${c.matched_live_estimated_pct}%.`:''} Worst-day tolerance · ${amount(c.worst_tolerance_rs)}. Sensitivity only. The 25 bp test gates confirmation.`):'';
      const luck=(num(c.sign_flip_pct)&&num(c.adjusted_pct)?note(`One-sided sign-flip test · ${c.sign_flip_pct}% raw · ${c.adjusted_pct}% adjusted across challengers. Assumes independent days with symmetric differences under equal performance.`):'')+
        (c.execution_unverified?note(`Execution unverified · ${n(c.depth_days)} days without estimated fills on either side · difference ${money(c.depth_ahead_rs)}.`):'')+
        (lines(c.guard_notes).length?list(c.guard_notes):'');
      const summary=`<span class="ev-contender"><strong>${name}</strong><span>${status}${missing?' · '+n(c.missing_days)+' missing':''}</span>
         <b>${diff} vs live</b>${ready?`<span>${n(c.better)} ahead · ${n(c.same)} tied · ${n(c.worse)} behind</span>`:''}</span>`;
      return disclosure(summary,(description?note(esc(description)):'')+(ready?evidence+risk+stress+luck:'')+`<ul class="ev-criteria">${checks}</ul>`+(lines(c.issues).length?list(c.issues):'')+byDay);
    }).join('');
    return header+(html||note('Accounts are pending.'))+(history.length?disclosure('Previous rounds',table('Round history',
      ['Round','Start','End','Decision'],history.map(h=>[txt(h.name),day(h.from),day(h.to),txt(h.decision)]))):'');
  }

  function checks(metrics) {
    const parts=[
      ['Missed moves, full-size bids and profit protection',/^(Recorded · |Partial · |Full sessions · 60s forecast)/],
      ['Signal regimes and probability accuracy',/^(Regime at signal|After-cost win probability|Next-session study|Other funded books · signal regimes)| at signal$/],
      ['Prices, costs and account results',/^(Rule result|Costs and missed|Books recorded|Ask at|Depth on|Booked drawdown|Net runners|Single sampled|Sampled intraday)/],
      ['Entry evidence and later bids',/^(Evidence at|While holding|Same option|Matched while|Most frequently|Comparable score)| · while flat$/],
      ['Book records, forecasts and S\/R',/^(Book's past|Pair calibration|5-minute|Forecast Lab|S\/R)/],
      ['Idle periods and refused signals',/^(Already holding|Rule refusal|While the account|While live|Pool signals)/],
      ['Timing and data quality',/^(Engine |Recorded engine|Slow|Gaps between|Readings refused|Reading service|Observed guard|Guard )/],
      ['Books by market condition and other checks',/.*/]
    ];
    const grouped=parts.map(()=>[]);
    for(const m of metrics)grouped[parts.findIndex(([,pattern])=>pattern.test(String(m.label)))].push(m);
    return grouped.map((rows,i)=>!rows.length?'':disclosure(parts[i][0]+' · '+rows.length,
      `<div class="ev-measures">${rows.map(m=>metric(txt(plain(m.label)),txt(m.value),txt(m.note,''))).join('')}</div>`)).join('');
  }
  function body(d,page) {
    if(page==='round')return comparison(d);
    if(page==='cases'){
      const cases=objects(d.cases);
      return cases.length ? note('Each observation stands alone. The same opportunity can appear in several accounts.')+
        cases.map(c=>disclosure(`<span class="ev-case"><small>${txt(c.kind,'Review')}</small><strong>${txt(plain(c.title))}</strong>${num(c.impact_rs)?money(c.impact_rs):''}</span>`,
          note(txt(plain(c.detail),'No detail saved.'))+(c.peer_detail?note(txt(plain(c.peer_detail))):''))).join('') : note('No trade observations were saved for this review.');
    }
    if(page==='scores'){
      const rows=objects(d.scores),all=objects(d.metrics), rolling=all.filter(m=>m.group==='score_history');
      const metrics=all.filter(m=>m.group!=='score_history');
      const mean=v=>txt(v).replace(/^₹([+-])/u,(_,sign)=>sign==='+'?'+₹':'−₹');
      const history=rolling.length?block('Average result by pre-entry reading · up to 20 reviewed sessions',
        note('Grouped by direction before the trigger. Amounts show the eventual paper result after charges. Counts in brackets overlap across rows.')+
        table('Rolling mean net per closed trade',['Reading','For the trade','Against the trade'],rolling.map(m=>[txt(m.name,txt(m.label)),mean(m.for_net),mean(m.against_net)]))):'';
      return (rows.length?table('Evidence by score',['Reading','Sample','Result','Interpretation'],
        rows.map(s=>[txt(s.name),txt(s.sample),txt(s.result),txt(s.note)])):note('No score evidence in this snapshot.'))+
        history+srRanks(d.sr,d.sr_source)+
        (metrics.length?block('Measurement checks',checks(metrics)):'');
    }
    if(page==='shadow'){
      const rows=objects(d.shadow);
      if(rows.some(r=>r.status==='Sealed'))return block('Active round',note('Challenger results are sealed until round close. Other rows show the change against their own original. Absolute amounts and duplicate trade sets are withheld. Do not add these differences.')+
        table('Revised books against originals',['Book','Result','Difference'],rows.map(r=>[txt(book(r.name)),txt(r.status),r.status==='No effect'?'—':money(r.delta_rs)])));
      const outcomes=['Better','Worse','Equal','No effect','Excluded'], quiet=s=>s==='Equal'||s==='No effect';
      rows.sort((a,b)=>Number(quiet(a.status))-Number(quiet(b.status)));
      const counts=outcomes.map(key=>[rows.filter(r=>r.status===key).length,key]).filter(x=>x[0]).map(x=>`${x[0]} ${x[1].toLowerCase()}`).join(' · ');
      const distinct=rows.filter(r=>r.status!=='Excluded'&&typeof r.same_as!=='string').length;
      return (rows.length?`<h3>${counts}</h3>`:'')+note(`${rows.length} of 24 comparisons · ${distinct} different sets of trades. “No effect” means the changed rule altered no trade that day, which says nothing about the rule. Accounts overlap and must not be added.`)+
        (rows.length?table('Revised books against originals',['Book','Result','Difference','Evidence'],rows.map(r=>[txt(book(r.name)),txt(r.status),r.status==='No effect'?'—':money(r.delta_rs),
          (typeof r.same_as==='string'&&r.same_as!==r.name?`Same trades as ${esc(book(r.same_as))}. `:'')+disclosure('Details',note(txt(r.note)))])):note('No comparison records available.'));
    }
    if(page==='next'){
      const rows=objects(d.next);
      return rows.length?note('Ideas waiting to be tested, largest measured cost first. Ideas already tested and closed are kept at the end so they are not proposed twice.')+
        `<div class="ev-plans">${rows.map(c=>block(txt(c.name),`<small>${txt(c.status,'Proposed')}</small><p>${txt(c.why)}</p>`+
        note('Measure · '+txt(c.measure,'Pending')))).join('')}</div>`:note('No ideas listed.');
    }
    return findings(d);
  }

  function render(d,page='summary',open=true){
    if(!valid(d))return note('No valid review available. The latest complete session appears after close.');
    if(!Object.hasOwn(views,page))page='summary';
    const issues=lines(d.issues);
    const notice=issues.length && page!=='summary'?`<button type="button" class="ev-warning" data-view="summary">Review evidence gaps · ${issues.length}</button>`:'';
    const choices=Object.entries(views).map(([id,name])=>`<button type="button" data-view="${id}" aria-pressed="${id===page}" aria-controls="ev-body">${name}</button>`).join('');
    return overview(d)+`<details class="ev-more"${open?' open':''}><summary>Details · findings, challengers, trades, ideas</summary>
      <div class="ev-nav" role="group" aria-label="Review sections">${choices}</div>${notice}
      <div id="ev-body">${body(d,page)}</div></details>`;
  }

  function srRanks(sr,source){
    if(!sr?.high&&!sr?.low)return '';
    const change=(r,h)=>num(r.bid_change_pct?.[h])?txt(r.bid_change_pct[h])+'%':txt(r.followup?.[h]?.replaceAll?.('_',' '),'Unavailable');
    return disclosure('S/R · daily highs and lows · '+txt(source,'Sample'),note('Nifty direction. Ranked on coverage-weighted points and raw scores separately. Times are IST. Later bid moves are per unit and may use different quantities. Earlier records may lack spot and futures.')+
      ['weighted','raw'].map(set=>['high','low'].map(side=>{
        const rows=objects(sr[side]?.[set]), title=(side==='high'?'Highest':'Lowest')+' five · '+set;
        return rows.length?block(title,table(title,['Time','Points / raw','Spot / futures','5 min','15 min'],
          rows.map(r=>[txt(r.time),txt(r.points)+' / '+txt(r.score),txt(r.spot)+' / '+txt(r.fut),change(r,'5m'),change(r,'15m')]))):'';
      }).join('')).join(''));
  }

  function mount(box,fetcher){
    if(!box||typeof fetcher!=='function')return null;
    box.innerHTML='<div class="ev-bar"><span role="status">After-close review · waiting to load</span><button type="button">Refresh</button></div><div class="ev-report"></div>';
    const status=box.querySelector('[role=status]'), button=box.querySelector('button'), report=box.querySelector('.ev-report');
    let current=null, page='summary', fingerprint='', loading=false, stopped=false, visible=true, last=0, timer, observer, ctrl, open=false;
    const draw = () => { report.innerHTML=render(current,page,open); };
    function refreshAge(){
      if(!current||stopped)return;
      const chip=report.querySelector?.('[data-review-age]'), old=age(current.day);
      if(!chip||!num(old))return;
      const text=old>=1?'Report is '+count(old,'day')+' old':'';
      if(chip.textContent===text)return;
      chip.textContent=text;chip.hidden=!text;
      chip.className='ev-badge ev-'+(old>=2?'warn':'plain');
    }
    report.addEventListener('toggle',e=>{ if(e.target.classList?.contains('ev-more')) open=e.target.open; },true);
    async function refresh(){
      if(stopped||loading)return;
      loading=true; last=Date.now(); button.disabled=true;
      status.textContent=current?'Checking for a newer review…':'Loading after-close review…';
      ctrl=typeof AbortController==='function'?new AbortController():null;
      const timeout=setTimeout(()=>ctrl?.abort(),10000);
      try{
        const r=await fetcher('/api/evolution',{cache:'no-store',priority:'low',signal:ctrl?.signal});
        if(stopped)return;
        if(r.status===204){
          status.textContent=current?'Review unavailable · last saved view retained':'Continuous improvement · first review pending after market close';
          return;
        }
        if(!r.ok)throw Error('unavailable');
        const d=await r.json();
        if(stopped)return;
        if(!valid(d))throw Error('invalid data');
        if(current&&d.day<current.day){status.textContent='Older review received · last saved view retained';return;}
        const next=JSON.stringify(d);
        if(next!==fingerprint){
          current=d;draw();fingerprint=next;
        }
        refreshAge();
        status.textContent='After-close review · '+(typeof d.generated==='string'&&d.generated?d.generated:day(d.day))+' · paper accounts only';
      } catch {
        if(!stopped)status.textContent=current?'Refresh failed · last saved view retained':'Continuous improvement · review unavailable. Retry after close.';
      } finally{
        clearTimeout(timeout);loading=false;button.disabled=false;
      }
    }
    function click(event){
      const pick=event.target.closest('button[data-view]'), target=pick?.dataset.view;
      if(!current||!Object.hasOwn(views,target)||page===target)return;
      page=target;draw();
      report.querySelector('.ev-nav [aria-pressed=true]')?.focus({preventScroll:true});
    }
    // Read only on arrival, on explicit refresh, or after market hours while visible.
    function check(){
      refreshAge();
      if(stopped||!visible||root.document?.hidden||loading)return;
      const now=Date.now(), t=(new Date(now+19800000)), minute=t.getUTCHours()*60+t.getUTCMinutes();
      if(!last||((!current||current?.round?.review_pending||current.day<t.toISOString().slice(0,10))&&minute>=945&&now-last>=300000))refresh();
    }
    button.addEventListener('click',refresh); report.addEventListener('click',click);
    if(root.IntersectionObserver){
      visible=false;
      observer=new root.IntersectionObserver(entries=>{visible=entries.some(e=>e.isIntersecting);check();},{rootMargin:'200px'});
      observer.observe(box);
    }
    root.document?.addEventListener('visibilitychange',check);
    timer=setInterval(check,300000);check();
    return {refresh, stop(){stopped=true;ctrl?.abort();clearInterval(timer);observer?.disconnect();
      root.document?.removeEventListener('visibilitychange',check);
      button.removeEventListener('click',refresh);report.removeEventListener('click',click);}};
  }
  root.ApexEvolution={render,mount};
  if(root.document && root.fetch){
    const start=()=>mount(root.document.getElementById('evolution'),root.fetch.bind(root));
    if(root.document.readyState==='loading')root.document.addEventListener('DOMContentLoaded',start,{once:true});else start();
  }
})(typeof window!=='undefined'?window:globalThis);
