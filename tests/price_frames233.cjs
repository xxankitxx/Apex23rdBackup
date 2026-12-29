'use strict';
// Offline Chromium. Inject generated state/quotes at the dashboard interfaces.
// No application server, live websocket connection, broker or tape.
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict');
const {chromium}=require('playwright');
const src=path.join(__dirname,'../apex/static');
const read=name=>fs.readFileSync(path.join(src,name),'utf8');
const extended=process.argv.includes('--compare');
const count=extended?1200:120;
const script=(name,before)=>before&&['app.js','live-card.js','score-trail.js'].includes(name)?
  require('node:child_process').execFileSync('git',['show','bd7edda3c7ead250bd420ace54fd0075ee794f14:apex/static/'+name],{encoding:'utf8'}):read(name);
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  async function run(before){
    const page=await browser.newPage({offline:true,reducedMotion:'reduce',viewport:{width:1366,height:1000}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const html=read('index.html').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')
      .replace(/<link[^>]*href="\/static\/([^"]+\.css)"[^>]*>/g,(_,f)=>'<style>'+read(f)+'</style>')
      .replace(/<link[^>]*>/g,'');
    await page.setContent(html);
    await page.evaluate(()=>{
      window.sockets={};
      const storage=new Map([['apex.scoreTrail.v2',JSON.stringify({v:2,key:'old',b:Array(400).fill([1,2,3,4,5,6])})],
        ['apex.liveCard.v1',JSON.stringify({key:'old'})]]);
      window.historyReads=0;
      Object.defineProperty(window,'localStorage',{value:{
        getItem(k){if(k==='apex.scoreTrail.v2'||k==='apex.liveCard.v1')historyReads++;return storage.get(k)??null;},
        setItem(k,v){storage.set(k,v);},removeItem(k){storage.delete(k);}
      }});
      window.WebSocket=class{constructor(url){window.sockets[url.includes('/ws/ticks')?'ticks':'state']=this;this.url=url;}};
      window.item={id:3,key:'NIFTY|OPT|2026-12-31|25000|CE'};
      window.fetch=async url=>({ok:url==='/api/instruments',json:async()=>({items:[item],version:12})});
      window.frames233=[];window.requestAnimationFrame=f=>frames233.push(f);
      window.step233=()=>frames233.splice(0).forEach(f=>f(performance.now()));
      window.setInterval=()=>1;window.setTimeout=()=>1;
      window.stamp=Date.parse('2026-12-30T10:10:00+05:30');Date.now=()=>window.stamp;
      window.ApexInsights={view:()=>null};
    });
    for(const file of ['score-trail.js','book-names.js','app.js','live-card.js'])await page.addScriptTag({content:script(file,before)});
    const result=await page.evaluate(count=>{
      const time=Date.now()/1000, p={...item,rr:'CE',strike:25000,expiry:'2026-12-31',src:'apex_edge',
        t_in:time-5,trigger_t:time-6,side:'CE',entry:100,last:100,best_prem:100,qty:975,lots:15,hold_s:5,
        max_hold_s:1800,dir:1,time_in:'10:09:55',g:{delta:.5}};
      const state={pos:p,day:'2026-12-30',now:'2026-12-30 10:10:00',w0:p.expiry,spot:25000,atm:25000,
        mode:'live',published_s:time,phase:'CTS',feed:'LIVE',champion:'conductor',blackout:{on:false},
        conductor:{policy:'pair',parallel:[],refused_n:0},voice:{books:[]},book:{},trades:[],heroes:[]};
      const setup=new Function('x','S=x;live.sourceSeen=live.at=Date.now();live.feedAge=0;REGV=12;INST[3]=window.item;return window.ApexTrade.refresh();');
      const tile=k=>document.querySelector('#liveCard .lc-board li[data-k="'+k+'"] b')?.textContent;
      const tick=(px,age=1)=>sockets.ticks.onmessage({data:JSON.stringify({v:12,r:[[3,px,px-.1,px+.1,650,650,1000,200,age]]})});
      ApexLiveCard.start();setup(state);step233();step233();
      const first=tile('now'),frames=[],durations=[];
      window.historyReads=0;
      for(let n=0;n<count;n++){
        window.stamp+=16;
        const last=110+n%24;
        const start=performance.now();
        if(!n){tick(147);tick(87);}
        tick(last);
        let f=0;
        do{step233();f++;}while(!tile('now')?.includes(last.toFixed(2))&&f<4);
        durations.push(performance.now()-start);frames.push(f);
      }
      const high=tile('best'),low=tile('low'),now=tile('now'),reads=window.historyReads;
      window.stamp+=10;tick(118,1);step233();step233();
      window.stamp+=10;
      // A new publication with an older quote must not undo the tick.
      setup({...state,published_s:Date.now()/1000,pos:{...p,last:103},heroes:[{...item,rr:p.rr,strike:p.strike,age_s:.2}]});
      step233();step233();const afterState=tile('now');
      tick(18,400);step233();step233();const afterLate=tile('now');
      // Pending frame on the old purchase cannot leak into the next position.
      window.stamp+=20;tick(156);
      setup({...state,pos:null});step233();step233();const exit=ApexTrade.view().status;
      const newTrade=setup({...state,published_s:Date.now()/1000,pos:{...p,t_in:Date.now()/1000,entry:90,last:90,best_prem:90}});
      step233();step233();
      durations.sort((a,b)=>a-b);
      return {fast:sockets.ticks.url.includes('fast=1'),first,high,low,now,afterState,afterLate,exit,
        next:tile('now'),nextHigh:newTrade.premiumHigh,frames:frames.length,min:Math.min(...frames),
        max:Math.max(...frames),historyReads:reads,
        synchronousMs:[.5,.95,.99].map(p=>+durations[Math.ceil(p*count)-1].toFixed(2))};
    },count);
    await page.close();
    console.log(JSON.stringify(result));assert.deepEqual(errors,[]);
    assert.equal(result.frames,count);assert.equal(result.max,before?2:1);assert.equal(result.min,result.max);
    if(before){
      assert.equal(result.historyReads,3*count);assert.equal(result.afterState,'₹103.00');return;
    }
    assert.equal(result.historyReads,0);
    assert.equal(result.fast,true);
    assert.deepEqual([result.first,result.high,result.low,result.now],['₹100.00','₹147.00','₹87.00','₹133.00']);
    assert.equal(result.afterState,'₹118.00');assert.equal(result.afterLate,'₹118.00');
    assert.notEqual(result.exit,'held');assert.equal(result.next,'₹90.00');assert.equal(result.nextHigh,90);
  }
  try{
    for(const before of extended?[false,true,true,false]:[process.env.APEX_PRICE_COMPARE_BASE==='1'])await run(before);
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
