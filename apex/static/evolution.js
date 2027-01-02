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
        table('Revised books against originals',['Book','Result','Difference'],rows.map(r=>[txt(book(r.name)),txt(r.status),r.status==='No effect'||r.status==='Sealed'?'—':money(r.delta_rs)])));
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

  // The prospective account trial has its own release flag. The original challenger
  // round (and days elapsed in either trial) never releases these results.
  const steps={trial:'All-in trial', learning:'Entry & exit', opportunities:'New setups', variants:'Book changes', regimes:'Regimes', decision:'Decision'};
  const accounts={A:'Champion', A0:'Champion mirror', B:'Adaptive exits', C:'New entries', D:'Entries + exits'};
  const purpose={A:'Actual paper fills', A0:'Repeat A at later quotes', B:'Protect gains when momentum fades',
    C:'Change which trades qualify', D:'Test entry and exit changes together'};
  const ids=Object.keys(accounts);
  const candidates=['B','C','D'];
  const sources={apex_edge:'Pullback',spot_orb45:'Opening range',srPaper:'S/R · raw score',srPaperWeighted:'S/R · coverage-weighted',
    srLevel:'Buy at the level',srAgree:'Level and score agree',srTrap:'Failed break',labExpansion:'Premium after costs',
    labContinuation:'Trend confirmation',labProtection:'Protect gains earlier'};
  const readable=s=>typeof s==='string'?s.replace(/\b\w+\b/g,k=>Object.hasOwn(sources,k)?sources[k]:k):s;
  const released=a=>a.released===true;
  const dateLabel=x=>validDay(x)?day(x):txt(x,'Pending');
  const nextClose='Waiting for the first after-close analysis. The champion keeps its current rules.';

  const reasons={up:'Rising',down:'Falling',range:'Two-way',quiet:'Quiet',unknown:'Inputs incomplete',
    quote:'No current quote',sourceQuote:'Missing source quote',optionQuote:'Missing option quote',
    spot:'Missing spot',token:'Different contract',flow:'Flow failed',spread:'Spread above 2%',
    baseline:'No baseline',noSetup:'No setup',cooldown:'Repeat signal',duplicate:'Duplicate signal',
    lowerRank:'Higher-ranked strike',conflict:'Opposite directions',veto:'Research veto',
    invalid:'Invalid event',capacity:'Path limit',missingBook:'Missing book',breaks:'Feed breaks',
    failures:'Invalid observations',extendedCapacity:'Extended path limit'};
  function counts(map){
    if(!map||typeof map!=='object'||Array.isArray(map))return 'Pending';
    return Object.entries(map).map(([k,v])=>txt(Object.hasOwn(reasons,k)?reasons[k]:k.replace(/([a-z])([A-Z])/g,'$1 $2'))+' · '+n(v)).join('  /  ')||'None recorded';
  }
  function slotCoverage(slots){
    const rows=[];
    for(const side of ['CE','PE'])for(const [key,label] of [['0','ATM'],['1','1 ITM'],['2','2 ITM'],['-1','1 OTM']]){
      const slot=slots?.[side+'/'+key];
      if(slot)rows.push([side+' · '+label,n(slot.samples),n(slot.misses)]);
    }
    return rows.length?table('Strike coverage',['Spot reference','Quotes available','Missing or rejected'],rows):'';
  }
  function observations(c){
    if(!c)return '';
    const e=c.external||{};
    return disclosure('Observation quality · '+n(e.accepted)+' of '+n(e.seen)+' external signals accepted',
      note('<b>External refusals</b> · '+counts(e.refused))+
      note('<b>All refusal checks</b> · '+counts(c.refusals))+
      note('<b>Market readings</b> · '+counts(c.regimes))+
      slotCoverage(c.bySlot)+
      note('<b>Recording limits</b> · '+counts(Object.fromEntries(['breaks','missingBook','capacity','extendedCapacity','failures'].map(k=>[k,c[k]]))))+
      note('These are checks in the reviewed session. One idea can fail several checks. Do not add the counts to estimate missed trades.'));
  }
  function splitBooks(rows){
    return [rows.filter(r=>Object.hasOwn(sources,r.book)),rows.filter(r=>!Object.hasOwn(sources,r.book))];
  }

  function coverage(label,done,total,detail){
    const known=num(n(done))&&num(n(total))&&done<=total;
    const track=known&&total>0?`<progress aria-label="${label}" value="${done}" max="${total}"></progress>`:'';
    return `<div class="ev-coverage"><span>${label}</span><strong>${known?n(done)+' / '+n(total):'Pending'}</strong>${track}<small>${detail}</small></div>`;
  }

  function depthDates(a){
    const closed=released(a);
    const rows=candidates.flatMap(id=>{
      const p=a.books?.[id]?.depthProgress;
      if(!p||!num(n(p.required))||!p.required)return [];
      const cell=ref=>{
        const s=p[ref];
        if(!num(n(s?.dates))||!num(n(a.days))||s.dates>a.days)return 'Pending';
        const actual=s.dates+' of '+p.required;
        if(closed)return actual;
        return actual+(num(s.projected)&&s.projected>=0&&s.projected<=a.required
          ?' · projected '+s.projected.toFixed(1):' · projection pending');
      };
      return [[id+' · '+accounts[id],cell('A'),cell('A0')]];
    });
    const why='A date counts once per comparison when the result differs using full order-book depth, in either direction.';
    const pace=' Projection uses all completed scheduled dates, including missed dates, to estimate the final count at this pace. It does not predict profit.';
    return rows.length?block('Full-depth dates',table('Full-depth dates by reference',
      ['Candidate','Against A','Against A0'],rows)+note(why+(closed?'':pace))):'';
  }

  function trial(a){
    const rows=objects(a.rows);
    const cards=ids.map(id=>{
      const r=rows.find(x=>x.id===id)||{};
      const detail=['Results sealed until the block closes','Closed block'].includes(r.detail)?purpose[id]:r.detail;
      return `<li><div><b>${id}</b><strong>${txt(r.name,accounts[id])}</strong></div>
        <small>${txt(r.status,'Pending')}${num(n(r.days))?' · '+count(r.days,'day'):''}</small>
        ${detail?'<span>'+txt(detail)+'</span>':''}</li>`;
    }).join('');
    const seal=released(a)?'Comparison closed · see Decision for results and evidence gaps.':rows.length?'Results sealed · only coverage is shown until the comparison closes.':'Waiting for account records.';
    const state=[validDay(a.day)&&day(a.day),a.phase&&txt(a.phase),a.status&&txt(a.status),
      candidates.includes(a.testing)&&'Testing '+a.testing+' for confirmation',a.comparable===false&&'Latest session incomplete'].filter(Boolean);
    return `<div class="ev-guide"><h3>Four all-in accounts and one mirror</h3><strong>${seal}</strong></div>${state.length?note(state.join(' · ')):''}
      <ul class="ev-accounts">${cards}</ul>`+note('A0 checks the effect of the observer’s delay. B, C and D must beat both A and A0 after charges. Each uses its own full balance. Never add their profits.')+depthDates(a);
  }

  function outcome(a){
    const results=ids.filter(id=>a.books?.[id]?.totals).map(id=>[id,a.books[id].totals]);
    if(!results.length)return note('Released totals are unavailable.');
    const p=x=>num(x)&&x>=0&&x<=1?(x>0&&x<.0001?'&lt;0.01%':(100*x).toFixed(2)+'%'):'—';
    const displacement=results.filter(([id])=>candidates.includes(id));
    const impact=displacement.length?block('Champion entries missed while occupied',
      table('Released displacement',['Against A','Orders missed','Winners missed','Net forgone','Runner money in A','Retained on same entries'],
        displacement.map(([id,t])=>[id+' · '+accounts[id],n(t.displacedSources),n(t.displacedWinners),
          num(t.displacedCost)?(t.displacedCost<0?'Loss avoided ':'')+amount(t.displacedCost):'—',
          money(t.runnerBaseline),money(t.runnerRetained)]))+
      note('A held position or pending order prevented the purchase. Net forgone is what the champion booked on those entries after charges. Runner money covers every matched champion runner. These figures overlap and are already in the comparison.')):'';
    const detail=candidates.map(id=>{
      const row=a.books?.[id]||{}, t=row.totals, issues=lines(row.issues);
      const refs=[['A',t],['A0',row.mirror]].filter(([,r])=>r);
      const changes=refs.filter(([,r])=>r.changes);
      return disclosure(id+' · '+accounts[id]+' · '+txt(row.status,'Pending'),
        (issues.length?list(issues):'')+(t?note('Missed purchases · '+n(t.missed)+' · displaced purchases · '+n(t.displaced)+
          ' · late sales · '+n(t.delayedSales)+' · interruptions · '+n(t.interruptions)+' · malformed readings · '+n(t.malformed)):'')+
        (refs.length?table('Released displacement detail '+id,['Against','Profit forgone','Loss avoided','Runner baseline','Runner retained'],
          refs.map(([k,r])=>[k,amount(r.displacedProfit),amount(r.displacedLoss),money(r.runnerBaseline),money(r.runnerRetained)])):'')+
        (changes.length?table('Sources of change '+id,['Against','Extra entries','Skipped originals','Protected trades','Other shared trades','Total change'],
          changes.map(([k,r])=>[k,money(r.changes.extra),money(r.changes.omitted),money(r.changes.protected),
            money(r.changes.other),money(r.delta)]))+
          note('Each column includes charges. Skipping a winner counts against the result. Shared trades include differences in fills and available cash. '+
            n(changes[0][1].changes.protectedSales)+' protected pair sales. '+n(changes[0][1].changes.reversed)+
            ' shared pair trades turned an observed gain into a loss.'):'')+
        (refs.length?table('Released comparison '+id,['Against','Change','Without best day','Stressed lead','Full-depth lead','Adjusted p'],
          refs.map(([k,r])=>[k,money(r.delta),money(r.withoutBest),money(r.stressed),money(r.depthDelta),p(r.adjustedP)]))+
          table('Released evidence '+id,['Against','Full depth','Top quote only','Excluded','Depth without best day','Depth adjusted p'],
            refs.map(([k,r])=>[k,...[['depthTrades','depthDelta'],['estimatedTrades','touchDelta'],['excludedTrades','excludedDelta']].map(([size,value])=>n(r[size])+' · '+money(r[value])),
              money(r.depthWithoutBest),p(r.depthAdjustedP)]))+
          note('Counts are source comparisons including extra entries. Full depth, top quote and excluded changes sum to the total. Excluded trades stay in the account and risk checks.')+
          refs.map(([k,r])=>note('Exclusions vs '+k+' · '+counts(r.exclusionReasons))).join('')+
          table('Released safety checks '+id,['Against','Ahead / behind','Different days','Full-depth differences','Runners cut','New losses'],
            refs.map(([k,r])=>[k,n(r.better)+' / '+n(r.worse),n(r.different),n(r.depthDifferent),n(r.cutRunners),n(r.newLoss)])):''));
    }).join('');
    const a0=a.books?.A0?.totals||{}, official=a.books?.A?.totals||{};
    return impact+note('Each change uses the same dates as the named reference. Totals with different day counts cannot be compared directly.')+
      table('Released all-in account results',['Account','Days','Net after charges','Change vs A','Change vs A0','Charges','Trades'],
      results.map(([id,t])=>[id+' · '+accounts[id],n(a.books[id].days),money(t.net),id==='A'?'Reference':money(t.delta),
        id==='A0'?'Reference':money(a.books[id].mirror?.delta),amount(t.fees),n(t.trades)]))+
      table('Released risk checks',['Account','Losing trades','Losing days','Worst day','Booked fall','Runners'],
        results.map(([id,t])=>[id,n(t.lost),n(t.losingDays),money(t.worstDay),amount(t.drawdown),n(t.runners)]))+
      table('Released costs of losses',['Account','Money lost','Loss rate','Net from runners'],
        results.map(([id,t])=>[id,amount(t.lossMoney),n(t.trades)>=12?p(t.lossRate):'Pending',money(t.runnerNet)]))+
      note('Booked fall measures the largest drop in closed cash within one day. Runners earned at least 20% after charges. Loss rates need 12 trades.')+
      note('Champion fills · '+n(official.depthTrades)+' full depth · '+n(official.estimatedTrades)+' top quote. Mirror · '+n(a0.missing)+' missing.')+detail+
      note('The checks remove the strongest relative day, stress turnover costs and isolate full-depth differences. Adjusted p accounts for multiple comparisons. It does not predict the chance of a profit.');
  }

  function decision(a){
    const show=released(a), watch=objects(a.watch);
    const pick=show&&candidates.includes(a.recommendation)?a.recommendation:null;
    const nominee=show&&candidates.includes(a.nomination)?a.nomination:null;
    const heading=pick?'Review '+pick+' · '+accounts[pick]:nominee?'Confirm '+nominee+' in a new trial':show?'No change recommended':objects(a.rows).length?'Results sealed':'Decision pending';
    const follow=watch.length?table('Follow-up after adoption',['Book','Status','Sessions','Reason'],
      watch.map(x=>[txt(book(x.book)),txt(x.status),n(x.sessions),txt(x.reason)])):'';
    const testing=candidates.includes(a.testing)?'Only '+a.testing+' can qualify in this confirmation trial. ':'';
    return `<div class="ev-insights">${block(heading,note(show?txt(a.decision,'Decision pending.'):testing+'The trial needs 15 clean dates and 8 days with different results. A qualifying account must repeat the result in a fresh trial.'))}
      ${block('Follow-up',note(txt(a.followup,'Waiting for the next comparison.')))}</div>`+
      (show?outcome(a):'')+follow+note('A recommendation requires owner review. This dashboard cannot switch the champion.');
  }

  function learning(l,generated){
    const rows=objects(l.forecasts);
    const questions=[],targets=[];
    for(const r of rows){
      const hit=typeof r.label==='string'&&r.label.match(/^Reached ([+\-]\d+%) net$/);
      if(hit)targets.push({r,threshold:hit[1]});
      else questions.push(r);
    }
    const lead=r=>typeof r.label==='string'&&r.label.endsWith(' · lead entries');
    questions.sort((a,b)=>Number(lead(b))-Number(lead(a)));
    const thin=r=>!num(n(r.n))||r.n<12;
    const estimate=r=>thin(r)&&String(r.value).includes('%')?'Pending':txt(r.value,'Pending').replace(/^₹([+-])/u,(_,s)=>s==='+'?'+₹':'−₹');
    const evidence=r=>thin(r)&&String(r.detail).includes('%')?'At least 12 cases needed.':txt(r.detail,'');
    const grid=questions.length?table('Entry, exit and calibration evidence',['Question','Cases','Estimate','Evidence and uncertainty'],
      questions.map(r=>[txt(readable(r.label)),n(r.n),estimate(r),evidence(r)])):'';
    // These thresholds overlap. A +20% path can also have reached +10% and +5%.
    const plot=targets.length?block('How far did the premium move after charges?',
      note('Observed frequencies only. One case can reach several thresholds. '+[...new Set(targets.map(x=>evidence(x.r)))].join(' '))+
      '<ul class="ev-targets">'+targets.map(({r,threshold})=>{
        const pct=typeof r.value==='string'&&/^\d+(\.\d+)?%$/.test(r.value)?parseFloat(r.value):NaN;
        const known=num(pct)&&pct<=100&&!thin(r);
        const progress=known?`<progress aria-label="Reached ${threshold} net" value="${pct}" max="100"></progress>`:'';
        return `<li data-move="${threshold[0]==='+'?'up':'down'}"><span>${threshold}</span><strong>${known?txt(r.value):'Pending'}</strong>${progress}<small>${count(r.n,'case')}</small></li>`;
      }).join('')+'</ul>'):'';
    return block((generated?'Invented example · ':'')+'Observed outcomes and forecast checks · '+dateLabel(l.asOf),
      note('A later bid values the full holding after charges. Missing prices stay unresolved. Samples overlap. Percentages need at least 12 cases. These estimates do not change champion orders.')+
      (rows.length?grid+plot:note('No measured forecasts yet.')));
  }

  function stepBody(x,step,round){
    const a=x.accounts||{}, l=x.learning||{};
    if(step==='trial')return trial(a);
    if(step==='decision')return decision(a);
    if(step==='learning')return learning(l,x.generated===true);
    let rows=objects(x[step]);
    if(step==='variants'){
      // A prospective trial and the older challenger round can close on
      // different dates. Respect both seals, even with a mixed report.
      const legacy=round?.over===true?new Set():new Set(objects(round?.rows).map(r=>r.account).filter(Boolean));
      rows=rows.map(r=>!released(a)||legacy.has(r.book)?
        {...r,status:'Sealed',reason:'Review after the comparison closes.'}:r);
      const [primary,other]=splitBooks(rows);
      // Stable ties retain registration order. Review urgency never implies a profit ranking.
      const priority={'Failed · rotate':1,'No effect · rotate':1,'Rework needed':1,'Incomplete · retry':1,
        'Owner review':2,'Registered for confirmation':2,'Review independently':2};
      const rank=r=>Object.hasOwn(priority,r.status)?priority[r.status]:3;
      const grid=(label,entries)=>table(label,['Book','Rule under test','State','Why'],
        entries.sort((a,b)=>rank(a)-rank(b)).map(r=>[txt(readable(book(r.book))),txt(r.name),txt(r.status),txt(r.reason)+(round?.over&&released(a)&&r.profile?' '+txt(r.profile):'')]));
      return block('Entry and exit trials · '+primary.length,
        note('Rework comes first, then independent checks and tests still collecting evidence. Each rule is compared with its own original. The active champion keeps its rules.')+
        (primary.length?grid('Entry and exit changes',primary):'')+
        (other.length?disclosure('Existing shadow comparisons · '+other.length,grid('Shadow comparisons',other)):'')+
        (!rows.length?note('No changes proposed yet.'):''));
    }
    const regimes=step==='regimes';
    const title=regimes?'Performance by market condition':'Potential entries while the champion is flat';
    function evidence(r){
      // Older reviews supply a count in the description only.
      const m=typeof r.detail==='string'&&r.detail.match(/^(\d+)\/(\d+) priced at 180s\./);
      const size=num(n(r.n))?r.n:m?Number(m[1]):null;
      if(String(r.detail).includes('%')&&!(size>=12))return (m?txt(m[0])+' ':'')+'At least 12 priced cases needed.';
      return txt(r.detail);
    }
    return block(title,note((regimes?'Compare similar market conditions. A thin sample can depend heavily on the broader group.':'A setup can overlap several others. Counts describe potential entries. Only funded accounts record trades.')+
      ' Research bands measure uncertainty in the estimated mean. Individual results can fall outside them.')+
      (rows.length?table(title,[regimes?'Condition':'Setup','State','Evidence'],rows.map(r=>[txt(r.name),txt(r.status),evidence(r)])):note('Waiting for enough observations.')));
  }

  function automation(d,step){
    if(!Object.hasOwn(steps,step))step='trial';
    const x=d?.automation||{}, a=x.accounts||{}, l=x.learning||{};
    const blockers=[...new Set([...lines(x.blockers),...lines(a.issues)])];
    if(validDay(x.day)&&validDay(d.day)&&x.day!==d.day)blockers.unshift('The analysis and daily paper report cover different dates.');
    if(validDay(a.day)&&validDay(x.day)&&a.day!==x.day)blockers.unshift('The account review and learning analysis cover different dates.');
    const openIssues=blockers.length?`<div class="ev-bottleneck">${disclosure(count(blockers.length,'issue')+' to review',list(blockers))}</div>`:'';
    const [primary,other]=splitBooks(objects(x.variants));
    const suffix={opportunities:objects(x.opportunities).length||'',variants:primary.length||other.length?count(primary.length,'trial')+' · '+other.length+' older':''};
    const buttons=Object.entries(steps).map(([id,name])=>`<button type="button" data-step="${id}" aria-current="${id===step}" aria-controls="ev-step">${name}${suffix[id]?' · '+suffix[id]:''}</button>`).join('');
    const known=[a.days,a.clean,a.required].every(k=>num(n(k)))&&a.required>0&&a.clean<=a.days&&a.days<=a.required;
    const running=known&&a.days>0;
    const show=released(a);
    const status=a.canPass===true?(show?'Qualified':'Can still qualify on coverage'):a.canPass===false?(show?'Did not qualify':'Cannot qualify'):'Eligibility pending';
    const dayCount=running?'Day '+a.days+' of '+a.required+' · '+a.clean+' counted · '+(a.days-a.clean)+' missed':'';
    const counted=a.counted===true?'Counted':a.counted===false?'Did not count':'Count pending';
    const label=running?dayCount+' · '+status:txt(x.status,'Awaiting analysis');
    const first=lines(a.issues).find(s=>/^(A0?|session) · /.test(s))||blockers[0];
    const mismatch=validDay(a.day)&&validDay(x.day)&&a.day!==x.day;
    const why=a.counted===true?'Champion and mirror ledgers reconciled.'+(a.comparable===false?' Other evidence is incomplete.':''):
      first?txt(first):a.counted===false?'A verified champion and mirror pair was unavailable.':'Waiting for the account review.';
    const next=txt(x.next,d&&!d.automation?'This report has no Evolution analysis. Check the next completed review after close.':nextClose);
    const detail=known?count(a.clean,'comparable day')+' · 15 needed':'Comparable days pending';
    const unknown=num(n(l.unknown))?n(l.unknown)+' unresolved · full-size value at 180s':'Coverage pending';
    const prior=x.recovered&&released(x.recovered)&&validDay(x.recovered.day)?note('Recovered block ending '+day(x.recovered.day)+'. '+txt(x.recovered.decision,'Review pending.')):'';
    return `<div class="ev-auto" role="region" aria-label="Evolution">
      <div class="ev-lead">
        <div><small>${x.generated===true?'Invented example · ':''}Evolution · ${dateLabel(mismatch?a.day:x.day)}</small>
          <h3>${label}</h3>
          <p>${running?'<strong>'+counted+'</strong> '+(show?'Results released · see Decision.':'Results sealed until the comparison closes.'):next}</p></div>
        ${coverage('Cases with a price',l.priced,l.eligible,unknown)}
        ${coverage('Scheduled days elapsed',a.days,a.required,detail)}
      </div>
      ${running?`<div class="ev-checks">
        <div><strong>Did the session count?</strong><span>${counted} · ${dateLabel(a.day)}</span>
          <small>${count(a.interruptions,'interruption')} · ${count(a.excludedSources,'excluded source')}</small></div>
        <div><strong>${a.counted===false?'Why it missed':'Evidence check'}</strong><span>${why}</span>
          <small>${txt(x.status,'Awaiting analysis')}</small></div>
        <div><strong>What happens next</strong><span>${next}</span></div>
      </div>`:''}
      ${prior}${openIssues}${observations(x.coverage)}
      <div class="ev-steps" role="group" aria-label="Evolution views">${buttons}</div>
      <div id="ev-step">${stepBody(x,step,d?.round)}</div>
    </div>`;
  }

  function render(d,page='summary',open=true,step='trial'){
    if(!valid(d))return note('No valid review available. The latest complete session appears after close.');
    if(!Object.hasOwn(views,page))page='summary';
    const issues=lines(d.issues);
    const notice=issues.length && page!=='summary'?`<button type="button" class="ev-warning" data-view="summary">Review evidence gaps · ${issues.length}</button>`:'';
    const choices=Object.entries(views).map(([id,name])=>`<button type="button" data-view="${id}" aria-pressed="${id===page}" aria-controls="ev-body">${name}</button>`).join('');
    // Keep the familiar report disclosure within reach below the sticky header.
    // The larger trial panel sits outside that disclosure and is open by default.
    return overview(d)+`<details class="ev-more"${open?' open':''}><summary>Details · findings, challengers, trades, ideas</summary>
      <div class="ev-nav" role="group" aria-label="Review sections">${choices}</div>${notice}
      <div id="ev-body">${body(d,page)}</div></details>`+automation(d,step);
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
    let current=null, page='summary', step='trial', fingerprint='', loading=false, stopped=false, visible=true, last=0, timer, observer, ctrl, open=false;
    const draw = () => { report.innerHTML=render(current,page,open,step); };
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
          if(!current&&!report.innerHTML)report.innerHTML=automation(null,step);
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
        if(!stopped&&!current&&!report.innerHTML)report.innerHTML=automation(null,step);
      } finally{
        clearTimeout(timeout);loading=false;button.disabled=false;
      }
    }
    function click(event){
      const select=event.target.closest('button[data-step]'), next=select?.dataset.step;
      if(Object.hasOwn(steps,next)&&step!==next){
        step=next;
        report.querySelector('button[data-step][aria-current=true]').setAttribute('aria-current','false');
        select.setAttribute('aria-current','true');
        report.querySelector('#ev-step').innerHTML=stepBody(current?.automation||{},step,current?.round);
        return;
      }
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
