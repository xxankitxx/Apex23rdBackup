'use strict';
// Generated held positions only. The application scripts and Chromium DOM are real.
// With --compare, run the identical test against Git 19acc0ff without checking it out.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const {fixture}=require('./live_price236.cjs'),{chromium}=require('playwright');
const root=path.resolve(__dirname,'..'), dir=path.join(root,'apex/static'), origin='http://127.0.0.1:43826';
const compare=process.argv.includes('--compare');
const baseline=new Map();
if(compare)for(const file of ['app.js','insight-model.js','insight-research.js','insights.js','live-card.js','live-card.css','dashboard-health.js']){
  baseline.set(file,execFileSync('git',['show','19acc0ff:apex/static/'+file],{cwd:root}));
}
async function run(browser,n,before){
  const errors=[],page=await browser.newPage({offline:true,viewport:{width:1440,height:1050}});
  try{
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(/(?:Error:|Exception:)/.test(m.text()))errors.push(m.text());});
    await page.route('**/*',r=>{
      const url=new URL(r.request().url()),file=url.pathname==='/'?'index.html':
        /^\/static\/[\w.-]+\.(js|css)$/.test(url.pathname)?path.basename(url.pathname):null;
      if(!file||url.origin!==origin)return r.abort();
      if(before&&baseline.has(file))return r.fulfill({contentType:file.endsWith('.js')?'text/javascript':'text/css',body:baseline.get(file)});
      return r.fulfill({path:path.join(dir,file)});
    });
    await page.addInitScript(fixture,n);
    await page.goto(origin);
    await page.waitForFunction(()=>window.fixture?.sockets.state?.onmessage&&window.ApexLiveCard&&window.ApexTrade);
    const result=await page.evaluate(async before=>{
      const {data,sockets}=fixture,wire=sockets.ticks,hints=[];
      wire.send=x=>hints.push(x);
      const frame=()=>new Promise(r=>requestAnimationFrame(r)),wait=ms=>new Promise(r=>setTimeout(r,ms));
      const time=()=>Date.now()/1000,send=(kind,value)=>sockets[kind].onmessage({data:JSON.stringify(value)});
      const p={...data[0],src:'apex_edge',side:'CE',entry:100,t_in:time()-8,trigger_t:time()-9,
        time_in:'10:09:52',qty:520,lots:8,hold_s:8,dir:1,best_prem:105,last:105,g:{delta:.5},
        max_hold_s:1800,true_fill:true,fill_entry:100,fill_in:'sweep',buy_fee:48,win_chance:{p_show:57,age:1}};
      const publish=(changes={})=>{
        const t=time();
        send('state',{day:'2026-12-30',now:new Date(Date.now()+19800000).toISOString().slice(0,19).replace('T',' '),
          published_s:t,gateway_time_s:t,engine_age_ms:1,feed_age_ms:1,mode:'live',feed:'LIVE',phase:'CTS',
          champion:'conductor',pos:{...p},book:{capital:100000,capital_exact:100000},books:[],trades:[],
          w0:p.expiry,lot_size:65,slice_limit:1755,spot:24985,fut:25001,fut_ltp:25001,fut_age:.1,atm:25000,
          blackout:{on:false,gaps_today:0},health:{lag_s:.01},reconnects:0,voice:{books:[]},
          conductor:{policy:'pair',parallel:[],refused_n:0},greek_age_s:.1,params:{},
          heroes:data.map(h=>({...h,age_s:.4,depth_age_s:.4,bid:105,ask:105.2,depth_bid:105,bqty:650,
            depth_bqty:650,aqty:1700,ttq:10000,iv:14,delta:h.rr==='CE'?.5:-.5})),...changes});
      };
      const sel=s=>document.querySelector('#liveCard '+s),money=sel('.lc-money .lc-rs');
      const get=s=>sel(s)?.textContent;
      const read=()=>({money:money.textContent,tile:get('li[data-k="sold"] b'),basis:get('.lc-mlabel'),
        now:get('li[data-k="now"] b'),mark:get('.lc-mc'),tag:get('.lc-mtag'),detail:get('.lc-estimate')});
      function packet(bid,{ltp=bid+.1,units=650,bids=[[bid,units]],asks=[[bid+.2,650]],
                           stamp=time()-.001,depth=time()-.0005,id=3,wide=false}={}){
        const t=time(),r=wide?data.slice(1).map((h,i)=>[h.id,50+i,49+i,51+i,650,650,2,100,1]):[];
        r.push([3,ltp,bid,bid+.2,units,650,2,100,(t-stamp)*1000]);
        send('ticks',{v:12,gateway_time_s:t,r,held:{id,quote_s:stamp,depth_s:depth,bids,asks}});
      }
      const expected=gross=>{
        const net=Math.round(gross-(1.18*(20*Math.ceil(p.qty/1755)+gross*.0003563)+gross*.0015)-p.qty*100-48);
        return (net>0?'+':net<0?'−':'')+'₹'+Math.abs(net).toLocaleString('en-IN');
      };
      publish();send('ticks',{v:12,gateway_time_s:time(),r:[]});
      await frame();await frame();await frame();await frame();
      const initial=read(),samples=[],render=[],count=40,slow=[];
      const traces=[];
      if(PerformanceObserver.supportedEntryTypes.includes('long-animation-frame'))
        new PerformanceObserver(list=>{
          for(const entry of list.getEntries())traces.push({start:entry.startTime,duration:entry.duration,
            render:Math.round(entry.startTime+entry.duration-entry.renderStart),
            scripts:entry.scripts.map(s=>[s.invoker,s.sourceFunctionName,pathName(s.sourceURL),
              s.sourceCharPosition,Math.round(s.duration),Math.round(s.forcedStyleAndLayoutDuration)])});
        }).observe({type:'long-animation-frame'});
      function pathName(s){return s?.split('/').pop();}
      let sync=0,next=0,ok=0,rolled=0;
      const rule=ApexEvidence.saleLine;
      let failure;
      ApexEvidence.saleLine=(...args)=>{
        const out=rule(...args);
        if(args[5]?.book&&out.view?.state!=='live')failure={now:args[3],sample:args[5],decision:out.keep};
        return out;
      };
      const err=(stage,got,want)=>{throw Error(JSON.stringify({stage,got,want,hints,failure}));};
      const check=(stage,want)=>{const x=read();if(x.money!==want||x.tile!==want||x.basis!=='IF SOLD · AFTER FEES')err(stage,x,want);};
      const past=stage=>{const x=read();if(x.basis!=='LAST BID · AFTER FEES'||x.tile!==x.money||!x.tag.includes('PAST'))err(stage,x,'historical');};
      if(!before&&hints.at(-1)!=='held:12:3')err('hint',hints,'held:12:3');
      const desc=Object.getOwnPropertyDescriptor(Node.prototype,'textContent');
      let want='',got=null;
      Object.defineProperty(money,'textContent',{configurable:true,get:desc.get,set(x){
        desc.set.call(this,x);
        if(x===want&&got===null)got=performance.now();
        else if(x!==want&&got!==null)rolled++;
      }});
      for(let i=0;i<count;i++){
        await wait(2+i%5);
        const bid=95+(i%15),sweep=i%2===1;
        const units=sweep?130:650, bids=sweep?[[bid,130],[bid-.5,195],[bid-1,325]]:[[bid,650]];
        want=expected(bid*520-(sweep?292.5:0));got=null;
        const start=performance.now();
        packet(bid,{units,bids,wide:true});
        const x=read();
        if(x.money===want&&x.tile===want&&x.basis==='IF SOLD · AFTER FEES')sync++;
        if(!before)check('at packet '+i,want);
        if(got!==null)samples.push(got-start);
        if(i%6===0)document.dispatchEvent(new CustomEvent('apex:view',{detail:ApexInsights.view()}));
        if(i%10===5)publish();
        if(!before)check('after racing refresh '+i,want);
        await frame();
        if(read().money===want)next++;
        if(!before)check('first frame '+i,want);
        const duration=performance.now()-start;
        render.push(duration);
        if(duration>50)slow.push([i,start,duration]);
        if(read().now==='₹'+(bid+.1).toFixed(2))ok++;
      }
      delete money.textContent;
      const stats=arr=>{arr.sort((a,b)=>a-b);return arr.length?[.5,.95,1].map(p=>+arr[Math.ceil(arr.length*p)-1].toFixed(3)):[];};
      const timing={count,nowCorrect:ok,sync,firstFrame:next,rollback:rolled,headlineDomMs:stats(samples),frameMs:stats(render),slow,traces};
      if(before)return {timing};
      if(rolled)err('rollback',rolled,0);
      await wait(5);
      const quote=time()-.002;
      packet(107,{stamp:quote,units:130,bids:[[107,130],[106,650]]});
      check('sweep',expected(107*520-390));
      const a=read();await wait(5);
      packet(107,{stamp:quote,units:130,bids:[[107,130],[105,650]]});
      check('depth moved under unchanged LTP',expected(107*520-780));
      const b=read();await frame();
      check('depth persisted',expected(107*520-780));
      packet(107,{stamp:quote,depth:quote,units:130,bids:[[107,130],[104,650]]});
      check('delayed depth cannot rewind held mark',expected(107*520-780));
      const chance=ApexTrade.view().chance?.at;
      await wait(5);
      packet(107,{stamp:quote,units:130,bids:[[107,130]]});
      past('partial depth');
      await frame();past('partial persists');
      await wait(5);
      packet(108,{bids:[[108,130],[109,500]]});past('invalid ladder');
      await wait(5);
      packet(109,{depth:time()-4});past('expired depth');
      await wait(5);
      packet(110,{depth:time()+1});past('future depth');
      await wait(5);
      packet(111);check('restored',expected(111*520));
      const oldMark=read().mark;await wait(5);
      packet(111,{ltp:114});check('unchanged executable price',expected(111*520));
      if(read().mark===oldMark)err('LTP unchanged',read(),oldMark);
      const final=read();
      if(ApexTrade.view().chance?.at!==chance)err('refreshed probability',ApexTrade.view().chance?.at,chance);
      await wait(5);packet(112,{id:4});await frame();past('unrelated ladder');
      await wait(5);
      packet(113);check('realigned',expected(113*520));
      document.getElementById('proofDetails').open=true;
      await frame();await frame();await wait(45);
      const health=document.getElementById('proofBody').textContent.match(/LIVE price updates in this tab[^\n]+/)?.[0];
      if(!health||!(/full bids [1-9]/.test(health))||!(/dated bids [1-9]/.test(health)))err('cash update audit',health,'measured');
      publish({blackout:{on:true,exits_ok:false}});await frame();await frame();
      packet(114);past('blackout');
      publish({pos:null});await frame();await frame();packet(116);
      if(hints.at(-1)!=='held:12:-1'||read().tile)err('exit',read(),hints);
      p.t_in=time();publish();await frame();await frame();
      if(read().money===final.money||read().basis.includes('LAST BID'))err('reentry',read(),'different purchase');
      packet(115,{depth:p.t_in-1});await frame();
      if(read().basis.includes('LAST BID')||read().money===expected(115*520))err('pre-fill depth',read(),'unknown');
      return {timing,initial,depthOnly:[a.money,b.money],mark:final.mark,hints,health};
    },before);
    assert.deepEqual(errors,[]);
    if(!before)assert.equal(result.timing.nowCorrect,result.timing.count);
    console.log(JSON.stringify({options:n,source:before?'19acc0ff':'workspace',...result}));
  }finally{await page.close();}
}
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  try{for(const width of [8,150])for(const before of compare?[true,false]:[false])await run(browser,width,before);}
  finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
