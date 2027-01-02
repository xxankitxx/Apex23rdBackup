'use strict';
// Public panel only. Generated cases, no tape, engine, local server or market connection.
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const read=file=>fs.readFileSync(path.join(__dirname,'../apex/static',file),'utf8');
const source=read('evolution.js'), lib={};
new Function('window',source)(lib);
const {render}=lib.ApexEvolution;
const day='2027-01-05';
const views=['trial','learning','opportunities','variants','regimes','decision'];
const prior={schema:1,day,live:{name:'Generated account',valid:true},round:{done:3,sessions:20,over:false,rows:[{name:'Older comparison',ahead_rs:456789.98}]}};
const ids=['A','A0','B','C','D'];
const rows=ids.map((id,i)=>({id,days:3,name:['Champion','Mirror','Exit protection','Extra entries','Combined'][i],status:'Recorded',
  detail:['Current rules','Checks the same fills','Protect open profit','Only while flat','Both changes together'][i]}));
const totals={net:987654.32,delta:12345.67,trades:12,lost:4,losingDays:2,worstDay:-12345.67,drawdown:15678.90,
  displacedSources:1,displacedWinners:1,displacedCost:23456.78,runnerBaseline:22221.98,runnerRetained:22010.05,
  displacedProfit:23456.78,displacedLoss:0,delayedSales:1,interruptions:3,malformed:0,
  runnerNet:34321.04,lossMoney:7890.12,lossRate:4/12,depthTrades:8,estimatedTrades:3,excludedTrades:1,
  depthAdjustedP:.0123,depthWithoutBest:3000,touchDelta:9135.63,excludedDelta:-789.91,exclusionReasons:{'Gap in quotes':1},
  changes:{extra:3000,omitted:-1500,protected:10000,other:845.67,protectedSales:7,reversed:2},
  cutRunners:1,different:10,adjustedP:.0234,withoutBest:-7654.32,runners:2,fees:4815.45,missed:3,displaced:1,
  newLoss:2,better:6,worse:4,stressed:4456.77,depthDelta:3999.95,depthDifferent:3};
// A second line of defence. Even if a malformed public file includes interim totals, hide them.
const accounts={day,status:'Recording',phase:'discovery',days:4,clean:3,required:20,rows,released:false,
  counted:true,canPass:true,interruptions:2,excludedSources:1,
  books:Object.fromEntries(ids.map(id=>[id,{totals,days:18,issues:['Gate reason at release'],mirror:{...totals,delta:-951.86}}])),
  decision:'RELEASED_ONLY',recommendation:'D',followup:'Review the next complete session.'};
const automation={day,generated:true,status:'Trial in progress',next:'Verify the missing prices before comparing any rule changes.',
  coverage:{regimes:{up:40,down:24,range:50,quiet:4,unknown:2},refusals:{spread:4,flow:1},
    external:{seen:8,accepted:6,refused:{spread:2}},failures:0,capacity:1,extendedCapacity:0,breaks:2,missingBook:3},
  blockers:['One session lacks full-size bids.'],accounts,
  learning:{eligible:42,priced:34,unknown:8,asOf:day,
    forecasts:[{label:'Exit momentum',n:24,value:'Pending',detail:'Too few observations for this condition.'},
      {label:'Early weakness',n:14,value:'4 / 14',detail:'An unresolved case is excluded.'},
      {label:'Calibration',n:12,value:'Uncertain',detail:'Compare against the prior-day estimate.'},
      ...['+5','+10','+20','+30','-5','-10','-15'].map(k=>({label:'Reached '+k+'% net',value:'25.0%',n:8,detail:'Overlapping samples.'}))]},
  opportunities:Array.from({length:10},(_,i)=>({name:'Opportunity '+(i+1),status:'Observing',detail:'Full-size quotes required.'})),
  variants:Array.from({length:40},(_,i)=>({book:'Book '+(i+1),name:'Rule '+(i+1),status:'Waiting',reason:'A longer sample is needed.'})),
  regimes:[{name:'Fast trend',status:'Low coverage',detail:'Using the broader sample.'}]};
const sample={...prior,automation};
const released={...sample,automation:{...automation,accounts:{...accounts,released:true,days:20,clean:18,phase:'review',status:'Closed',
  watch:[{book:'Combined',sessions:5,status:'Watch',reason:'Check for execution gaps.'}]}}};
