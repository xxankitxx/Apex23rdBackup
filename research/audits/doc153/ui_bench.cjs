// Local Chrome test. Replay generated state updates with varying prices, without a server.
const {chromium}=require("playwright"), fs=require("fs"), path=require("path");
const dir=process.argv[2], tag=process.argv[3], base=path.resolve("apex/static");
const file=(k)=>path.join(dir,tag+"-"+k);
const fixture=k=>JSON.parse(fs.readFileSync(path.join(dir,k+".json"),"utf8"));
const prior=process.argv[4];
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||"C:/Program Files/Google/Chrome/Application/chrome.exe",headless:true,args:["--disable-gpu"]});
 try{
 const page=await browser.newPage({viewport:{width:1440,height:900}});
 const issues=[];
 page.on("pageerror",e=>issues.push(e.message));
 page.on("console",m=>{if(/(?:Type|Range|Reference|Syntax)Error/.test(m.text()))issues.push(m.text().slice(0,150))});
 await page.route("**/*",r=>{
    const url=new URL(r.request().url()), f=path.resolve(base,url.pathname==="/"?"index.html":url.pathname.replace(/^\/static\//,""));
    const alt=prior&&path.join(prior,path.basename(f));
    return url.hostname==="synthetic.test"&&f.startsWith(base+path.sep)&&/\.(js|css|html)$/.test(f)&&fs.existsSync(f)?r.fulfill({path:alt&&fs.existsSync(alt)?alt:f}):r.fulfill({status:404,body:""});
 });
 await page.addInitScript(()=>{window.WebSocket=class {
    constructor(url){if(url.endsWith("/state"))window.channel=this; if(url.endsWith("/ticks"))window.tickSocket=this; setTimeout(()=>this.onopen?.(),10)}
    close(){} send(){}
 }});
 await page.goto("http://synthetic.test/");
 await page.evaluate(({flat,held})=>{
   window.benchPaint=(name,j)=>{
     const state=name==="held"?held:flat;
     state.feed_age_ms=state.engine_age_ms=5;
     state.fut=25242+j%9; state.spot=25232+j%11; state.fut_ltp=state.fut;
     state.now="2026-12-21 10:00:"+String(10+Math.floor(j/2)%50).padStart(2,"0");
     if(state.voice)state.voice.time=state.now.slice(11);
     if(state.pos){
       state.pos.last=101+j%7*.05; state.pos.hold_s=183+j*.5;
       const w=state.pos.win_chance;
       w.held_s=Math.floor(state.pos.hold_s);w.bid=state.pos.last-.05;w.p=73.1+j%7*.2;w.gain_pct=(w.bid/w.paid-1)*100;
     }
     window.channel.onmessage({data:JSON.stringify(state)});
   };
 },{flat:fixture("flat"),held:fixture("held")});
 const report={};
 for(const state of ["flat","held"]){
   await page.evaluate(s=>{window.scrollTo(0,0);window.benchPaint(s,0)},state);
   await page.waitForTimeout(400);
   await page.screenshot({path:file(state+".png")});
   report[state]=await page.evaluate(async name=>{
     const run=j=>{window.benchPaint(name,j); return document.body.offsetHeight};
     const frames=()=>new Promise(r=>requestAnimationFrame(r));
     for(let j=0;j<10;j++){await frames();run(j)}
     const obs=new MutationObserver(()=>{}), ms=[];
     obs.observe(document.body,{subtree:true,childList:true,characterData:true});
     let added=0,removed=0;
     for(let j=0;j<100;j++){
       await frames();
       const start=performance.now();
       run(j);
       ms.push(performance.now()-start);
       for(const x of obs.takeRecords()){added+=x.addedNodes.length;removed+=x.removedNodes.length}
     }
     obs.disconnect();ms.sort((a,b)=>a-b);
     return {p50:ms[49],p95:ms[94],mean:ms.reduce((a,b)=>a+b)/ms.length,added,removed};
   },state);
 }
 for(const w of [1920,1366,1024,768,390,360]){
   await page.setViewportSize({width:w,height:w===1366?768:900});
   await page.evaluate(()=>{window.scrollTo(0,0);window.benchPaint("held",0)});
   await page.waitForTimeout(180);
   await page.screenshot({path:file("top"+w+".png")});
   const overflow=await page.evaluate(()=>[".bar","#pos","#liveAccounts","#netForecast","body"].filter(k=>{
     const e=document.querySelector(k);return !e||e.scrollWidth>e.clientWidth+1;
   }));
   if(overflow.length)issues.push([w,overflow]);
 }
 if(!prior) await verify(page,issues);
 console.log(JSON.stringify({report,issues}));
 fs.writeFileSync(file("ui.json"),JSON.stringify({report,issues},null,2));
 if(issues.length)process.exitCode=1;
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});

async function verify(page,issues) {
 // Add a separate tick stream after the timed workload. Exercise the registry reload,
 // rapid ticks on the held option, changing positions, scrolling and quote recovery.
 const rows=[[0,"FUT"],[1,"SPOT"],[2,"OPT|2026-12-22|25200|CE"],[3,"OPT|2026-12-22|25200|PE"],
             [4,"OPT|2026-12-22|25250|CE"],[5,"OPT|2026-12-22|25250|PE"]];
 await page.route("**/api/instruments",r=>r.fulfill({json:{version:7,items:rows.map(([id,key])=>({id,key:"NIFTY|"+key}))}}));
 await page.evaluate(held=>{
   window.quote=(...ticks)=>window.tickSocket.onmessage({data:JSON.stringify({
     v:7,r:ticks.map(([id,x])=>[id,x,x-.05,x+.05,2600,1950,55000,100000,22])
   })});
   window.sample=held;
   window.show=s=>window.channel.onmessage({data:JSON.stringify({engine_age_ms:5,feed_age_ms:5,...s})});
   quote([0,25258.75]);
 },fixture("held"));
 await page.waitForFunction(()=>document.querySelector("#fut").textContent.includes("258.75"),null,{timeout:3000});
 await page.evaluate(()=>{
   sample.now="2026-12-21 10:03:26"; sample.vix=13.52; sample.vix_prev=13.2;
   show(sample);
   quote([2,110.65],[2,101.1],[4,78.45],[5,72.25],[1,25247.6]);
   show(sample);
 });
 await page.waitForTimeout(360);
 const read=async q=>(await page.locator(q).first().innerText()).trim();
 if(await read("#pospeak")!=="110.65"||await read("#poslast")!=="101.10")issues.push("tick high lost or last price wrong");
 if(await read("#atmce")!=="78.45"||await read("#atmpe")!=="72.25")issues.push("wrong ATM mapping");
 await page.evaluate(()=>{
   show(sample);
   quote([2,107]);
   const p={...sample.pos,id:3,rr:"PE",key:sample.pos.key.slice(0,-2)+"PE",time_in:"10:03:26",last:94.35};
   show({...sample,pos:p});
 });
 await page.waitForTimeout(360);
 if(await read("#poslast")!=="94.35")issues.push("old delayed quote overwrote new position");
 await page.evaluate(()=>{
   quote([2,101.1]); show(sample);
   const w=sample.pos.win_chance;
   window.historyNode=document.querySelector(".netRange");
   w.p=68.7; w.bid=100.25; w.age=.4; w.gain_pct=2.09; show(sample);
 });
 if(!await page.evaluate(()=>document.querySelector(".netRange")===historyNode&&
    document.querySelector(".netHeadline strong").innerText==="69%"&&
    document.querySelector(".netBid").innerText==="₹100.25"&&
    document.querySelector(".netAge").textContent.includes("0.4s")))issues.push("held update");
 await page.evaluate(()=>{
   const w=sample.pos.win_chance;
   show({...sample,pos:{...sample.pos,win_chance:{method:w.method,reason:"Stale or crossed quote"}}});
 });
 if(await read("#netForecast strong")!=="—"||await page.locator(".netRange").count())issues.push("estimate retained");
 await page.evaluate(x=>{
   sample.pos.win_chance=x.pos.win_chance;
   // A synthetic three-minute price path so the screenshot exercises the running chart.
   for(let j=0;j<=61;j++){
     const sec=23+j*3;
     const value=j===61?101.10:98.15+.046*j+.33*Math.sin(j/3)+.22*Math.sin(j*.95);
     quote([2,value]);
     show({...sample,now:"2026-12-21 10:"+String(Math.floor(sec/60)).padStart(2,"0")+":"+String(sec%60).padStart(2,"0")});
   }
   sample.pos.last=101.1; sample.pos.hold_s=183;
   show(sample); window.timer=setInterval(()=>{quote([0,25258.75],[4,78.45],[5,72.25]);show(sample)},400);
 },fixture("held"));
 for(const w of [1440,1366,1280,1024,820,768,719,390,360,320]){
   await page.setViewportSize({width:w,height:w===1366?768:900});
   await page.evaluate(()=>{window.scrollTo(0,0);show(sample)});
   await page.waitForTimeout(165);
   const fault=await page.evaluate(()=>{
     const bad=[".bar","#pos","#liveAccounts","#netForecast","body"].filter(k=>{
       const e=document.querySelector(k);return !e||e.scrollWidth>e.clientWidth+1;
     });
     for(const x of document.querySelectorAll(".jumps a, #snd")){
       const r=x.getBoundingClientRect();
       if(!r.width||!x.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))) bad.push(x.textContent);
     }
     return bad;
   });
   if(fault.length) issues.push([w,"with ticks",fault]);
   if([1440,1366,390].includes(w))await page.screenshot({path:file("ticks"+w+".png")});
 }
 await page.setViewportSize({width:1366,height:768});
 for(const href of ["#liveAccounts","#voicecard","#fcsec","#sessionTrades","#posband"]){
   await page.locator('.jumps [href="'+href+'"]').click({timeout:2000});
   await page.waitForTimeout(180);
   const visible=await page.evaluate(k=>{
      const r=document.querySelector(k).getBoundingClientRect();
      return r.top>=document.querySelector(".bar").getBoundingClientRect().bottom-1 && r.top<innerHeight;
   },href);
   if(!visible)issues.push(["anchor",href]);
 }
 await page.evaluate(()=>{
   clearInterval(window.timer);
   window.drawn={};
   for(const cv of document.querySelectorAll("#tri,#futline,#swline,#oi")){
     const c=cv.getContext("2d"), clear=c.clearRect.bind(c);
     c.clearRect=(...args)=>{drawn[cv.id]=(drawn[cv.id]||0)+1;clear(...args)};
   }
   show(sample);
 });
 await page.waitForTimeout(140);
 if(await page.evaluate(()=>Object.keys(drawn).length))issues.push("drew chart outside viewport");
 for(const id of ["tri","futline","swline","oi"]){
   await page.evaluate(id=>document.getElementById(id).scrollIntoView({block:"center"}),id);
   await page.waitForTimeout(180);
   if(!await page.evaluate(id=>drawn[id]>0,id))issues.push(["chart failed to refresh",id]);
 }
}
