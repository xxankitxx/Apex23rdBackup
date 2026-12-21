const fs=require("fs"), path=require("path"), {chromium}=require("playwright");
const dir=process.argv[2], tag=process.argv[3]||'ui', base=path.resolve('apex/static');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 try {
 const page=await browser.newPage({viewport:{width:1440,height:1080}});
 const issues=[];
 page.on("pageerror",e=>issues.push(e.message));
 page.on("console",m=>{if(m.text().match(/(TypeError|ReferenceError|SyntaxError)/))issues.push(m.text().slice(0,160))});
 await page.route("**/*",async r=>{
   const url=new URL(r.request().url()), name=url.pathname==="/"?"index.html":url.pathname.replace(/^\/static\//,"");
   const file=path.resolve(base,name);
   if(url.hostname==="fixture.test" && file.startsWith(base+path.sep) && /\.(js|css|html)$/.test(file) && fs.existsSync(file))return r.fulfill({path:file});
   return r.fulfill({status:404,body:""});
 });
 await page.addInitScript(()=>{
   window.WebSocket=class {
    constructor(url){if(url.endsWith('/state'))window.testSocket=this;setTimeout(()=>this.onopen?.(),10)}
    close(){} send(){}
   }
 });
 await page.goto("http://fixture.test/");
 const load=x=>JSON.parse(fs.readFileSync(path.join(dir,x+'.json'),'utf8'));
 const paint=async state=>{
   await page.evaluate(s=>{window.testFeed=()=>window.testSocket.onmessage({data:JSON.stringify({engine_age_ms:10,feed_age_ms:10,...s})});window.testFeed();if(!window.fixtureTimer)window.fixtureTimer=setInterval(()=>window.testFeed(),300)},state);
   await page.waitForTimeout(320);
 };
 const shot=async (el,label)=>{
   await page.locator(el).first().screenshot({path:path.join(dir,tag+'-'+label+'.png'),timeout:4000});
 };
 await paint(load("flat"));
 if(await page.locator(".summitAccount").count()!==4)issues.push("four accounts missing");
 await page.screenshot({path:path.join(dir,tag+"-flat.png")});
 await shot("#liveAccounts","accounts");
 await paint(load("entry"));
 if(!(await page.locator("#netForecast").innerText()).includes("Entry reference"))issues.push("first minute reference missing");
 await shot(".pb-hud","entry");
 await paint(load("held"));
 await page.waitForTimeout(1100);
 if(await page.locator("#spotsub").innerText().then(x=>x.includes("100.00%"))) issues.push("false index crash");
 if(!await page.locator("#netForecast").innerText().then(x=>x.includes("Updated on bid"))) issues.push("missing held estimate");
 await page.locator(".netDetail summary").first().click();
 await paint(load("held"));
 if(!await page.locator(".netDetail").first().evaluate(el=>el.open)) issues.push("lost details focus");
 if(load("held").pos.entry_model.action==="keep" && !(await page.locator(".netDetail").first().innerText()).includes("three-minute scenarios"))issues.push("missing entry scenarios");
 await page.locator(".netDetail summary").first().click();
 await page.mouse.move(0,0);
 await shot(".pb-hud","held");
 await shot("#pos","trade");
 for(const w of [1440,1024,768,390]){
  await page.setViewportSize({width:w,height:950});
  await page.waitForTimeout(250);
  const sizes=await page.evaluate(()=>[".pb-hud","#liveAccounts","#pos","body"].map(k=>{let e=document.querySelector(k);return [e.clientWidth,e.scrollWidth,e.clientHeight]}));
  console.log(w,JSON.stringify(sizes));
  if(sizes.some(([client,scroll])=>scroll>client))issues.push("overflow at "+w);
  if(sizes.some(([client,scroll])=>scroll>client))console.log("overflow",await page.evaluate(()=>{
    const parent=document.querySelector("#pos");
    return [...parent.querySelectorAll("*")].filter(e=>e.getBoundingClientRect().right>parent.getBoundingClientRect().right+.1).map(e=>e.className).slice(0,7);
  }));
  if(w===390)await shot(".pb-hud","mobile");
 }
 await page.setViewportSize({width:1240,height:950});
 const stale=load("stale");
 await paint(stale);
 await page.waitForTimeout(1050);
 if((await page.locator("#netForecast .netHeadline strong").innerText())!=="—")issues.push("retained old estimate");
 await page.locator(".pb-hud").first().evaluate(e=>e.scrollIntoView({block:"center"}));
 await shot(".pb-hud","stale");
 const missing=load("held");
 missing.conductor.parallel[2].active=false;
 await paint(missing);
 if(!(await page.locator("#liveAccounts").innerText()).includes("Unavailable"))issues.push("missing comparison looks flat");
 for(const field of ["feed_age_ms","engine_age_ms"]){
   await paint({...load("held"),mode:"live",[field]:6000});
   if(await page.locator("#netForecast").isVisible())issues.push("old forecast visible on "+field);
   const oneFrame=await page.evaluate(data=>{
     window.testSocket.onmessage({data:JSON.stringify({...data,engine_age_ms:10,feed_age_ms:10})});
     return document.querySelector("#netForecast strong")?.innerText;
   },stale);
   if(oneFrame!=="—")issues.push("reused previous estimate on first reconnect frame "+field);
   await paint(load("held"));
   if(!(await page.locator("#netForecast").isVisible()))issues.push("no recovery after "+field);
 }
 await paint(load("flat"));
 if(await page.locator("#netForecast").count())issues.push("position remained after closing");
 console.log("issues",issues.slice(0,6));
 if(issues.length)process.exitCode=1;
 } finally {await browser.close()}
})().catch(e=>{console.error(String(e).slice(0,550));process.exitCode=1});