const show=(data,step)=>render(data,'round',false,step);
function publicFixture(){
  const {execFileSync}=require('node:child_process');
  const options=['-B',path.join(__dirname,'payload254.py')];
  const windows=process.platform==='win32';
  const output=windows?execFileSync('py',['-3.13',...options],{timeout:30000}):execFileSync('python3',options,{timeout:30000});
  const data={...prior,...JSON.parse(output)}, a=data.automation;
  assert.equal(a.day,data.day);
  assert.equal(a.accounts.released,false);
  assert.equal(a.accounts.clean,1);
  assert.equal(a.generated,true);
  assert.equal(a.accounts.rows.length,5);
  assert.equal(a.opportunities.length,10);
  assert.equal(a.regimes.length,5);
  assert.equal(a.variants.length,34);
  assert.ok(a.learning.priced>0&&a.learning.forecasts.length>10);
  return data;
}
function check(){
  assert.match(show(prior,'trial'),/no Evolution analysis/);
  assert.doesNotMatch(show(prior,'trial'),/0 \/ 0|₹0\.00/);
  assert.match(show(sample,'trial'),/34 \/ 42/);
  assert.match(show(sample,'trial'),/8 unresolved/);
  assert.match(show(sample,'trial'),/3 comparable days/);
  assert.match(show(sample,'trial'),/Day 4 of 20 · 3 counted · 1 missed · Can still qualify on coverage/);
  assert.match(show(sample,'trial'),/2 interruptions · 1 excluded source/);
  assert.match(show(sample,'trial'),/6 of 8 external signals accepted/);
  const progress={required:8,A:{dates:1,projected:5},A0:{dates:2,projected:10}};
  const card=show({...sample,automation:{...automation,accounts:{...accounts,books:{
    ...accounts.books,D:{...accounts.books.D,depthProgress:progress}}}}},'trial');
  assert.match(card,/Full-depth dates/);
  assert.match(card,/1 of 8 · projected 5\.0/);
  assert.match(card,/2 of 8 · projected 10\.0/);
  assert.match(card,/completed scheduled dates/);
  assert.doesNotMatch(card,/₹9,87,654|₹951\.86|Adjusted p/);
  const incomplete={...progress,A:{dates:0,projected:null},A0:{dates:4,projected:20}};
  const gated={...accounts,books:{...accounts.books,D:{...accounts.books.D,depthProgress:incomplete}}};
  assert.match(show({...sample,automation:{...automation,accounts:gated}},'trial'),/0 of 8 · projection pending/);
  const done=show({...sample,automation:{...automation,accounts:{...gated,released:true,days:20}}},'trial');
  assert.match(done,/4 of 8/);
  assert.doesNotMatch(done,/projected|projection pending/);
  assert.match(show(sample,'trial'),/Spread above 2% · 2/);
  assert.match(show(sample,'trial'),/Inputs incomplete · 2/);
  const failed={...sample,automation:{...automation,accounts:{...accounts,days:9,canPass:false,counted:false,issues:['A0 · Mirror evidence missing']}}};
  assert.match(show(failed,'trial'),/6 missed · Cannot qualify/);
  assert.match(show(failed,'trial'),/Did not count/);
  assert.match(show(failed,'decision'),/Mirror evidence missing/);
  const recovery={...sample,automation:{...automation,recovered:{day:'2027-01-04',released:true,decision:'Previous review complete.'}}};
  assert.match(show(recovery,'trial'),/Recovered block ending 4 Jan 2027. Previous review complete/);
  recovery.automation.recovered.released=false;
  assert.doesNotMatch(show(recovery,'trial'),/Previous review complete/);
  assert.match(show(sample,'trial'),/Checks the same fills/);
  assert.match(show(sample,'learning'),/Calibration/);
  assert.match(show(sample,'learning'),/Too few observations/);
  assert.match(show(sample,'learning'),/Invented example · Observed outcomes/);
  assert.doesNotMatch(show(sample,'learning'),/25\.0%|What the model has learned|aria-label="Reached/);
  for(const n of [11,12]){
    const row={label:'Reached +5% net',value:'72.5%',detail:'Accepted on 72.5% of paths.',n};
    const edge={...sample,automation:{...automation,learning:{forecasts:[row,{...row,label:'Positive after charges'}]},
      opportunities:[{detail:n+'/16 priced at 180s. Mean 72.5%.'}]}};
    assert.equal(show(edge,'learning').includes('72.5%'),n===12);
    assert.equal(show(edge,'learning').includes('aria-label="Reached'),n===12);
    assert.equal(show(edge,'opportunities').includes('72.5%'),n===12);
  }
  assert.match(show(sample,'opportunities'),/Opportunity 10/);
  assert.match(show(sample,'variants'),/Book 40/);
  const mixed={...released,round:{over:false,rows:[{account:'conductor_p4'}]},
    automation:{...released.automation,variants:[{book:'conductor_p4',reason:'LEGACY_RESULT'},{book:'srTrap',reason:'NEW_RESULT'}]}};
  assert.doesNotMatch(show(mixed,'variants'),/LEGACY_RESULT/);
  assert.match(show(mixed,'variants'),/NEW_RESULT/);
  assert.match(show(mixed,'variants'),/1 trial · 1 older/);
  assert.doesNotMatch(show(mixed,'variants'),/Book changes · 2/);
  const missing={...sample,automation:{...automation,learning:{forecasts:[
    {label:'Reached +20% net',n:0,value:'0.0%'},{label:'Reached -10% net',n:4,value:'110.0%'}]}}};
  assert.doesNotMatch(show(missing,'learning'),/aria-label="Reached|>0\.0%<|>110\.0%</);
  assert.match(show(sample,'regimes'),/Using the broader sample/);
  assert.match(show(sample,'decision'),/Results sealed/);
  assert.match(show({...sample,automation:{...automation,accounts:{...accounts,testing:'C'}}},'decision'),/Only C can qualify/);
  assert.match(show({...sample,automation:{...automation,accounts:{...accounts,released:true,nomination:'B',recommendation:null}}},'decision'),/Confirm B/);
  assert.doesNotMatch(render({...sample,shadow:[{name:'Trial',status:'Sealed',delta_rs:19876.55}]},'shadow'),/₹19,876/);
  assert.match(show({...prior,automation:{...automation,day:'2027-01-04'}},'trial'),/different dates/);
  for(const step of views){
    for(const data of [sample,prior,{...sample,automation:{accounts:{released:'true'},learning:{forecasts:[{},null]}}},
      {...sample,automation:{...automation,accounts:{...accounts,days:20}}}]){
      const html=show(data,step);
      assert.doesNotMatch(html,/undefined|NaN|null|₹9,87,654|₹4,56,789|₹951\.86|Gate reason at release|Review D|RELEASED_ONLY|Adjusted p/);
      assert.equal(html.match(/aria-current="true"/g).length,1);
    }
    const dirty=JSON.parse(JSON.stringify(automation).replace(/"(?:\w[\w .·]*(?:[\w .·]*)?)"(?=[,}\]])/g,'"<img src=x onerror=bad()>"'));
    const escaped=show({...sample,automation:dirty},step);
    assert.match(escaped,/&lt;img/);
    assert.doesNotMatch(escaped,/<img/);
  }
  const result=show(released,'decision');
  assert.match(result,/7 protected pair sales/);
  assert.match(result,/late sales · 1 · interruptions · 3 · malformed readings · 0/);
  assert.match(result,/Profit forgone/);
  assert.ok(result.indexOf('Champion entries missed while occupied')>=0&&result.indexOf('Net forgone')<result.indexOf('Net after charges'));
  for(const field of ['₹23,456.78','₹22,221.98','₹22,010.05','₹34,321.04','₹7,890.12','33.33%','1.23%','₹9,135.63','−₹789.91','Gap in quotes']){
    assert.ok(result.includes(field),field);
    for(const view of views)assert.ok(!show(sample,view).includes(field),view+' must seal '+field);
  }
  assert.match(result,/Skipped originals/);
  assert.doesNotMatch(show(sample,'decision'),/protected pair sales|Skipped originals/);
  assert.match(result,/Review D/);
  assert.match(result,/₹9,87,654\.32/);
  assert.match(result,/−₹7,654\.32/);
  assert.match(result,/−₹951\.86/);
  assert.match(result,/Gate reason at release/);
  assert.match(result,/2\.34%/);
  assert.match(result,/Check for execution gaps/);
  assert.doesNotMatch(result,/₹4,56,789/); // The old round has its own release condition.
  console.log('PASS · 6 Evolution views · pending, malformed, stale, sealed, released, escaped · 10 setups and 40-row overflow fixture');
}

