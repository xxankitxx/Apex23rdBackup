'use strict';
// Pure panel/transport checks. Optional UI_BROWSER_EVO=1 uses a disposable offline browser, local CSS and test values.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const read = name => fs.readFileSync(path.join(__dirname,'../apex/static',name),'utf8');
const source=read('evolution.js'),style=read('evolution.css'),w={};
new Function('window',source)(w);
const {render,mount}=w.ApexEvolution;
const row={
  account:'conductor_pp',name:'Opening range with Pullback exits',days:5,missing_days:0,better:2,worse:1,same:2,
  net_rs:10553.12,ahead_rs:855.21,ahead_without_best_rs:-3375.6,losing_days:1,trades:19,runners:1,drawdown_rs:40555.3,
  depth_trades:14,status:'Still counting',issues:['One session had incomplete depth.'],
  matched_live_runners:2,lost_runners:1,displaced:3,touch_legs:7,stressed_ahead_rs:-411.52,
  daily:[{day:'2026-12-29',live_rs:3234.57,net_rs:1200,delta_rs:-2034.57}],
  tests:{days:false,better:true,money:true,without_best:false,losing:true,profit:true}
};
const sample={
  schema:1, day:'2026-12-29',generated:'2026-12-29 16:15:00 IST',
  live:{name:'Example pair',net_rs:3234.57,trades:4,won:2,lost:2,depth_trades:1,drawdown_rs:5501.1,runners:1},
  highlights:['The breakout added one winner.','The lead took each of its four eligible signals.','Three other accounts closed after the last lead sale.'],
  issues:['Only one trade had full depth on both sides.','One exit has no score.'],
  round:{name:'Round 1',from:'2026-12-29',done:5,sessions:20,over:false,live_net_rs:9697.91,eligible_days:4,live_losing_days:2,passed:[],
    rows:[row,{...row,account:'conductor_p4',name:'Pair plus two additional entry sources',missing_days:1,status:'Ineligible',days:4}],
    history:[{name:'Previous',from:'2026-11-01',to:'2026-12-22',decision:'Keep current account'}]},
  next:[{name:'S/R extremes',why:'Estimate what happens after fresh highs and lows.',measure:'After-cost outcomes on supported entries',status:'Awaiting data'}],
  metrics:[{label:'Full depth',value:'1 / 4',note:'Whole order covered on entry and exit.'},{label:'Probability',value:'Pending',note:'Compare forecasts with settled outcomes.'}],
  cases:[{kind:'Giveback',title:'A put surrendered its early gain',detail:'The whole order was too large for the best bid.',impact_rs:-3500.12},
    {kind:'Quiet account',title:'A signal in another book',detail:'Only an observation',impact_rs:null}],
  trend:[{day:'2026-12-24',net_rs:3344.5,trades:3,runners:1,depth_trades:2,drawdown_rs:945.1}],
  scores:[{name:'S/R',sample:'3/4',result:'2 for, 1 against',note:'Only readings before the trigger.'}],
  shadow:[{name:'Range reversal',status:'No comparison',delta_rs:null,note:'Missing forecasts.'},{name:'Momentum',status:'Equal',delta_rs:0,note:'All entries matched.'}],
  weekly:['Five sessions covered.']
};

