'use strict';
// Run with the isolated doc152/ui_probe.py fixture directory as the only argument.
// Every browser request is intercepted. No live sockets, remote fonts or market files.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {market,trade,sideWatch,anchorReport}=require('./live_model.cjs');
const {report,snap}=require('./live_coverage.cjs');
if(process.env.APEX_SYNTHETIC_ONLY==='1')
  assert.equal(process.argv.length,3,'Synthetic-only UI validation accepts just the fixture directory');
const dir=path.resolve(process.argv[2]);
const read=k=>JSON.parse(fs.readFileSync(path.join(dir,k+'.json'),'utf8'));
const app=path.resolve(__dirname,'../../apex/static');
const widths=[320,360,390,540,719,720,768,820,821,900,1024,1249,1250,1366,1440,1600,1920];
const flat=read('flat'), held=read('entry');
const originalHolding=structuredClone(held);
assert.equal(held.conductor.alignment.src,held.pos.src);
const marks=held.conductor.alignment.rows;
Object.assign(marks[0],{rr:'CE',strike:25250,state:'for'});
Object.assign(marks[1],{rr:'PE',strike:25200,state:'against'});
Object.assign(marks[2],{state:'unavailable'});
Object.assign(marks[3],{pending:true});
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'C:/Program Files/Google/Chrome/Application/chrome.exe',
   headless:true,args:['--disable-gpu','--disable-background-networking']});
 try {
  const page=await browser.newPage({viewport:{width:1440,height:980},reducedMotion:'reduce'});
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  page.on('console',x=>{if(/TypeError|ReferenceError|SyntaxError|Market evidence unavailable/.test(x.text())) errors.push(x.text().slice(0,250));});
  let base=app,coverage=false,watching=false,session=null;
  await page.route('**/*',r=>{
    const u=new URL(r.request().url()), key=u.pathname==='/'?'index.html':u.pathname.replace(/^\/static\//,'');
    if(session && u.hostname==='fixture.test' && u.pathname==='/api/evidence')return r.fulfill({json:session,headers:{'X-Apex-Build':'171.1'}});
    if(base===app && u.hostname==='fixture.test' && key==='live/indicators.json') {
      return r.fulfill({json:{ok:true,t:'10:22',nb:67,count:{n:127,off:51},
        hist:{bull:Array(97).fill(1),side:Array(97).fill(1),bear:Array(97).fill(1)},breaches:[{t:'10:52'}]}});
    }
    // The archived HTML is only a geometry baseline. It predates the mmSide fix.
    if(base===app && u.hostname==='fixture.test' && key==='live/money_map.json') {
      const leg={pnl_cr:2,collected_cr:23,near_oi_chg30:1,itm_cr:7,px:30,oi:100000};
      return r.fulfill({json:{ok:true,day:'2026-12-22',expiry:'2026-12-22',t:'09:27',F:25250,
        ref_min:12,f30:4,gap:0,maxpain:25250,step_cr_100:8,call:leg,put:leg,n_quoted:1,n_strikes:1,
        book_from:'2026-12-21',rows:[{k:25250,c:leg,p:leg,atm:true}]}});
    }
    if(coverage && u.hostname==='fixture.test' && key==='live/nifty_breadth.json') return r.fulfill({json:report(0)});
    if(watching && u.hostname==='fixture.test' && key==='live/side_watch.json') return r.fulfill({json:sideWatch});
    const f=path.resolve(base,key);
    if(u.hostname==='fixture.test' && f.startsWith(base+path.sep) && /\.(html|js|css)$/.test(f) && fs.existsSync(f)) return r.fulfill({path:f});
    return r.fulfill({status:404,body:''});
  });
  await page.addInitScript(()=>{
    window.WebSocket=class {constructor(url){if(url.endsWith('/state'))window.fx=this;setTimeout(()=>this.onopen?.(),0);}close(){}send(){}};
    window.emit=s=>window.fx.onmessage({data:JSON.stringify({engine_age_ms:10,feed_age_ms:10,...s})});
  });
  const paint=async s=>page.evaluate(s=>{window.emit(s); if(!window.h)window.h=setInterval(()=>window.emit({hb:1}),400);},s);
  const get=k=>page.locator(k);
  const view=async w=>{await page.setViewportSize({width:w,height:950});await page.waitForTimeout(55);};
  const dimensions=()=>page.evaluate(()=>['.bar','#pos','#liveAccounts'].map(q=>{
    const r=document.querySelector(q).getBoundingClientRect();
    return [Math.round(r.width),Math.round(r.height)];
  }));
  const widthsOK=async()=>{const bad=await page.evaluate(()=>['.bar','.jumps','#pos','#liveAccounts','#liveEvidence','#insFactors','#insWatch','#peerBooks','#heldcard','body']
     .filter(q=>{const n=document.querySelector(q);return n&&n.scrollWidth>n.clientWidth+1;}));
     assert.deepEqual(bad,[],`overflow at ${page.viewportSize().width}px in ${bad}`);};
  const prior=new Map();
  assert.ok(fs.existsSync(path.join(dir,'before','index.html')),'Missing original layout fixture');
  {
    base=path.join(dir,'before');await page.goto('http://fixture.test/');await paint(held);
    for(const width of widths){await view(width);prior.set(width,await dimensions());}
  }
  assert.equal(prior.size,17,'Every baseline width is required');
  base=app;await view(1440);await page.goto('http://fixture.test/');
  await paint(flat);assert.equal(await get('#peerBooks').isVisible(),false);
  await get('#mmapbody tbody tr').first().waitFor({timeout:2500});
  await get('#indchint .pn-stale').first().waitFor({timeout:2500});
  assert.match(await get('#indchint').innerText(),/timing mismatch/);
  assert.match(await get('#indbbody').innerText(),/67 closed minutes.*97 history rows/);
  assert.doesNotMatch(await get('#indbbody').innerText(),/10:52/);
  assert.match(await get('#liveJump option[value=peerBooks]').textContent(),/flat/);
  assert.equal((await get('#mmapbody').innerText()).match(/in 12 min/g)?.length,3);
  assert.equal(await get('#insFactors details:visible').count(),6);
  assert.equal(await get('#heldcard').isVisible(),false);
  await get('#marketEvidence > summary').click();
  await get('#jumpScores').click();
  assert.equal(await get('#insFactors details:visible').count(),6);
  // First validate the untouched four-account state. Only then exercise
  // intentionally varied peer positions. Keep the critical comparison independent.
  await paint(originalHolding);
  await get('#peerBooks').waitFor({state:'visible',timeout:2400});
  assert.match(await get('#peerBooks').innerText(),/Source/);
  assert.equal(await get('#heldcard small').count(),6);
  assert.equal(await get('.summitAccount').count(),4);
  await paint(held);
  assert.match(await get('#heldcard').innerText(),/Entry unavailable/);
  assert.equal(await get('#heldcard small').count(),6);
  assert.equal(await get('.summitAccount').count(),4);
  const list=await get('#peerBooks').innerText();
  for(const word of ['Breakout','Leader','Opening range','Filler','pending','Pullback','25250 CE','25200 PE']) assert.ok(list.includes(word),word);
  assert.equal(list.split('Breakout').length,2);
  assert.equal(await get('#liveJump option[value="insFlow"]').isDisabled(),false);
  const settled=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
  const hop=async k=>{await get('#liveJump').selectOption(k);await settled();};
  await hop('insFlow');
  assert.ok(await get('#insFlow').evaluate(d=>d.open));
  await paint(held);assert.ok(await get('#insFlow').evaluate(d=>d.open));
  const flagged=structuredClone(held);
  flagged.pos.mark_stale=true;
  flagged.conductor.inputs.turn_busy=true;
  Object.assign(flagged.conductor.parallel[0],{trades:2,depth_priced:1,depth_net:null,funded_net:null,funded_missing:"earlier balance"});
  Object.assign(flagged.conductor.parallel[1],{trades:2,depth_priced:2,depth_net:-145.5,funded_net:-152.75});
  await paint(flagged);
  assert.match(await get('#pbtag').innerText(),/STALE MARK/);
  assert.match(await get('#insHeadline').innerText(),/stale mark/i);
  assert.match(await get('#heldcard').innerText(),/stale mark/i);
  assert.doesNotMatch(await get('#insReadout').innerText(),/Combined score/);
  assert.match(await get('.summitHealth').innerText(),/Pressure source occupied/i);
  assert.match(await get('.summitAccount').first().innerText(),/1\/2 priced/);
  assert.match(await get('.summitAccount').nth(1).innerText(),/Depth net est/);
  assert.match(await get('.summitAccount').first().innerText(),/All-in net unavailable/);
  assert.match(await get('.summitAccount').nth(1).innerText(),/All-in net est/);
  await paint(held);
  assert.doesNotMatch(await get('#pbtag').innerText(),/STALE MARK/);
  assert.doesNotMatch(await get('#insHeadline').innerText(),/stale mark/i);
  assert.doesNotMatch(await get('#heldcard').innerText(),/stale mark/i);
  for (const w of widths) {
    await view(w);await widthsOK();
    if(prior.has(w)) {
      const current=await dimensions();
      assert.deepEqual(current.slice(1),prior.get(w).slice(1),'position or accounts changed at '+w);
      if(current[0][1]!==prior.get(w)[0][1])console.log('Bar height',w,prior.get(w)[0][1],current[0][1]);
    }
  }
  for (const w of [1440,820,821,1250,390,1440]) {
    await view(w);await settled();await hop('insStocks');
    const gap=await page.evaluate(()=>{
      const bar=document.querySelector('.bar');
      return document.getElementById('insStocks').getBoundingClientRect().top-
        (getComputedStyle(bar).position==='sticky'?bar.getBoundingClientRect().bottom:0);
    });
    assert.ok(gap>=0 && gap<45,'target occluded '+gap+' at '+w);
  }
  await hop('view'); assert.equal(await get('#liveEvidence').isVisible(),false);
  assert.equal(await get('#heldcard').isVisible(),false);
  await get('#jumpScores').click();
  assert.equal(await get('#liveEvidence').isVisible(),true);
  assert.equal(await get('#heldcard').isVisible(),true);
  const put=structuredClone(held);
  put.pos.rr=put.conductor.alignment.rr='PE';
  put.conductor.alignment.key=put.pos.key=put.pos.key.replace(/CE$/,'PE');
  put.conductor.alignment.rows[0].state='against';put.conductor.alignment.rows[1].state='for';
  await paint(put);
  assert.match(await get('#peerBooks').innerText(),/in favour · 1\s+Opening range/i);
  for(const bad of [{pos:null},{champion:'other'},{blackout:{on:true}},{pos:{...held.pos,unresolved:true}},{engine_age_ms:5000}]){
    await paint({...held,...bad});assert.equal(await get('#peerBooks').isVisible(),false);
  }
  await paint({...held,pos:{...held.pos,t_in:held.pos.t_in+1}});
  assert.match(await get('#peerBooks').innerText(),/unavailable/);
  await paint({...flat,pos_pending:{key:'pending'}});assert.equal(await get('#peerBooks').isVisible(),false);

  // Feed the actual advisory modules with constructed observations, no dealer or strategy backend.
  watching=true;
  const policy={features:held.conductor.features,policy:held.conductor.policy};
  const stream=Array.from({length:91},(_,i)=>({...market(i),conductor:policy}));
  const ms=await page.evaluate(({stream,sideWatch,anchorReport})=>{
    document.querySelectorAll('#insFactors details').forEach(e=>e.open=false);
    window.apexSideWatch=sideWatch;
    window.niftyBreadth=[anchorReport];
    const times=[];
    for(const s of stream){
      let t=performance.now();window.ApexInsights.update(s);times.push(performance.now()-t);
    }
    return times.sort((x,y)=>x-y);
  },{stream,sideWatch,anchorReport});
  console.log('Constructed flat dashboard samples, median/p95 duration ms',ms[45],ms[86]);
  await get('#insStrike').selectOption('24900');
  assert.match(await get('#insHeadline').innerText(),/24900 Call.*Well supported/);
  const current=market(91);
  current.pos=trade(1090.5);
  current.conductor=structuredClone(held.conductor);
  Object.assign(current.conductor.alignment,{key:current.pos.key,t_in:current.pos.t_in});
  current.conductor.alignment.rows[0].strike=24950;current.conductor.alignment.rows[1].strike=25000;
  const publish=async s=>page.evaluate(s=>window.ApexInsights.update(s),s);
  await publish(current);
  assert.match(await get('#heldcard').innerText(),/pre-trigger → now/);
  assert.match(await get('#insReadout').innerText(),/8\/8.*Nifty futures.*24900 CE/);
  await hop('insReview');
  assert.match(await get('#insHistory').innerText(),/Well supported/);
  assert.equal(await get('#insHistory .ins-ledger tbody tr').count(),6);
  assert.match(await get('#insReadout').innerText(),/650 units/);
  await page.evaluate(()=>{
    document.activeElement.blur();
    const aside=document.createElement('div');
    aside.style='font:600 13px Segoe UI,sans-serif;letter-spacing:1px;color:#a6cada;margin:8px 0 10px';
    aside.textContent='APEXOPTIONS    /    SYNTHETIC EXAMPLE    ·    NO LIVE ORDERS OR RESULTS';
    document.getElementById('liveEvidence').prepend(aside);
  });
  for(const width of [1440,390]){
    await page.setViewportSize({width,height:1900}); await settled();
    await get('#liveEvidence').evaluate(n=>n.scrollIntoView({block:'center'}));await settled();await widthsOK();
    await get('#liveEvidence').screenshot({path:path.join(dir,'evidence-'+width+'.png'),animations:'disabled'});
  }
  // Screen captures can take longer than the stale-state limit. Supply a
  // fresh constructed publication before navigating. The no-data timeout
  // and duplicate timestamp tests below still use the real browser clock.
  await publish({...current,published_s:1091.5});
  assert.equal(await get('#liveJump option[value="insWatch"]').isDisabled(),false);
  await view(1440);await hop('insWatch');assert.match(await get('#insAnchors').innerText(),/09:15/);
  const exited={...market(92),conductor:policy};
  exited.trades=[{...current.pos,pnl_rs:-600,time_out:'09:36:02'}];
  await publish(exited);
  assert.equal(await get('#heldcard').isVisible(),false);
  assert.match(await get('#insHistory').innerText(),/Loss[\s\S]+Well supported/);
  assert.equal(await get('#peerBooks').isVisible(),false);
  await publish({...exited,feed:'DONE',phase:'CLOSED'});
  assert.match(await get('#insHistory').innerText(),/Loss[\s\S]+Well supported/);
  assert.equal(await get('#insContent').isVisible(),false);
  const restart=market(93);restart.pos=trade(1092.5);restart.conductor=structuredClone(current.conductor);
  restart.conductor.alignment.t_in=restart.pos.t_in;
  await publish(restart);
  await page.waitForTimeout(5000); // Only healthy process heartbeats, no new publication.
  assert.equal(await get('#peerBooks').isVisible(),false);
  assert.match(await get('#insHeadline').innerText(),/paused/);
  await publish(restart);assert.equal(await get('#peerBooks').isVisible(),false);
  await publish({...restart,published_s:1094});assert.equal(await get('#peerBooks').isVisible(),true);
  coverage=true;watching=false;
  await page.reload();
  await paint(flat); // healthy main socket while testing a separate observer timeout
  const stocks=i=>{
    const s={...market(i),...snap(i),pos:null};
    for(const h of s.heroes) h.strike+=600;
    for(const row of s.chain) row[0]+=600;
    s.chain_stamp_s=s.published_s-i%90;
    s.now=new Date(Date.UTC(2026,11,22,10,0,i)).toISOString().slice(0,19).replace('T',' ');
    s.fut_ltp=[25250,25250,25231,25237,25269,25262][i%6];
    s.fut_hi=25270;s.fut_lo=25230;
    return s;
  };
  await publish(stocks(0));
  await page.waitForFunction(()=>window.niftyBreadth?.[0]?.resolved===50,null,{timeout:7000});
  await page.evaluate(()=>{
    for (const id of ['marketEvidence','insStocks','insWatch','insLedger']) document.getElementById(id).open=true;
  });
  await publish(stocks(0));
  assert.match(await get('#insStocks').innerText(),/50\/50 fresh/);
  assert.match(await get('#insReadout').innerText(),/Observed points/);
  assert.match(await get('#insReadout').innerText(),/Grade withheld/);
  assert.match(await get('#insRequirements').innerText(),/more coverage pts/);
  assert.match(await get('#insRequirements').innerText(),/Top bid/);
  assert.match(await get('#insHeadline').innerText(),/Call .*pts observed.*Put .*pts observed/s);
  assert.match(await get('#insWatchStatus').innerText(),/AVWAP/);
  const result=await page.evaluate(({stream,reports})=>{
    const times=[];
    stream.forEach((s,i)=>{
      window.niftyBreadth=[reports[i]];
      const start=performance.now();window.ApexInsights.update(s);times.push(performance.now()-start);
    });
    return times.sort((a,b)=>a-b);
  },{stream:Array.from({length:91},(_,i)=>stocks(i)),reports:Array.from({length:91},(_,i)=>report(i))});
  console.log('50 names, levels, flows, OI, IV, anchors and ledger, browser median/p95 ms',result[45],result[86]);
  const ledger=get('#insLedgerBody .ins-ledger');
  assert.equal(await ledger.locator('tbody tr').count(),6);
  assert.match(await get('#insReadout').innerText(),/7\/7 other premiums matched.*21\/21 strikes.*10\/10 IV legs/);
  await ledger.locator('caption').evaluate(n=>n.insertAdjacentText('afterbegin','SYNTHETIC EXAMPLE · '));
  await ledger.screenshot({path:path.join(dir,'ledger.png'),animations:'disabled'});
  assert.match(await get('#insHeadline').innerText(),/50\/50 scored/);
  assert.match(await get('#insStocks').innerText(),/50\/50 mapped/);
  const table=get('#insAnchors .ins-contributions');
  assert.equal(await table.locator('tbody tr').count(),6);
  assert.match(await get('#insReadout').innerText(),/8\/8.*Nifty futures/);
  const anchors=await get('#insAnchors').innerText();
  for(const marker of ['25260.00','25100.00','107.00','113.00']) assert.ok(anchors.includes(marker),anchors);
  assert.equal(await get('#insAnchors .ins-avwap:not(.ins-swings,.ins-contributions) tbody tr').count(),9);
  const swings=get('#insAnchors .ins-swings');
  assert.equal(await swings.locator('tbody tr').count(),8);
  assert.equal(await swings.locator('tbody td small').count(),16);
  assert.match(await swings.innerText(),/8\/8 with a confirmed swing/);
  assert.equal(await get('#insPositioning tbody tr').count(),6);
  await page.evaluate(()=>{document.getElementById('insBasket').open=true;});
  await get('#insBasketRows table').waitFor({timeout:2500});
  assert.equal(await get('#insBasketRows tbody tr').count(),8);
  assert.equal(await get('#insBasketRows button').count(),8);
  await get('#insBasketRows button[data-rr="PE"][data-k="25700"]').evaluate(b=>b.click());
  assert.match(await get('#insReadout').innerText(),/25700 PE/);
  await get('#insBasketRows button[data-rr="CE"][data-k="25600"]').evaluate(b=>b.click());
  assert.match(await get('#insReadout').innerText(),/25600 CE/);
  await view(320); await widthsOK(); await view(1440);
  await page.evaluate(()=>{document.getElementById('insBasket').open=false;});
  // Change the bid without changing grade or coverage and verify the final
  // message of a burst reaches the screen, even if no more updates follow.
  await page.evaluate(({s,b})=>{
    window.originalSwings=document.querySelector('#insAnchors .ins-swings');
    window.niftyBreadth=[b];
    for(const x of [.11,.22,.33]){
      const v=structuredClone(s);
      v.published_s+=x;
      const h=v.heroes.find(h=>h.strike===v.atm && h.rr==='CE');
      h.depth_bid=h.bid+=x;h.ask+=x;
      window.ApexInsights.update(v);
    }
  },{s:stocks(91),b:report(91)});
  await page.waitForFunction(()=>document.getElementById('insReadout').textContent.includes('₹101.23'),null,{timeout:1500});
  assert.equal(await page.evaluate(()=>window.originalSwings===document.querySelector('#insAnchors .ins-swings')),true);
  const resumed=await page.evaluate(({s,b})=>{
    Object.defineProperty(document,'hidden',{value:true,configurable:true});
    window.niftyBreadth=[b];
    const h=s.heroes.find(h=>h.strike===s.atm && h.rr==='CE');
    h.depth_bid=h.bid+=.49;h.ask+=.49;
    window.ApexInsights.update(s,true);
    const content=()=>document.getElementById('insReadout').textContent;
    const held=content().includes('₹101.23');
    delete document.hidden;
    document.dispatchEvent(new Event('visibilitychange'));
    return held && content().includes('₹101.39');
  },{s:stocks(92),b:report(92)});
  assert.ok(resumed,'a hidden tab must show the latest observation when visible again');
  await publish(stocks(99));
  assert.equal(await table.count(),0);
  assert.equal(await get('#insAnchors').isVisible(),true);
  assert.doesNotMatch(await get('#insHeadline').innerText(),/50\/50 scored/);
  assert.doesNotMatch(await get('#insAnchors').innerText(),/25260.00/);
  assert.equal(await swings.count(),0);
  async function captureSwingExample(file){
    await swings.locator('caption').evaluate(c=>{
      if(c.querySelector('[data-example]')) return;
      const label=document.createElement('small');
      label.dataset.example='true';
      label.textContent='APEXOPTIONS   /   SYNTHETIC EXAMPLE';
      label.style.cssText='color:#b4d9ef;letter-spacing:.12em;margin-bottom:6px';
      c.prepend(label);
    });
    await swings.screenshot({path:path.join(dir,file),animations:'disabled'});
  }
  for(const [i,w] of widths.entries()) {
    await view(w);
    await page.evaluate(({b,s})=>{window.niftyBreadth=[b];window.ApexInsights.update(s);},{b:report(100+i),s:stocks(100+i)});
    await page.waitForTimeout(265);
    assert.ok(await page.evaluate(()=>{
      const n=document.querySelector('#insLedgerBody .ins-ledger');
      return n && n.getBoundingClientRect().width<=n.parentElement.clientWidth+1 &&
        Array.from(n.querySelectorAll('td')).every(t=>t.scrollWidth<=t.clientWidth+1);
    }),'ledger overflow at '+w);
    assert.equal(await swings.isVisible(),true);
    if(w===390) {
      await settled();
      await captureSwingExample('swings-mobile.png');
    }
    await widthsOK();
  }
  await settled();
  await captureSwingExample('swings-table.png');
  await table.locator('caption').evaluate(n=>n.insertAdjacentText('afterbegin','SYNTHETIC EXAMPLE · '));
  await table.screenshot({path:path.join(dir,'avwap-points.png'),animations:'disabled'});
  // Optional stress comparison against the isolated feed/recorder harness.
  // Browser inputs here are constructed in memory. No sockets or historical files.
  if(process.argv[3]){
    const {execFile}=require('node:child_process');
    const packets=()=>new Promise((resolve,reject)=>{
      execFile('py',['-3.13','-B',path.join(__dirname,'observer_check.py'),process.argv[3],'--repeat'],
        {windowsHide:true,timeout:100000},(err,out,log)=>{
          console.log(out);if(log)console.log(log);err?reject(err):resolve();
        });
    });
    const alternate=process.argv[4]==='--alternate';
    if(!alternate){console.log('Idle page control');await packets();}
    for(const interval of (alternate?[500]:[500,50])){
    console.log('Expanded panel, synthetic publication interval ms',interval);
    await page.evaluate(({s,b,interval,alternate})=>{
      const start=s.published_s;
      let i=0;
      // Build the minute of matched history before the timed 2 Hz test.
      const sample=()=>{
        i++;
        const j=Math.floor(i/2),t=start+i/2;
        s.now=new Date(Date.UTC(2026,11,22,10,0,j)).toISOString().slice(0,19).replace('T',' ');
        s.published_s=t;s.chain_stamp_s=start+j-j%90;s.pressure.chain_age=t-s.chain_stamp_s;
        s.fut_ltp=[25250,25250,25231,25237,25269,25262][j%6];
        b.made=b.anchors.made=start+j;
        b.anchors.swings.through=s.now.slice(11,16);
        for(const r of b.stocks){r[3]=start+j-.25;r[4]=100+j*.001;}
        for(const [key,r] of Object.entries(b.anchors.marks)){
          r[1]=start+j-.2;
          r[0]=key==='FUT'?s.fut_ltp:[104,104,100,103][j%4];
        }
        window.niftyBreadth=[b];
        const t0=performance.now();
        window.ApexInsights.update(structuredClone(s));
        return performance.now()-t0;
      };
      for(let j=0;j<182;j++)sample();
      window.durations=[];
      window.testSample=sample;
      window.panelOn=!alternate;
      window.loadId=setInterval(()=>{if(window.panelOn)window.durations.push(sample());},interval);
    },{s:stocks(0),b:report(0),interval,alternate});
    if(alternate){
      // Counterbalance warm-up and clock variation within the same processes.
      const {spawn}=require('node:child_process'),{createInterface}=require('node:readline');
      const child=spawn('py',['-3.13','-B',path.join(__dirname,'observer_check.py'),process.argv[3],'--alternate'],
        {windowsHide:true,stdio:['pipe','pipe','inherit']});
      const done=new Promise((resolve,reject)=>{child.on('error',reject);child.on('close',resolve);});
      try {
        for await(const line of createInterface({input:child.stdout})){
          if(!line.startsWith('PANEL ')){console.log(line);continue;}
          // Give BOTH conditions a fresh observation between measured batches.
          // Long idle controls otherwise trip the production stale-feed reset.
          await page.evaluate(async ({on,first})=>{
            window.panelOn=false;
            if(first)for(let i=0;i<182;i++)window.testSample();
            window.testSample();
            await new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)));
            if(!document.querySelector('#insHeadline').textContent.includes('50/50 scored')) {
              throw Error('Alternating test lost its warmed stock history');
            }
            window.panelOn=on;
          },{on:line.endsWith('1'),first:line.endsWith('0')&&!await page.evaluate(()=>window.durations.length)});
          child.stdin.write('ready\n');
        }
      } finally {child.stdin.end();}
      assert.equal(await done,0);
    }else await packets();
    const durations=await page.evaluate(()=>{clearInterval(window.loadId);return window.durations.sort((a,b)=>a-b);});
    assert.ok(durations.length>10000/interval);
    assert.match(await get('#insHeadline').innerText(),/50\/50 scored/);
    assert.equal(await ledger.locator('tbody tr').count(),6);
    console.log('Stress updates, median/p95 ms',durations.length,durations[Math.floor(durations.length*.5)],durations[Math.floor(durations.length*.95)]);
    }
  }
  // No service is running. Serve constructed snapshots through the same browser endpoint.
  const fixture=require('./live_session.cjs');
  async function sessionPage(packet,s){
    session=packet;
    await page.goto('http://fixture.test/');
    const wait=page.waitForResponse(r=>r.url().endsWith('/api/evidence'),{timeout:4000});
    await page.evaluate(x=>window.ApexInsights.update(x),s);
    await (await wait).finished();
    await page.evaluate(x=>window.ApexInsights.update(x),s);
    await page.waitForTimeout(300);
    await page.evaluate(x=>window.ApexInsights.update(x),s);
    assert.match(await get('#insHeadline').innerText(),/Observer/);
  }
  await sessionPage(fixture.start,fixture.flat);
  const sections=['Room','Zones','Queue','Risk','Breadth','Health'];
  await page.evaluate(keys=>{for(const id of keys)document.querySelector('#session'+id).open=true;},sections);
  for(const id of sections)await get('#session'+id+' table').first().waitFor({timeout:2000});
  for(const w of widths){await view(w);await widthsOK();}
  assert.doesNotMatch(await get('#sessionEvidence').innerText(),/NaN|undefined|Infinity/);
  await sessionPage(fixture.opened,fixture.held);
  if(!await get('#sessionRoom').evaluate(n=>n.open))await get('#sessionRoom summary').click();
  // Details render on the asynchronous toggle event. Check the painted
  // header after it exists. Chrome may uppercase the header through CSS.
  await get('#sessionRoom th').filter({hasText:/Pre-trigger/i}).first().waitFor({state:'visible',timeout:2500});
  assert.match(await get('#sessionRoom').innerText(),/Pre-trigger/i);
  await sessionPage(fixture.closed,fixture.end);
  if(!await get('#insReview').evaluate(n=>n.open))await get('#insReview summary').click();
  await get('#insHistory').getByText(/Session observer/i).first().waitFor({state:'visible',timeout:2500});
  assert.match(await get('#insReview').innerText(),/Session observer/i);
  assert.deepEqual(errors,[]);
  console.log('PASS', widths.length,'widths, ',prior.size,'baseline comparisons, side changes, stale, freeze, review, menu and restoration.');
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
