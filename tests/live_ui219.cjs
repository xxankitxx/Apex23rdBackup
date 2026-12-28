'use strict';
// Offline rendering check only. Uses the existing UI test fixture and a disposable,
// network-blocked browser. Never opens the trading URL or loads the app's entry point.
const path = require('node:path'), fs = require('node:fs'), assert = require('node:assert/strict');
const {chromium} = require('playwright');
const assets = path.resolve(__dirname, '../apex/static');
const read = name => fs.readFileSync(path.join(assets, name), 'utf8').replace(/\r/g,'');
const layout = read('index.html').split('<section id="lights"')[0]
  .replace(/<link[^>]*href="\/static\/([^"]+\.css)"[^>]*>/g, (_, f) => '<style>'+read(f)+'</style>')
  .replace(/<link[^>]*>/g, '') + '</main></body></html>';
const ledger = fs.readFileSync(path.join(__dirname,'trade_history219.cjs'),'utf8').replace(/\r/g,'');
const section = new Function('js', 'assert', ledger.slice(ledger.indexOf('function cut('),ledger.indexOf('const table ='))+'return section;')(read('app.js'),assert);
const state = new Function(ledger.slice(ledger.indexOf('const trade ='),ledger.indexOf('ui.renderTrades(state);'))+'return state;')();
state.trades[0].reason='LOCK'; state.book.acct.reconciled=true;
const files = ['score-trail.js','live-card.js','book-names.js'].map(read);
files.push(fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'));
const output = process.env.UI_PROOF;
(async()=>{
  const browser = await chromium.launch({headless:true, executablePath: process.env.UI_CHROME || undefined,
    args:['--disable-background-networking','--disable-extensions','--disable-gpu','--disable-sync','--no-first-run']});
  try {
    const page = await browser.newPage({offline:true, reducedMotion:'reduce', viewport:{width:1366,height:1000}});
    const errors=[]; page.on('pageerror',e=>errors.push(e.message));
    await page.route('**/*', r=>r.abort());
    await page.setContent(layout);
    // The page uses the same differential DOM setter for the ledger header.
    await page.addScriptTag({content:read('app.js').match(/^Object\.defineProperty\(Element\.prototype, "hh".*$/m)[0]});
    await page.evaluate(({files, section, state})=>{
      const el = id=>document.getElementById(id);
      const scope = {matchMedia: window.matchMedia.bind(window),performance,ResizeObserver,devicePixelRatio,innerWidth};
      for (const js of files) new Function('window',js)(scope);
      const {RIG:R, ApexLiveCard:L}=scope;
      const top = {mode:'UI TEST',feed:'SAMPLE',spot:'25,515.10',vix:'11.72',clock:'11:16:54',cap:'₹1,00,000',
        topStrike:'25,500',topExpiry:'Expires 29 Dec',topFut:'25,576.10',topFutInfo:'+61.00 vs spot',topCE:'119.90',topPE:'140.10',
        topCEInfo:'Bid 119.85 · Ask 120.00',topPEInfo:'Bid 140.05 · Ask 140.15'};
      for (const [id,s] of Object.entries(top)) el(id).textContent=s;
      el('t-spot').classList.remove('nodata'); el('t-vix').classList.remove('nodata'); el('topPEHeld').hidden=false;
      el('srDay').textContent='Offline layout test · sample values only · no live feeds';
      const ui=L.mount(el('liveCard'),{},el('liveTiles'),el('liveSmall'));
      const at=R.T0+600, instrument='NIFTY|OPT|2026-12-29|25500|PE';
      const previous = JSON.stringify([[JSON.stringify([instrument,'apex_edge',R.T0]),
        {from:R.T0,high:54,low:-8,highAt:at-150,lowAt:R.T0,at:at-1}]]);
      const ctl=L.control({clock:()=>600,wall:()=>at,store:{getItem:k=>k==='apex.observedRanges.v1'?previous:null,setItem(){}}});
      const t=R.trade({at, today:{rs:-750,won:0,lost:1}, heldS:600,leavesInS:1200,bestRs:10650,tradeBackRs:7897, instrument:'NIFTY|OPT|2026-12-29|25500|PE',premiumHigh:151.20,premiumLow:132.15,
        bid:140.05,ask:140.15,chance:{source:'held estimate',basis:'pair',at,age:1,p_show:62.5,band:{won:50,n:80,days:18,low:51,high:73}},
        entryRace:{target:35,stop:40,minutes:30}});
      const v=R.view([.45,-.52,.6,.75,.5,1,null,0,0],{at});
      v.sale={net:2359,units:715,of:715,ageMs:900,state:'live',est:true};
      v.cost={rs:612.6,sell:320,even:136.86,est:true};
      v.stockDrivers={at,validUntil:at+4,scope:'local',matched:48,
        support:[{symbol:'RELIANCE',points:.64},{symbol:'TCS',points:.30}],
        oppose:[{symbol:'HDFCBANK',points:-.42},{symbol:'INFY',points:-.15}]};
      v.stockEvent={symbol:'HDFCBANK',tone:'against',kind:'change',at,ageMs:0,validUntil:at+4,line:'HDFCBANK turned against PUT · −0.42 stock pts'};
      ['No active flag','No clear edge','2m · flat'].forEach((hint,i)=>v.rows[6+i].hint=hint);
      const draw = (v,t)=>{const q=ctl.step(v,t);ui.draw(q.m,q.line,q.now);};
      // Static chart geometry for the illustration, no market sequence is processed.
      const q=ctl.step(v,t), values=[-8,4,19,13,29,30,23,40,42,54,49,40,Number(v.shown)];
      const range=q.m.range;
      Object.assign(q.line,{observed:range,start:{v:-8,n:8,full:false,at:R.T0,atStart:true,change:Number(v.shown)+8},w:32,
        hi:{v:54,at:at-150},lo:{v:-8,at:R.T0},b:values.map((x,i)=>[50*i,x,x,x,x,50*i])});
      ui.draw(q.m,q.line,q.now);
      window.finishFixture=()=>{
        el('topPEHeld').hidden=true; el('clock').textContent='11:16:56';
        const lastTrade={key:t.instrument,t_in:t.fill,t_out:at+1,src:t.src,side:t.side,strike:t.strike,at:'11:16:55',text:'SOLD · 25500 PUT · +₹2,350 after fees'};
        draw(scope.STATES.flat[0],R.flat({status:'sold',receipt:lastTrade,today:{rs:1600,won:1,lost:1}}));
      };
      new Function('$','window','document',section)(el,scope,document).renderTrades(state);
    }, {files,section,state});
    await require('./sr_view_222.cjs')(page,read);
    const find = s=>page.locator(s);
    assert.equal(await find('.lc-rate').innerText(),'62.5%');
    assert.match(await find('.lc-alert').innerText(),/HDFCBANK/);
    assert.match(await find('.lc-stockFor').innerText(), /RELIANCE/);
    assert.match(await find('.lc-stockVs').innerText(), /HDFCBANK/);
    assert.match(await find('.lc-rs').innerText(), /2,359/);
    assert.match(await find('.lc-surrendered').innerText(), /7,897/);
    assert.match(await find('.lc-guard').innerText(), /above stop/);
    assert.match(await find('.lc-oppose').innerText(), /Option forecast/);
    await find('.lt-toggle').click({timeout:6000});
    assert.equal(await find('.lt-matrix > div:visible').count(),9);
    await find('.lt-toggle').press('Escape');
    assert(await find('.lt-matrix').isHidden());
    assert.equal(await find('.lc-tiles button').count(),9);
    await find('.lc-tiles button').nth(7).click({timeout:4000});
    assert.match(await find('.lt-details').innerText(),/Neutral/);
    await find('.lc-tiles button').nth(7).press('Escape');
    assert(await find('.lt-details').isHidden());
    await find('.tt-toggle').click({timeout:4000});
    assert(await find('.tt-extra').isVisible());
    const issues=[];
    for(const width of [1920,1536,1366,1220,1101,1000,999,860,821,820,600,390,360]){
      await page.setViewportSize({width,height:1150});
      await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
      const xy = await page.evaluate(()=>{
        const selector='#topSRJump, #srHistory, .sr-track td, .sr-event, .sr-val, .lc-name, .lc-brief > div, .lc-money, .lc-score, .lc-back, .lc-topVotes, .lc-cap, .lc-small > div, .lc-focus > div, .lc-tiles li, .quote-strip > span, .lc-alert, .lc-odds, .tt-extra td, #sessionTrades, .lc-foot, .lc-range > div';
        const overflow = [...document.querySelectorAll(selector)].filter(n=>n.clientWidth && n.scrollWidth>n.clientWidth+2).map(n=>n.className || n.tagName);
        return {overflow, body:document.documentElement.scrollWidth, height:document.body.scrollHeight};
      });
      console.log(width, JSON.stringify(xy)); if(xy.overflow.length || xy.body>width+2) issues.push([width,xy]);
      if (output && [1366,390].includes(width)) {
        fs.mkdirSync(output,{recursive:true});await page.evaluate(()=>window.scrollTo(0,0));
        await page.screenshot({path:path.join(output,'live-ui-'+width+'.png'),fullPage:true,clip:{x:0,y:0,width,height:Math.ceil(await find('#liveTiles').evaluate(n=>n.getBoundingClientRect().bottom))+8},animations:'disabled'});
      }
    }
    if(output){
      await page.setViewportSize({width:1500,height:1000});
      await page.evaluate(()=>{document.getElementById('srHistoryTitle').textContent='Support & resistance · UI example';});
      await find('.sr-ledger').screenshot({path:path.join(output,'five-high-five-low.png'),animations:'disabled'});
      await page.evaluate(()=>{document.getElementById('srHistoryTitle').textContent='Support & resistance · ranked scores';});
      await page.setViewportSize({width:360,height:1150});
    }
    await page.locator('#topSRJump').click();
    await page.waitForFunction(()=>location.hash==='#srHistory');
    await page.evaluate(()=>window.scrollTo(0,document.body.scrollHeight));
    await page.evaluate(()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok))));
    const y=await find('#topSR').boundingBox();
    assert(y && y.y>=-1 && y.y+y.height<=1150,'narrow window lost pinned score '+JSON.stringify(y));
    await page.evaluate(()=>window.finishFixture());
    assert.deepEqual(await page.evaluate(()=>window.checkAfterSale()),['−6.45','live',10]);
    assert.equal(await find('.lc').getAttribute('data-status'),'flat');
    assert(await find('.lc-rate').isHidden());assert(await find('.lc-alert').isHidden());
    assert.match(await find('.lc-period').innerText(),/LAST TRADE/i);
    assert(await find('.lc-range').isVisible());
    assert.equal(await find('.lc-stockFor').textContent(),'');
    assert.equal(await find('.lc-stockVs').textContent(),'');
    if(output) {
      await page.setViewportSize({width:1366,height:1000});
      await page.evaluate(()=>window.scrollTo(0,0));
      await page.screenshot({path:path.join(output,'after-sale.png'),clip:{x:0,y:0,width:1366,height:Math.ceil(await find('#liveTiles').evaluate(n=>n.getBoundingClientRect().bottom))+8},animations:'disabled'});
    }
    if(output && process.env.UI_SAVED_RANKS){
      // Read only the explicit, already ranked reporting extract. No market events.
      const data=JSON.parse(fs.readFileSync(process.env.UI_SAVED_RANKS,'utf8'));
      await page.setViewportSize({width:1500,height:1000});
      await page.evaluate(x=>{
        const el=id=>document.getElementById(id);
        window.ApexSRView.render({...x,now:x.last,state:'closed',frozen:true,partial:true,rankSource:'Saved subset',
          reason:'Daily highs and lows use the observer records. Other ranks use a partial log. The +56.41 prices come from the earlier high in Doc 217.'});
        el('srHistoryTitle').textContent='28 Dec · Recorded S/R extremes';
        el('srHistoryState').textContent=x.n.toLocaleString('en-IN')+' logged scores + two daily records';
        el('srReadingsKey').querySelectorAll('span')[1].textContent='First saved occurrence · IST';
      },data);
      await find('.sr-ledger').screenshot({path:path.join(output,'recorded-rank-subset.png'),animations:'disabled'});
    }
    // Optional audit of an explicitly supplied, already closed ledger. No tick input.
    if (output && process.env.UI_LEDGER) {
      const s = JSON.parse(fs.readFileSync(process.env.UI_LEDGER,'utf8'));
      const insights=read('insights.js');
      const levels=insights.slice(insights.indexOf('let srLocal='), insights.indexOf('function signalSummary('));
      await page.setViewportSize({width:1500,height:1190});
      await page.evaluate(({s,section,levels,ext})=>{
        const el = id=>document.getElementById(id);
        const scope={SessionPanel:{dayExtremes:()=>s.extremes}};
        new Function('window',ext)(scope);
        const set=(el,html)=>el.innerHTML=html;
        const tag=(v,label)=>'<b class="ins-'+(v>=0?'up':'down')+'">'+label+'</b>';
        new Function('window','s','el','tag','esc','set','paused',levels+';dayLevels(s);')(scope,s,el,tag,String,set,false);
        new Function('$','window','document',section)(el,scope,document).renderTrades(s);
        document.querySelector('header').remove();
        for(const id of ['liveCard','liveTiles','liveSmall']) el(id).remove();
        el('srHistory').querySelector('.sr-ledger').remove(); // Closed evidence predates five-change recording.
        const bar=document.createElement('h2');
        bar.textContent='Paper account · '+s.now+' IST · isolated snapshot with saved premium ranges';
        document.querySelector('main').prepend(bar);
        document.querySelector('.tt-toggle').click();
        window.scrollTo(0,0);
      },{s,section,levels,ext:read('insight-extremes.js')});
      assert.equal(await find('.tt-toggle').count(),s.trades.length);
      assert.equal(await find('.sr-event').count(),2);
      const actual=await find('#sessionTrades').innerText();
      assert.match(actual,/BOOK & OUTCOME/i);
      if (s.book.acct?.reconciled && s.book.acct.trades === s.trades.length && s.book.acct.fees_rs > 0 &&
          !s.book.acct.legacy_n && !s.book.acct.unknown && !s.book.acct.adj_n && !s.book.acct.incomplete) {
        assert.match(actual,/Fees already deducted/i);
      }
      for(const t of s.trades) {
        assert(actual.includes(t.time_in) && actual.includes(t.time_out));
        assert(actual.includes((t.entry+t.peak_pts).toFixed(2)) && actual.includes((t.entry+t.worst_pts).toFixed(2)));
      }
      assert(!/undefined|NaN/.test(actual));
      await find('main').screenshot({path:path.join(output,'paper-ledger-28dec.png'),animations:'disabled'});
      console.log('Confirmed '+s.trades.length+' closed trades and both signed daily records at '+s.now);
    }
    assert.deepEqual(errors,[]);assert.deepEqual(issues,[]);
    console.log('PASS live UI layout, tile, detail and exit checks');
  } finally { await browser.close(); }
})().catch(e=>{console.error(e);process.exitCode=1;});