async function browserCheck(fixture){
  const {chromium}=require('playwright');
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  try{
    const page=await browser.newPage({offline:true,reducedMotion:'reduce'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const html=read('index.html').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')
      .replace(/<link[^>]*href="\/static\/([^"]+\.css)"[^>]*>/g,(_,f)=>'<style>'+read(f)+'</style>')
      .replace(/<link[^>]*>/g,'');
    await page.setContent(html);
    await page.evaluate(()=>{
      window.calls=[];window.intervals=[];
      const interval=window.setInterval;
      window.setInterval=(fn,ms)=>{window.intervals.push(ms);return interval(fn,ms);};
      window.fetch=async (url,opt)=>{
        calls.push([url,opt.priority]);
        return window.data?{ok:true,json:async()=>window.data}:{status:204};
      };
    });
    for(const name of ['book-names.js','insights.js','evolution.js'])await page.addScriptTag({content:read(name)});
    await page.selectOption('#liveJump','evolution');
    await page.waitForSelector('#evolution .ev-auto');
    assert.match(await page.locator('#evolution').innerText(),/first review pending/);
    const refresh=async data=>{
      await page.evaluate(x=>{window.data=x;},data);
      await page.locator('.ev-bar button').click();
    };
    const select=async name=>{
      const btn=page.locator('[data-step="'+name+'"]');
      await btn.focus();await btn.press('Enter');
      assert.equal(await btn.getAttribute('aria-current'),'true');
      assert.ok(await btn.evaluate(b=>b===document.activeElement));
    };
    const sizes=[320,360,390,480,600,768,820,996,1101,1366,1536,1920];
    if(fixture){
      const a=fixture.automation;
      // A prior dated report must arrive before the generated 5 January case.
      await refresh(fixture);
      assert.equal(await page.locator('.ev-accounts li').count(),5);
      assert.match(await page.locator('.ev-auto').innerText(),/Results sealed/);
      await page.setViewportSize({width:1366,height:1740});
      for(const view of views){
        await select(view);
        const root=page.locator('#ev-step');
        if(view==='trial'){
          const gate=root.locator('table[aria-label="Full-depth dates by reference"]');
          assert.equal(await gate.locator('tbody tr').count(),3);
          assert.match(await gate.innerText(),/of 8 · projected/);
          for(const width of sizes){
            await page.setViewportSize({width,height:980});
            assert.ok(await gate.evaluate(el=>el.clientWidth>0&&el.scrollWidth<=el.clientWidth+2&&
              el.getBoundingClientRect().right<=innerWidth+2&&[...el.querySelectorAll('td')].every(
                cell=>cell.clientWidth>0&&cell.scrollWidth<=cell.clientWidth+2)),width+'px depth table');
          }
          await page.setViewportSize({width:1366,height:1740});
        }
        const expected={learning:a.learning.forecasts.length,opportunities:10,variants:34,regimes:5}[view];
        if(expected)assert.equal(await root.locator('tbody tr,.ev-targets li').count(),expected);
        if(view==='learning'){
          const content=await root.innerText();
          assert.match(content,/Pullback/);assert.match(content,/Opening range/);assert.match(content,/Brier/);
          assert.doesNotMatch(content,/apex_edge|spot_orb45/);
          assert.equal(await root.locator('.ev-targets li').count(),7);
          const eligible=a.learning.forecasts.filter(r=>/^Reached [+-]\d+% net$/.test(r.label)&&r.n>=12&&r.value.endsWith('%'));
          assert.equal(await root.locator('.ev-targets progress').count(),eligible.length);
          assert.match(content,/Invented example/);
          if(process.env.EV254_PAYLOAD_SHOT){
            const panel=page.locator('.ev-auto');
            await panel.evaluate(el=>{
              document.activeElement.blur();
              el.scrollIntoView({block:'center',behavior:'instant'});
            });
            await panel.screenshot({path:process.env.EV254_PAYLOAD_SHOT});
          }
        }
        if(view==='variants'){
          assert.doesNotMatch(await root.textContent(),/srPaper|labProtection|spot_orb45/);
          assert.match(await page.locator('[data-step="variants"]').innerText(),/10 trials · 24 older/);
        }
        if(view==='decision')assert.equal(await root.locator('table').count(),0);
      }
      console.log('PASS · JS recorder → Python → browser · '+a.learning.priced+' priced · '+a.learning.forecasts.length+' metrics · 10 setups · 5 regimes · 10 trials + 24 older reviews · sealed');
    }
    await refresh(sample);
    await select('trial');
    assert.equal(await page.locator('.ev-accounts li').count(),5);
    await select('decision');
    assert.match(await page.locator('#ev-step').innerText(),/Results sealed/);
    await refresh(fixture?{...released,automation:{...released.automation,variants:fixture.automation.variants}}:released);
    assert.match(await page.locator('#ev-step').innerText(),/Review D/);
    await refresh({...sample,day:'2027-01-04'});
    assert.match(await page.locator('#evolution').innerText(),/Older review/);
    assert.match(await page.locator('#ev-step').innerText(),/Review D/);
    for(const width of sizes){
      await page.setViewportSize({width,height:980});
      for(const view of views){
        await select(view);
        const bad=await page.evaluate(()=>{
          const root=document.querySelector('#evolution'), outer=root.getBoundingClientRect();
          root.querySelectorAll('.ev-auto details').forEach(el=>el.open=true);
          return [...root.querySelectorAll('.ev-auto *')].filter(el=>{
            const rect=el.getBoundingClientRect();
            if(el.closest('thead')||rect.width<2||rect.height<2)return false;
            return rect.left<outer.left-2||rect.right>outer.right+2||(el.clientWidth>1&&el.scrollWidth>el.clientWidth+2);
          }).map(el=>el.outerHTML.slice(0,120)).slice(0,4);
        });
        assert.deepEqual(bad,[],width+' '+view+' '+JSON.stringify(bad));
      }
    }
    await page.setViewportSize({width:1366,height:980});
    await refresh(fixture?{...sample,automation:{...automation,variants:fixture.automation.variants}}:sample);
    await select('trial');
    if(process.env.EV254_SHOT){
      await page.locator('[data-step="trial"]').evaluate(e=>e.blur());
      await page.locator('.ev-auto').screenshot({path:process.env.EV254_SHOT});
    }
    await page.locator('.ev-more > summary').click();
    for(const old of ['round','cases','scores','shadow','next','summary']){
      await page.locator('button[data-view="'+old+'"]').first().click();
      assert.equal(await page.locator('.ev-nav button[aria-pressed=true]').getAttribute('data-view'),old);
    }
    assert.equal(await page.locator('.ev-steps [aria-current=true]').getAttribute('data-step'),'trial');
    const calls=await page.evaluate(()=>({fetches:window.calls,intervals:window.intervals}));
    assert.deepEqual(calls,{fetches:Array(fixture?6:5).fill(['/api/evolution','low']),intervals:[300000]});
    assert.deepEqual(errors,[]);
    if(process.env.EV257_DECISION_SHOT){
      // Use the real sealed projection of the 40-date generated ledger,
      // never the deliberately impossible totals used to test redaction.
      const data=JSON.parse(require('node:child_process').execFileSync(process.platform==='win32'?'py':'python3',
        [...(process.platform==='win32'?['-3.13']:[]),'-B',path.join(__dirname,'payload254.py'),'--decision257']));
      const d={...fixture,day:data.day,automation:{day:data.day,generated:true,accounts:data,status:data.status,
        next:data.followup,variants:fixture.automation.variants}};
      await page.setViewportSize({width:1366,height:4500});
      await page.evaluate(d=>{document.getElementById('evolution').innerHTML=window.ApexEvolution.render(d,'round',false,'decision');},d);
      const panel=page.locator('.ev-auto');
      await panel.evaluate(el=>{document.activeElement.blur();el.scrollIntoView({block:'center',behavior:'instant'});});
      assert.match(await panel.innerText(),/Review D/);
      assert.doesNotMatch(await panel.innerText(),/RELEASED_ONLY|Trial in progress/);
      await panel.screenshot({path:process.env.EV257_DECISION_SHOT});
    }
    console.log('PASS · offline Chromium '+browser.version()+' · '+sizes.length+' widths × 6 views · keyboard, refresh, seals, 6 legacy views · 1 initial + '+(calls.fetches.length-1)+' manual reads · 1 existing timer');
  } finally { await browser.close(); }
}
(async()=>{ check(); if(process.env.UI_BROWSER_EVO==='1')await browserCheck(publicFixture()); })()
  .catch(e=>{console.error(e);process.exitCode=1;});
