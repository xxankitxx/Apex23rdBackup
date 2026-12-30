'use strict';
// Offline page with the production scripts and the generated quote socket.
// No observer, server, broker session, stored market data or replay.
const assert=require('node:assert/strict'), path=require('node:path');
const {chromium}=require('playwright'),{fixture}=require('./live_price236.cjs');
const dir=path.resolve(__dirname,'../apex/static'), origin='http://127.0.0.1:43826';
async function check(browser){
  const errors=[],page=await browser.newPage({offline:true,viewport:{width:1440,height:1050}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(/(?:Error:|Exception:)/.test(m.text()))errors.push(m.text());});
  await page.route('**/*',r=>{
    const u=new URL(r.request().url());
    const f=u.pathname==='/'?'index.html':/^\/static\/[\w.-]+\.(js|css)$/.test(u.pathname)?path.basename(u.pathname):null;
    return f&&u.origin===origin?r.fulfill({path:path.join(dir,f)}):r.abort();
  });
  await page.addInitScript(fixture,10);
  await page.goto(origin);
  await page.waitForFunction(()=>window.fixture?.sockets.state?.onmessage&&window.ApexTrade&&window.ApexLiveCard);
  await page.evaluate(()=>{
    const {data,sockets}=window.fixture;
    const send=(kind,object)=>sockets[kind].onmessage({data:JSON.stringify(object)});
    const p={...data[0],t_in:Date.now()/1000-10,trigger_t:Date.now()/1000-11,src:'apex_edge',side:'CE',
      entry:100,last:105,qty:520,lots:8,true_fill:true,fill_in:'touch',fill_entry:100,buy_fee:48,
      max_hold_s:1800,dir:1,time_in:'10:09:50',g:{delta:.5},best_prem:105};
    window.sendSale=(bid,qty=650,fields={},replace=false)=>{
      const at=Date.now()/1000;
      if(replace)p.t_in=at-.01;
      const day='2026-12-30', now=new Date(Date.now()+19800000).toISOString().slice(0,19).replace('T',' ');
      send('state',{day,now,published_s:at,gateway_time_s:at,engine_age_ms:1,feed_age_ms:2,mode:'live',feed:'LIVE',
        phase:'CTS',champion:'conductor',w0:p.expiry,blackout:{on:false},health:{lag_s:.01},reconnects:0,
        lot_size:65,slice_limit:1755,spot:24952,spot_range:{age:.1},fut:25001,fut_ltp:25001,fut_age:.1,atm:25000,
        book:{capital:100000,capital_exact:100000},books:[],trades:[],pos:{...p},
        conductor:{policy:'pair',parallel:[],refused_n:0},voice:{books:[]},params:{},greek_age_s:.1,
        heroes:data.map(h=>({...h,age_s:.04,bid,ask:bid+.2,bqty:qty,aqty:1100,depth_bid:bid,
          depth_age_s:.06,depth_bqty:qty,ttq:10000,iv:14,delta:h.rr==='CE'?.5:-.5})),...fields});
      send('ticks',{v:12,gateway_time_s:Date.now()/1000,r:[[5,76,75,77,650,650,1,1000,10],[6,84,83,85,650,650,1,1000,10]]});
    };
    window.sendSale(105);
  });
  const read=()=>page.evaluate(async()=>{
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    const at=q=>document.querySelector(q)?.textContent;
    const sale='.lc-board li[data-k="sold"]';
    return {label:at('.lc-mlabel'),money:at('.lc-money .lc-rs'),why:at('.lc-estimate'),age:at('.lc-mtag'),
      tile:at(sale+' small'),price:at(sale+' b'),basis:at('.lc-md'),net:window.ApexInsights.view().sale?.net,
      strike:at('#topStrike'),model:at('#topModelStrike'),ce:at('#topCE'),pe:at('#topPE'),
      fit:document.documentElement.scrollWidth<=innerWidth&&[...document.querySelectorAll('.lc-money,.lc-estimate,.lc-rs')].every(el=>el.scrollWidth<=el.clientWidth+1),
      observer:!!window.ApexResearch,held:window.ApexTrade.view().status};
  });
  const snap=async name=>{
    if(process.env.SALE_SCREEN)await page.locator('.lc-money').screenshot({path:path.join(process.env.SALE_SCREEN,'sale-'+name+'.png'),animations:'disabled'});
  };
  const full=await read();
  assert.deepEqual(errors,[]);
  assert.equal(full.observer,false,'do not install observer scoring hooks in the page');
  assert.equal(full.label,'IF SOLD · AFTER FEES',JSON.stringify(full));
  const expected=520*105-(1.18*(20+520*105*.0003563)+520*105*.0015)-(520*100+48);
  assert.ok(Math.abs(full.net-expected)<.001,JSON.stringify(full));
  assert.equal(full.money,full.price);assert.ok(full.fit,JSON.stringify(full));
  assert.equal(full.strike,'24,950',JSON.stringify(full));assert.match(full.model,/25,000/);
  assert.deepEqual([full.ce,full.pe],['76.00','84.00']);
  await snap('fresh');
  const shifted=await page.evaluate(async()=>{
    const ladder=document.querySelector('#lad'), held=ladder.querySelector('.held');
    const marker=()=>ladder.querySelector('.k.atm')?.textContent;
    const before=marker();
    sendSale(105,650,{spot:25001});
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    const after=marker(), intact=!!held && held===ladder.querySelector('.held');
    const details=held?.querySelector('.meta')?.textContent;
    sendSale(105);
    return {before,after,intact,details};
  });
  assert.equal(shifted.before,'24950');assert.equal(shifted.after,'25000');
  assert.ok(shifted.intact,JSON.stringify(shifted));assert.match(shifted.details,/IV/);
  const paused=r=>{
    assert.equal(r.label,'LAST BID · AFTER FEES',JSON.stringify(r));assert.equal(r.tile,'LAST FULL BID');
    assert.equal(r.price,full.price);assert.equal(r.money,full.money);assert.equal(r.held,'held');
    assert.equal(r.net,null);assert.match(r.age,/PAST/);assert.match(r.why,/no live estimate/);
    assert.match(r.basis,/Prior fees/);assert.ok(r.fit,JSON.stringify(r));
  };
  // Top size drops, then comes back between two animation frames. The new
  // top does not certify the old depth even when its price has not moved.
  await page.evaluate(()=>{
    const tick=n=>[3,105,105,105.2,n,650,1,1000,1];
    fixture.sockets.ticks.onmessage({data:JSON.stringify({v:12,gateway_time_s:Date.now()/1000,
      r:[tick(650),tick(130),tick(650)]})});
  });
  const pulse=await read();
  assert.equal(pulse.tile,'LAST FULL BID',JSON.stringify(pulse));
  assert.equal(pulse.money,full.money);assert.match(pulse.age,/PAST/);
  await page.waitForTimeout(300);
  paused(await read());
  await page.evaluate(()=>sendSale(105));
  assert.equal((await read()).tile,'IF SOLD NOW');
  await page.evaluate(()=>sendSale(104,130));
  const short=await read();paused(short);assert.match(short.why,/130 of 520 visible/);await snap('partial');
  await page.evaluate(()=>sendSale(104,650,{blackout:{on:true,why:'feed silent',exits_ok:false}}));
  const blackout=await read();paused(blackout);assert.match(blackout.why,/Feed paused/);
  await page.setViewportSize({width:1000,height:1000});paused(await read());
  // Exceed both the old six-second cash cutoff and the old ten-second
  // formatter cutoff. No state or quote refresh during this interruption.
  await page.waitForTimeout(10500);
  const late=await read();paused(late);
  await page.evaluate(()=>sendSale(98));
  const back=await read();assert.equal(back.tile,'IF SOLD NOW',JSON.stringify(back));assert.ok(back.net<0);assert.equal(back.price,back.money);
  // Isolate a verified matching observer reply arriving between two state
  // updates. Do not wait for the next price, age timer or dashboard refresh.
  const lateReply=await page.evaluate(()=>{
    const panel=window.SessionPanel, {load,choose}=panel, get=window.ApexHeldSale;
    let complete,pack,ready=false;
    try {
      panel.load=(s,c,notify)=>{
        pack={at:s.published_s,analysis:{queue:get(s)}};
        complete=notify;
      };
      panel.choose=(s,f)=>ready?{...f,pack,sessionStamp:pack.at}:f;
      window.ApexHeldSale=()=>null;
      sendSale(97);
      const before=ApexInsights.view().sale.net;
      ready=true;
      complete(pack);
      return {before,after:ApexInsights.view().sale.net,expected:pack.analysis.queue.result.netRs,
        cash:document.querySelector('.lc-money .lc-rs').textContent};
    }finally{panel.load=load;panel.choose=choose;window.ApexHeldSale=get;}
  });
  assert.equal(lateReply.after,lateReply.expected,JSON.stringify(lateReply));
  assert.notEqual(lateReply.after,lateReply.before);assert.notEqual(lateReply.cash,back.money);
  await page.evaluate(()=>sendSale(99,650,{},true));
  const again=await read();assert.equal(again.price,'—');assert.doesNotMatch(again.label,/LAST/);
  await page.evaluate(()=>sendSale(99,650,{pos:null}));
  const flat=await read();assert.notEqual(flat.held,'held');assert.ok(!flat.price);assert.deepEqual(errors,[]);
  console.log(JSON.stringify({full,short,blackout:blackout.why,late:late.age,recovered:back.price,newPurchase:again.price,flat:flat.held,errors}));
}
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  try{await check(browser);}finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