function checks(){
  assert.match(render(sample),/\+₹3,234\.57/);
  assert.match(render(sample),/1 \/ 4/);
  assert.match(render(sample),/5 of 20/);
  assert.match(render(sample),/Weekly review/);
  assert.match(render(sample),/Where evidence is thin/);
  const study=render({...sample,metrics:[
    {label:'Recorded · Adaptive exit',value:'1 better · 1 worse',note:'Separate books'},
    {label:'Partial · Range turns',value:'1/3 later asks'},
    {label:'Full sessions · 60s forecast vs unchanged bid',value:'Waiting'},
    {label:'Regime at signal · live sources',value:'3 groups'},
    {label:'After-cost win probability · earlier days only',value:'Collecting evidence'}
  ]},'scores');
  assert.match(study,/Missed moves, full-size bids and profit protection · 3/);
  assert.match(study,/Signal regimes and probability accuracy · 2/);
  assert.match(study,/1 better · 1 worse/);
  for(const d of [null,{}, {...sample,schema:2},{...sample,day:'2026-02-30'}])assert.match(render(d),/No valid review/);
  const gaps={schema:1,day:'2026-12-29',live:{},round:{done:0,sessions:20,rows:[row]}};
  for(const page of ['summary','round','cases','scores','shadow','next']){
    const s=render(gaps,page);
    assert.doesNotMatch(s,/undefined|NaN|null|₹0\.00/);
    assert.equal((s.match(/aria-pressed="true"/g)||[]).length,1);
  }
  const emptyRound=render(gaps,'round');
  assert.match(emptyRound,/No sessions counted/);
  assert.doesNotMatch(emptyRound,/₹855|Yes<\/b>/);
  // docs/225 M-08: while a round runs, nothing that could be acted on early is shown: no lead, no test result, no daily difference.
  const active=render(sample,'round');
  assert.match(active,/read once, after session 20/);assert.match(active,/1 missing/);
  assert.match(active,/Positive net profit/);assert.match(active,/Previous rounds/);
  assert.doesNotMatch(active,/₹3,375|₹2,034|₹855|₹411|Yes<\/b>|No<\/b>|Day by day|Candidate/);
  const over={...sample.round,over:true,done:20,passed:['Book A'],rows:[{...row,sign_flip_pct:3.125,adjusted_pct:15.625,estimated_pct:36.8,execution_unverified:true,depth_days:2,guard_notes:['Worst loss grew.'],status:'Candidate · review concerns'}]};
  const closed=render({...sample,round:over},'round');
  assert.match(closed,/Six tests passed · Book A · objections block confirmation/);
  assert.match(closed,/−₹3,375\.60/);assert.match(closed,/−₹2,034\.57/);assert.match(closed,/Missed or below 20% · 1/);assert.match(closed,/3 live entries/);
  assert.match(closed,/−₹411\.52/);assert.match(closed,/on both accounts/);assert.match(closed,/25 bp test gates confirmation/);
  assert.match(closed,/3\.125% raw · 15\.625% adjusted/);assert.match(closed,/36\.8% of this account/);
  assert.match(closed,/Execution unverified · 2 days/);assert.match(closed,/Worst loss grew/);
  assert.match(render({...sample,round:{...over,confirmed:['Book A']}},'round'),/Two matching rounds · Book A · review execution/);
  const slots=render({...sample,round:{...sample.round,scheduled_days:['2026-12-29','2026-12-30'],eligible_dates:['2026-12-30']},
      trend:[{day:'2026-12-30',valid:true,net_rs:1}]});
  assert.match(slots,/ev-box-gap" title="29 Dec 2026 · not counted".*ev-box-gain" title="30 Dec 2026/);
  assert.match(render({...sample,live:{...sample.live,valid:true},round:{...sample.round,done:0}}),/Pre-round/);
  assert.match(render({...sample,round:{...over,passed:[]}},'round'),/No challenger passed/);
  // the glance row: trust badge, estimated-price badge, one box per session of the round, a fold for the rest
  const top=render({...sample,live:{...sample.live,valid:true},trend:[{day:'2026-12-24',valid:true,net_rs:5},{day:'2026-12-29',valid:true,net_rs:3234.57},{day:'2026-12-30',valid:true,net_rs:-10},{day:'2026-12-31',valid:false}]});
  assert.match(top,/Counted · 2 to check/);assert.match(top,/3 of 4 trades at estimated prices/);
  assert.equal((top.match(/class="ev-box /g)||[]).length,20);
  assert.equal((top.match(/ev-box-gain/g)||[]).length,1);assert.equal((top.match(/ev-box-loss/g)||[]).length,1);assert.equal((top.match(/ev-box-gap/g)||[]).length,1);
  assert.match(render(sample),/Day not reconciled/);
  assert.match(render({...sample,issues:[],live:{...sample.live,valid:true}}),/Counted · clean/);
  assert.match(render({...sample,day:'2026-01-05'}),/Report is \d+ days old/);
  assert.match(render(sample,'summary',false),/<details class="ev-more"><summary>/);assert.match(render(sample),/<details class="ev-more" open>/);
  // docs/225 M-01: a contract written in words keeps its side
  assert.match(render({...sample,cases:[{kind:'Review',title:'Sold the 25300 PE and the 25250 CE'}]},'cases'),/25300 PUT and the 25250 CALL/);
  assert.match(render(sample,'cases'),/−₹3,500\.12/);
  assert.match(render(sample,'scores'),/2 for, 1 against/);
  const clean=render({...sample,metrics:[{label:'Rule refusal · regime: quant veto (falling knife: domino z -3.15 < -1.50)'}]},'scores');
  assert.match(clean,/Idle periods and refused signals/);assert.match(clean,/directional pressure -3.15 below -1.50/);assert.doesNotMatch(clean,/quant veto/);
  assert.match(render({...sample,metrics:[{group:'score_history',name:'AVWAP',for_net:'₹+2,345.60 (2)',against_net:'₹-5.90 (1)'}]},'scores'),/−₹5\.90 \(1\)/);
  assert.match(render({...sample,cases:[{kind:'Review',title:'NIFTY|OPT|2026-12-29|25400|PE'}]},'cases'),/25400 PUT · 29 Dec 2026/);
  assert.match(render(sample,'next'),/S\/R extremes/);
  const shadow=render(sample,'shadow');
  assert.match(shadow,/Missing forecasts/);assert.equal((shadow.match(/₹0\.00/g)||[]).length,1);
  const quiet=render({...sample,shadow:[{name:'A',status:'No effect',delta_rs:0,note:'4 → 4 trades.'},{name:'B',status:'No effect',delta_rs:0,note:'4 → 4 trades.',same_as:'A'},{name:'C',status:'Worse',delta_rs:-5,note:'x'}]},'shadow');
  assert.match(quiet,/1 worse · 2 no effect/);assert.match(quiet,/2 different sets of trades/);assert.match(quiet,/Same trades as A/);assert.doesNotMatch(quiet,/₹0\.00/);
  const bad='<img src=x onerror=bad()>', dirty=JSON.parse(JSON.stringify(sample).replaceAll(/"[^"]+?"(?=[,\]}])/g,m=>m==='\"2026-12-29\"'?m:JSON.stringify(bad)));
  for(const page of ['summary','round','cases','scores','shadow','next']){
    const html=render({...dirty,schema:1,day:sample.day,live:{name:bad}},page);
    assert.doesNotMatch(html,/<img/);assert.match(html,/&lt;img/);
  }
  assert.ok(style.includes('#evolution'));
}

async function transfer(){
  const node=()=>({addEventListener(){},removeEventListener(){}});
  const button=node(),status=node(),report=node(), box={querySelector:q=>q==='button'?button:q==='[role=status]'?status:report};
  let fetches=0, result, viewport, stopped=false;
  w.IntersectionObserver=class {constructor(fn){viewport=fn} observe(){} disconnect(){stopped=true}};
  const instance=mount(box,(url,opt)=>{
    assert.equal(url,'/api/evolution');assert.equal(opt.cache,'no-store');
    fetches++;return result;
  });
  try{
    assert.equal(fetches,0);
    result={status:204};viewport([{isIntersecting:true}]);await Promise.resolve();
    assert.match(status.textContent,/first review pending/);
    result={ok:true,status:200,json:async()=>sample};
    await Promise.all([instance.refresh(),instance.refresh()]);assert.equal(fetches,2);
    const first=report.innerHTML;assert.match(first,/Example pair/);
    result={ok:false,status:500};await instance.refresh();
    assert.match(status.textContent,/Refresh failed/);assert.equal(report.innerHTML,first);
    result={ok:true,json:async()=>({...sample,day:'2026-12-23',live:{}})};
    await instance.refresh();assert.match(status.textContent,/Older review/);assert.equal(report.innerHTML,first);
    result={status:204};await instance.refresh();assert.equal(report.innerHTML,first);assert.match(status.textContent,/retained/);
    result={ok:true,json:async()=>({...sample,schema:45})};
    await instance.refresh();assert.equal(report.innerHTML,first);assert.equal(button.disabled,false);
  } finally { instance.stop(); }
  assert.ok(stopped);const total=fetches;await instance.refresh();assert.equal(total,fetches);
}

async function browser(){
  assert.ok(process.env.EV_SNAPSHOT,'Browser certification requires an explicit archived EV_SNAPSHOT');
  const {chromium}=require('playwright');
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-extensions','--disable-gpu','--disable-sync','--no-first-run']});
  try{
    const page=await browser.newPage({offline:true,reducedMotion:'reduce'});
    const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.route('**/*',r=>r.abort());
    const css=Array.from(read('index.html').matchAll(/href="\/static\/([^"]+\.css)"/g),m=>m[1]);
    if(!css.includes('evolution.css'))css.push('evolution.css');
    // Load real markup and panel navigation only, without app.js, the trading page URL or any network source.
    const layout=read('index.html').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'').replace(/<link\b[^>]*>/gi,'');
    await page.setContent(layout.replace('</head>',()=>'<style>'+css.map(read).join('\n')+'</style></head>'));
    const bytes=fs.readFileSync(process.env.EV_SNAPSHOT);
    const fixture=JSON.parse(bytes);
    assert.ok(fixture.live?.valid && fixture.shadow?.length===24 && fixture.scores?.length===7);
    console.log('Archived snapshot',fixture.day,require('node:crypto').createHash('sha256').update(bytes).digest('hex'),'Chromium',browser.version());
    if(process.env.EV_FORWARD_TEST==='1'){
      console.log('Appending generated forward metrics in memory only');
      fixture.metrics.push({label:'Recorded · Adaptive exit',value:'1 better · 1 worse · 3 equal',
        note:'Missed 1 winner. Separate results. '+['Raw','Weighted','Level','Agreement','Failed break','Premium','Trend','Protection']
          .map(k=>k+' ₹+1,234.50 (3 matched), missed controls ₹-1,000.00').join(' · ')},
        {label:'After-cost win probability · earlier days only',value:'Brier 0.250 shown vs 0.260 adjusted',
          note:'Example evidence. Live odds unchanged.'});
    }
    await page.evaluate(({fixture,source,names,navigation})=>{
      window.fetch=async (url)=>{if(url!=='/api/evolution')throw Error('Unexpected request');return {ok:true,json:async()=>fixture}};
      new Function('window',names)(window);
      new Function('window',navigation)(window);
      new Function('window',source)(window);
    },{fixture,source,names:read('book-names.js'),navigation:read('insights.js')});
    assert.equal(await page.locator('#liveJump option[value=evolution]').count(),1);
    await page.selectOption('#liveJump','evolution');
    await page.waitForFunction(()=>document.activeElement?.id==='evolution');
    await page.waitForSelector('.ev-more');
    await page.locator('.ev-more > summary').click();          // the details are folded until asked for
    await page.waitForSelector('.ev-nav');
    await page.evaluate(day=>{
      const real=Date.now;
      Date.now=()=>Date.parse(day+'T10:00:00+05:30')+2*86400000;
      document.dispatchEvent(new Event('visibilitychange'));
      const age=document.querySelector('[data-review-age]').textContent;
      Date.now=real;
      if(age!=='Report is 2 days old')throw Error('Age did not advance on an unchanged report. '+age);
    },fixture.day);
    await page.evaluate(()=>document.dispatchEvent(new Event('visibilitychange')));
    assert.ok(await page.evaluate(()=>document.querySelector('#evolution').getBoundingClientRect().top >=
      document.querySelector('header.bar').getBoundingClientRect().bottom-1),'Progress jump should clear the sticky market header');
    await page.locator('#liveJump').focus();
    assert.equal(await page.locator('#liveJump option[value=evolution]').textContent(),'Progress');
    for(const width of [320,360,390,600,768,820,996,1101,1366,1536,1920]){
      await page.setViewportSize({width,height:900});
      for(const view of ['summary','round','cases','scores','shadow','next']){
        await page.locator('.ev-nav button[data-view="'+view+'"]').click();
        assert.equal(await page.locator('.ev-nav button[aria-pressed=true]').getAttribute('data-view'),view);
        if(view==='scores'&&process.env.EV_FORWARD_TEST==='1'){
          const summary=await page.locator('#ev-body').textContent();
          assert.match(summary,/Signal regimes and probability accuracy/);
          assert.match(summary,/Missed moves, full-size bids and profit protection/);
        }
        if(width===1366 && process.env.EV_SNAPSHOT && process.env.EV_SHOTS){
          if(view==='cases')await page.locator('#ev-body details').evaluateAll(els=>els.slice(0,4).forEach(el=>el.open=true));
          if(view==='round')await page.locator('#ev-body details').first().evaluate(el=>{el.open=true;});
          await page.mouse.move(0,0);
          const panelHeight=await page.locator('#evolution').evaluate(el=>Math.ceil(el.getBoundingClientRect().height));
          await page.setViewportSize({width,height:panelHeight+360});
          await page.locator('#evolution').evaluate(el=>window.scrollBy({top:el.getBoundingClientRect().top-
            document.querySelector('header.bar').getBoundingClientRect().bottom-12,behavior:'instant'}));
          await page.locator('#evolution').screenshot({path:path.join(process.env.EV_SHOTS,'evolution-'+fixture.day+'-'+view+'.png')});
          await page.setViewportSize({width,height:900});
        }
        const check=await page.evaluate(()=>{
          document.querySelectorAll('#evolution details').forEach(node=>node.open=true);
          const box=document.querySelector('#evolution'), rect=box.getBoundingClientRect();
          const cell=box.querySelector('td');
          if(innerWidth>=1100)for(const td of box.querySelectorAll('table[aria-label="Revised books against originals"] tbody td:nth-child(2)')){
            const range=document.createRange(); range.selectNodeContents(td);
            if(range.getClientRects().length>1)throw Error('Split result label '+td.textContent);
          }
          if(cell && innerWidth<700 && getComputedStyle(cell).display!=='grid')throw Error('Mobile row labels run into their values');
          return [...box.querySelectorAll('*')].filter(el=>{
            const b=el.getBoundingClientRect();
            return b.width>1&&b.height>1&&!el.closest('thead')&&(b.left<rect.left-2||b.right>rect.right+2||el.scrollWidth>el.clientWidth+2&&el.clientWidth>1);
          }).map(el=>el.outerHTML.slice(0,140)).slice(0,5);
        });
        assert.deepEqual(check,[],width+' '+view+' '+JSON.stringify(check));
        if(process.env.EV_PRINT===width+'-'+view){
          process.stdout.write('IMG '+(await page.locator('#evolution').screenshot()).toString('base64')+'\n');
        }
      }
    }
    assert.deepEqual(errors,[]);
  } finally { await browser.close(); }
}

(async()=>{
  checks();await transfer();if(process.env.UI_BROWSER_EVO==='1')await browser();
  console.log('PASS evolution · six review sections · disclosure and warnings · load and recovery'+(process.env.UI_BROWSER_EVO==='1'?' · 11 viewport widths':''));
})().catch(e=>{console.error(e);process.exitCode=1;});
