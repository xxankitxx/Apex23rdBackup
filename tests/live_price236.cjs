'use strict';
// Full, offline browser. Only the market clock, transport and market inputs
// are supplied by this test. Run with --baseline PATH to compare a captured
// apex/static directory. The source of every CSS file is the current working tree.
// --options 8|150 sets generated quote width. --samples includes raw timings.
// --moving changes every background premium too, so no repeating-price shortcut can dominate.
// --trace instruments the NOW setter throughout the loop for rollback diagnosis.
// domMs stops at the mutation microtask, frameLatencyMs at the first rAF where
// the right text is present. Neither measures exchange transport or panel pixels.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {createHash}=require('node:crypto');
const src=path.join(__dirname,'../apex/static');
const arg=k=>process.argv.includes(k)?process.argv[process.argv.indexOf(k)+1]:null;
const baseline=arg('--baseline'),count=Number(arg('--count')||60),width=Number(arg('--options')||8);
const only=process.argv.includes('--baseline-only');
if(only)assert.ok(baseline,'--baseline-only requires --baseline PATH');
assert.ok(Number.isInteger(count)&&count>=2&&count<=180);
assert.ok([8,150].includes(width));
const origin='http://127.0.0.1:43826';
const fixture=w=>{
  // Preserve the real elapsed time, native timers, rendering and frame cadence.
  const start=performance.now(),open=Date.parse('2026-12-30T10:10:00+05:30');
  Date.now=()=>Math.floor(open+performance.now()-start);
  const data=Array.from({length:w},(_,n)=>{
    const j=n>>1,rr=n%2?'PE':'CE',strike=25000+50*(j%2?-(j+1)/2:j/2);
    return {id:3+n,key:'NIFTY|OPT|2027-01-05|'+strike+'|'+rr,rr,strike,expiry:'2027-01-05'};
  });
  window.fixture={data,sockets:{},start};
  window.fetch=async name=>name==='/api/instruments'?new Response(JSON.stringify({items:[...data,
    {id:1,key:'NIFTY|FUT'},{id:2,key:'NIFTY|SPOT'}],version:12})):new Response('{}',{status:404});
  window.WebSocket=class {
    constructor(url){
      this.readyState=1;this.url=url;
      fixture.sockets[new URL(url).pathname.split('/').at(-1)]=this;
      queueMicrotask(()=>this.onopen?.());
    }
    send(){}
    close(){this.readyState=3;this.onclose?.();}
  };
};
async function run(browser,dir,label){
  const page=await browser.newPage({offline:true, reducedMotion:'no-preference',viewport:{width:1440,height:1100}});
  const errors=[],assets=new Map();
  try{
    page.on('pageerror',e=>errors.push(e.stack));
    page.on('console',m=>{if(/((Type|Reference|Syntax|Range)?Error:|Exception:)/.test(m.text()))errors.push(m.text());});
    await page.route('**/*',route=>{
      const u=new URL(route.request().url());
      if(u.origin!==origin)return route.abort();
      const file=u.pathname==='/'?'index.html':/^\/static\/[\w.-]+\.(js|css)$/.test(u.pathname)?path.basename(u.pathname):null;
      if(!file)return route.abort();
      const full=path.join(file.endsWith('.css')?src:dir,file);
      assets.set(file,fs.readFileSync(full));
      return route.fulfill({path:full});
    });
    await page.addInitScript(fixture,width);
    await page.goto(origin,{waitUntil:'load',timeout:10000});
    await page.waitForFunction(()=>window.fixture?.sockets?.state?.onmessage&&window.ApexLiveCard&&window.ApexTrade,null,{timeout:3000});
    const result=await page.evaluate(async ({count,trace,heldLast,moving})=>{
      const {data,sockets}=window.fixture;
      const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
      const settle=async()=>{await frame();await frame();};
      const tm=()=>Date.now()/1000;
      const post=(channel,obj)=>sockets[channel].onmessage({data:JSON.stringify(obj)});
      const seconds=()=>new Date(Date.now()+19800000).toISOString().slice(0,19).replace('T',' ');
      const pos={...data[0],t_in:tm()-5,trigger_t:tm()-6,src:'apex_edge',side:'CE',entry:100,last:100,best_prem:100,qty:975,lots:15,hold_s:5,
        true_fill:true,fill_in:'sweep',fill_entry:100,buy_fee:50,max_hold_s:1800,dir:1,time_in:'10:09:55',g:{delta:.5},win_chance:{p_show:58,age:1}};
      let positions=pos,receipt=[];
      function state(overrides={}){
        const time=tm();
        post('state',{day:'2026-12-30',now:seconds(),published_s:time,gateway_time_s:time,engine_age_ms:2,feed_age_ms:3,
          mode:'live',feed:'LIVE',phase:'CTS',champion:'conductor',w0:pos.expiry,health:{lag_s:.01},blackout:{on:false,gaps_today:0},
          lot_size:65,slice_limit:1755,spot:24980,fut:25000,fut_ltp:25000,fut_age:.1,fut_trade_stamp_s:time-.1,fut_trade_age_s:.1,
          atm:25000,greek_age_s:.1,book:{capital:100000,capital_exact:100000},books:[],trades:receipt,pos:positions,
          conductor:{policy:'pair',parallel:[],refused_n:0},voice:{books:[]},reconnects:0,params:{},
          heroes:data.map(h=>({...h,age_s:.25,bid:99,ask:101,bqty:1100,aqty:1700,iv:15,delta:h.rr==='CE'?.55:-.55,
            ttq:125000,depth_bid:99,depth_age_s:.25,depth_bqty:1100})),...overrides});
      }
      const row=(px,id=3,age=1)=>[id,px,px-.1,px+.1,2100,1700,10000,200,age];
      const push=(r,t=tm())=>post('ticks',{v:12,gateway_time_s:t,r});
      const tile=k=>document.querySelector('#liveCard .lc-board li[data-k="'+k+'"]');
      const price=k=>tile(k)?.querySelector('b')?.textContent||null;
      const current=()=>({now:price('now'),best:price('best'),low:price('low'),label:tile('now')?.textContent,sold:price('sold'),
        saleLabel:tile('sold')?.querySelector('small')?.textContent,
        status:ApexTrade.view().status,live:ApexTrade.view().state,at:ApexTrade.view().at,chance:ApexTrade.view().chance?.at});
      state();push([]);await settle();await settle();
      const first=current(),el=tile('now');
      if(!el)return {first,errors:document.body.innerText.slice(0,500)};
      const bounds=el.getBoundingClientRect();
      const visible=el.checkVisibility({opacityProperty:true,visibilityProperty:true})&&
        bounds.top>=0&&bounds.bottom<=innerHeight&&bounds.left>=0&&bounds.right<=innerWidth&&bounds.width>0&&bounds.height>0;
      push([row(147)]);push([row(87)]);push([row(111)]);
      const direct={now:price('now'),best:price('best'),low:price('low')};await settle();
      const extremes=current();
      const bidOnly=row(111);bidOnly[2]=110.75;bidOnly[3]=111.25;
      push([bidOnly]);await settle();const spreadOnly=current();
      // Put an older refresh in the paint queue, then deliver a fresh price
      // before that callback runs. Check for a rollback before the trailing
      // price-frame callback has a chance to conceal it.
      document.dispatchEvent(new CustomEvent('apex:trade'));
      const midFrame=new Promise(resolve=>requestAnimationFrame(()=>resolve(price('now'))));
      push([row(113)]);
      const pendingRefresh={immediate:price('now'),mid:await midFrame};
      await settle();pendingRefresh.final=price('now');
      // A different race: the score refresh arrives AFTER a quote, while
      // ApexTrade is still waiting for the trailing calculation. Trace the
      // exact first rollback. Only --trace also instruments the measured loop.
      const figure=el.querySelector('b'),desc=Object.getOwnPropertyDescriptor(Node.prototype,'textContent');
      const rollbacks=[],setter=[],priorLimit=Error.stackTraceLimit;
      Error.stackTraceLimit=25;
      let expected='₹115.00',seen=false,since=performance.now(),iteration='score';
      Object.defineProperty(figure,'textContent',{configurable:true,get:desc.get,set(value){
        if(value===expected){if(!seen&&typeof iteration==='number')setter.push(performance.now()-since);seen=true;}
        else if(seen&&rollbacks.length<3)rollbacks.push({iteration,expected,value,elapsed:performance.now()-since,
          stack:new Error().stack.replaceAll(location.origin,'')});
        desc.set.call(this,value);
      }});
      push([row(115)]);
      const scoreRace={direct:price('now')};
      document.dispatchEvent(new CustomEvent('apex:view',{detail:ApexInsights.view()}));
      scoreRace.afterView=price('now');
      await frame();scoreRace.frame=price('now');await settle();
      // An unchanged quote advances the model's observation time even if
      // it leaves its event signature unchanged.
      push([row(115)]);await settle();
      expected='₹116.00';seen=false;since=performance.now();iteration='repeated';
      push([row(116)]);
      document.dispatchEvent(new CustomEvent('apex:view',{detail:ApexInsights.view()}));
      const repeated=price('now');await settle();
      // A new state object for the exact same purchase can synchronously
      // trigger an insight refresh before the trade view finishes computing.
      expected='₹117.00';seen=false;since=performance.now();iteration='state';
      push([row(117)]);state();
      const replaced=price('now');await settle();
      if(!trace)delete figure.textContent;
      const timings=[],queued=[],frames=[],immediate=[],mixed=[],dom=[],quoteOnly=[];
      let pending=null;
      const watch=new MutationObserver(()=>{
        if(pending && price('now')===pending.want){
          pending.wall=performance.now()-pending.start;pending=null;
        }
      });
      watch.observe(el,{characterData:true,childList:true,subtree:true});
      const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
      for(let i=0;i<count;i++){
        // Dispatch between real browser frames. Include updates with a
        // simultaneous state refresh, as well as pure price packets.
        await wait(2+i%7);
        const px=110+(i%18),want='₹'+px.toFixed(2);
        const payload=data.map((h,n)=>row(n?60+n+(moving?(i%5)*.1:0):px,h.id));
        if(heldLast)payload.push(payload.shift());
        const msg=JSON.stringify({v:12,gateway_time_s:tm(),r:payload});
        const got=performance.now();
        if(trace){expected=want;since=got;seen=false;iteration=i;}
        const change=pending={want,start:got};
        sockets.ticks.onmessage({data:msg});
        immediate.push(price('now')===want);
        const mixedState=i%12===0;
        if(mixedState)state();
        queued.push(performance.now()-got);
        let n=0;
        do {await frame();n++;}while(n<5&&price('now')!==want);
        if(price('now')!==want)throw Error('Missed latest quote '+want+', got '+JSON.stringify(current()));
        const ms=performance.now()-got;
        timings.push(ms);frames.push(n);if(mixedState)mixed.push(ms);
        if(pending||!Number.isFinite(change.wall))throw Error('Price did not mutate for '+want);
        dom.push(change.wall);
        if(!mixedState)quoteOnly.push(change.wall);
      }
      watch.disconnect();
      if(trace)delete figure.textContent;
      Error.stackTraceLimit=priorLimit;
      const after=current();
      push([row(10,3,500),row(700,4)]);await settle();
      const late=current();
      // 31 Dec: an old quote is one whose own age says so. Frames on one socket keep their order, so a frame time that
      // runs backwards is the server's clock being set back, and app.js accepts that price on purpose (30 Dec, lost ticks).
      push([row(900,3,6000)]);await settle();
      const stale=current();
      push([row(135)]);state();await settle();
      const olderState=current();
      // Many valid quotes may arrive before a paint. Extrema are a true
      // observation of the received values, even if most were never painted.
      const burst=Array.from({length:256},(_,i)=>110+i%18);
      const highAt=11,lowAt=231;
      burst[highAt]=148;burst[lowAt]=86;burst[255]=121;
      let highStamp,lowStamp,matched=0;
      for(const [i,px] of burst.entries()){
        const t=tm();
        if(i===highAt)highStamp=t-.001;
        if(i===lowAt)lowStamp=t-.001;
        push([row(px)],t);
        if(price('now')==='₹'+px.toFixed(2))matched++;
      }
      await settle();const rapid={...current(),packets:burst.length,matched,highStamp,lowStamp,
        highAt:ApexTrade.view().premiumHighAt,lowAt:ApexTrade.view().premiumLowAt};
      // An older off-band mark must not override a valid quote just
      // because the publication arrived after it.
      await wait(40);const stamp=tm();push([row(123)]);state({heroes:[],published_s:stamp-.02});
      await settle();const offBand=current();
      push([row(132)]);await wait(5);state({heroes:[]});await settle();const unchanged=current();
      positions={...pos,last:124};state({heroes:[]});await settle();const changed=current();
      push([row(126)]);await wait(5);state({heroes:[{...data[0],age_s:0}]});await settle();
      const freshHero=current();push([row(123)]);await settle();
      positions={...pos,mark_stale:true};
      state();push([row(188)]);await settle();const paused=current();
      positions=pos;state();await settle();
      push([row(151)]);
      positions=null;receipt=[{...pos,t_out:tm(),time_out:seconds().slice(11),reason:'TARGET',exit:119,fill_exit:119,fill_out:'sweep',
        pnl_rs:18525,fees_rs:175,net_rs:18350}];
      state();await settle();const closed={...current(),receipt:ApexTrade.view().receipt?.rs};
      positions={...pos,t_in:tm(),trigger_t:tm()-.01,last:90,entry:90,best_prem:90,fill_entry:90};
      state();await settle();const again=current();
      push([row(201,3,1000)]);await settle();const preFill=current();
      push([row(95)]);await settle();const second=current();
      state({feed:'RECONNECTING'});push([row(202)]);await settle();const reconnect=current();
      state({feed_age_ms:60000});push([row(203)]);await settle();const delayed=current();
      state();push([row(97)]);await settle();const recovered=current();
      return {first,visible,direct,extremes,spreadOnly,pendingRefresh,scoreRace,repeated,replaced,rollbacks,trace,after,late,stale,olderState,rapid,offBand,unchanged,changed,freshHero,paused,
        closed,again,preFill,second,reconnect,delayed,recovered,frames,queued,timings,mixed,
        dom,quoteOnly,immediate:immediate.filter(Boolean).length,
        setter,heldLast,moving,socket:new URL(sockets.ticks.url).search,dependencies:document.scripts.length};
    },{count,trace:process.argv.includes('--trace'),heldLast:process.argv.includes('--held-last'),moving:process.argv.includes('--moving')});
    const stats=a=>{
      const b=a.slice().sort((x,y)=>x-y);
      return [.5,.95,.99,1].map(q=>+b[Math.ceil(b.length*q)-1].toFixed(3));
    };
    const {timings,frames,mixed,queued,dom,quoteOnly,setter,...rest}=result;
    const hash=createHash('sha256');
    for(const name of [...assets.keys()].sort())hash.update(name+'\0').update(assets.get(name));
    const record={label,served:assets.size,sourceHash:hash.digest('hex'),browser:browser.version(),errors,...rest,...(timings&&{count,width,percentiles:[50,95,99,100],domMs:stats(dom),tickOnlyDOMms:stats(quoteOnly),
      frameLatencyMs:stats(timings),frameCount:stats(frames),mixedMs:stats(mixed),handlerMs:stats(queued)})};
    if(setter?.length){record.firstSetterMs=stats(setter);record.written=setter.length;}
    if(process.argv.includes('--samples'))record.samples={timings,frames,queued,mixed,dom,quoteOnly,setter};
    console.log(JSON.stringify(record));
    assert.deepEqual(errors,[]);
    const board=(v,n,h,l)=>{
      assert.deepEqual([v.now,v.best,v.low],[n,h,l].map(x=>'₹'+x.toFixed(2)),JSON.stringify(v));
    };
    assert.ok(record.visible&&record.dependencies>=23&&record.first.status==='held');
    board(record.first,100,100,100);
    board(record.extremes,111,147,87);
    assert.match(record.extremes.label,/Bid 110\.90.*Ask 111\.10/);
    assert.equal(record.first.chance,record.extremes.chance,'price-only event restamped probability');
    if(label==='updated'){
      assert.equal(record.first.sold,'−₹1,234','975 at bid 99, entry 100 plus booked 50 and exit charges');
      assert.equal(record.extremes.saleLabel,'LAST FULL BID','changed bid cannot support the old sale');
      assert.equal(record.extremes.sold,record.first.sold,'last full-size sale remains visibly historical');
      assert.equal(record.preFill.sold,'—','a new purchase cannot inherit the last bid');
    }else assert.equal(record.extremes.sold,'—','last trade is not a full-size sale');
    assert.match(record.spreadOnly.label,/Bid 110\.75.*Ask 111\.25/);
    board(record.spreadOnly,111,147,87);
    assert.equal(record.spreadOnly.chance,record.extremes.chance);
    const last=110+(count-1)%18;
    for(const state of [record.after,record.late,record.stale])board(state,last,147,87);
    assert.equal(record.late.at,record.after.at);assert.equal(record.stale.at,record.after.at);
    board(record.olderState,135,147,87);board(record.rapid,121,148,86);
    board(record.offBand,123,148,86);
    board(record.changed,124,148,86);board(record.freshHero,124,148,86);
    board(record.paused,123,148,86);assert.equal(record.paused.live,'paused');
    assert.equal(record.closed.status,'sold');assert.equal(record.closed.receipt,18350);assert.equal(record.closed.now,null);
    for(const state of [record.again,record.preFill])board(state,90,90,90);
    board(record.second,95,95,90);
    if(label==='updated'){
      assert.equal(record.frameCount[3],1,'fresh tick needed more than one available frame');
      assert.equal(record.immediate,count,'direct price changes expected');
      assert.equal(record.rapid.matched,record.rapid.packets,'missed a direct update within a burst');
      assert.equal(record.direct.now,record.extremes.now);
      assert.deepEqual(record.pendingRefresh,{immediate:'₹113.00',mid:'₹113.00',final:'₹113.00'});
      assert.deepEqual(record.scoreRace,{direct:'₹115.00',afterView:'₹115.00',frame:'₹115.00'});
      assert.equal(record.repeated,'₹116.00');
      assert.equal(record.replaced,'₹117.00');
      assert.deepEqual(record.rollbacks,[]);
      board(record.unchanged,132,148,86);
      for(const v of [record.changed,record.freshHero])
        assert.doesNotMatch(v.label,/Bid 131\.90|Ask 132\.10/);
      for(const state of [record.reconnect,record.delayed]){
        board(state,95,95,90);assert.notEqual(state.live,'live');
      }
      board(record.recovered,97,97,90);assert.equal(record.recovered.live,'live');
      for(const k of ['high','low'])assert.ok(Math.abs(record.rapid[k+'Stamp']-record.rapid[k+'At'])<.002,
        'lost timestamp for intraframe '+k);
    }
    return record;
  }finally{await page.close();}
}
module.exports={fixture};
if(require.main===module)(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  try{
    const series=only?[true]:baseline?[true,false]:[false];
    if(process.argv.includes('--reverse'))series.reverse();
    for(const before of series)await run(browser,before?baseline:src,before?'baseline':'updated');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
