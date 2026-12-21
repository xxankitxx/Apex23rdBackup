'use strict';
const {chromium}=require('playwright');
const path=require('path'),{pathToFileURL}=require('url');
const assert=require('node:assert/strict');
const url=pathToFileURL(path.resolve(__dirname,'../../output/design/Apex_Seven_Ideas.html')).href;
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_BIN||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu']});
 const issues=[],timing=[];
 let visits=0,statechecks=0;
 try{
  const p=await browser.newPage({reducedMotion:'reduce'});
  p.setDefaultTimeout(3500);
  p.on('pageerror',e=>issues.push(String(e)));
  p.on('console',m=>{if(m.type()==='error')issues.push(m.text().slice(0,140))});
  p.on('request',r=>{if(!r.url().startsWith('file:'))issues.push('external request '+r.url())});
  await p.goto(url);
  const links=await p.locator('#all a').evaluateAll(els=>els.map(a=>a.hash));
  assert.equal(links.length,new Set(links).size);
  const sizes=[[1366,768],[1440,900],[1280,720],[1024,768],[840,900],[768,1024],[630,780],[390,844],[360,800],[320,680]];
  for(const [width,height] of sizes){
   await p.setViewportSize({width,height});
   await p.waitForTimeout(60);
   for (let [scenario,score] of Object.entries({strong:'+66',weak:'−59',flat:'+51',quiet:'0',stale:'—',mixed:'+21'})){
    await p.selectOption('#mode',scenario);
    const errs=await p.evaluate(()=>{
      const errors=[],w=document.documentElement.clientWidth;
      if(document.documentElement.scrollWidth>w+1)errors.push('body overflow');
      for(const a of document.querySelectorAll('.tile,article,h1,h2,h3,.row,.nav,.bar,.strip>div,select,.level,button,.metric,.all,.mini>div,.tile small,.badge,.pill')){
       if(!a.offsetWidth)continue;
       if(a.scrollWidth>a.clientWidth+3&&a.clientWidth>0)errors.push(a.className+' over by '+(a.scrollWidth-a.clientWidth)+' '+a.textContent.trim().slice(0,20));
      }
      const ids=[...document.querySelectorAll('[id]')].map(a=>a.id);
      if(new Set(ids).size!==ids.length)errors.push('duplicate id');
      if(document.querySelectorAll('#tiles a').length!==6)errors.push('missing reading');
      const path=document.querySelector('#trace polyline');
      if(path&&getComputedStyle(path).stroke==='none')errors.push('invisible line');
      return errors;
    });
    const label=await p.locator('#score').innerText();
    if(score!==label)errs.push('score '+label+' expected '+score);
    if(errs.length)issues.push([width,scenario,...errs]);statechecks++;
   }
   if(![1366,390].includes(width))continue;
   for(const id of links){
     await p.click('#openMenu');await p.click('#all a[href="'+id+'"]');
     await p.waitForFunction(id=>location.hash===id,id);
     await p.waitForTimeout(35);
     const [y,h,menuClosed,focused]=await p.evaluate(id=>[document.querySelector(id).getBoundingClientRect().y,document.querySelector('header').offsetHeight,document.querySelector('#all').hidden,document.activeElement.id],id);
     if(y<h-1||y>height-30||!menuClosed||focused!==id.slice(1))issues.push([width,id,y,h,menuClosed,focused]);
     visits++;
   }
   await p.goBack();await p.waitForTimeout(65);assert.equal(new URL(p.url()).hash,'#sessionTrades');
   await p.goForward();await p.waitForTimeout(65);assert.equal(new URL(p.url()).hash,'#trade-review');
   await p.locator('#openMenu').focus();await p.keyboard.press('Enter');await p.keyboard.press('Tab');
   assert(await p.locator('#all a').first().evaluate(el=>el===document.activeElement));await p.keyboard.press('Escape');
   assert(await p.locator('#all').isHidden());assert(await p.locator('#openMenu').evaluate(el=>el===document.activeElement));
   const grades=()=>p.locator('.review h3').allTextContents();const before=await grades();
   await p.click('#reveal');assert.equal(await p.locator('.outcome:visible').count(),4);assert.deepEqual(await grades(),before);
   await p.click('#reveal');assert.equal(await p.locator('.outcome:visible').count(),0);
   await p.click('[data-result="1"]');assert.equal(await p.locator('.outcome:visible').count(),1);await p.click('[data-result="1"]');
   for (const name of ['ce','pe','fut']){
     await p.click('[data-map="'+name+'"]');assert.equal(await p.locator('#ladder .level').count(),7);
     assert.equal(await p.innerText('#score'),'+21');
   }
   await p.click('#ledger summary');assert(await p.locator('#formula').isVisible());
   assert.match(await p.innerText('#labResult'),/^\+21 · Mixed/);
   await p.click('#echo');assert.match(await p.innerText('#labResult'),/^\+21 · Mixed/);
   await p.locator('#slider2').evaluate(el=>{el.value='70';el.dispatchEvent(new Event('input',{bubbles:true}))});
   assert.match(await p.innerText('#labResult'),/^\+66 · Well supported/);
   await p.click('#pending');assert.match(await p.innerText('#labResult'),/^\+66 · Mixed/);
   await p.locator('#controls input[type=checkbox]').nth(2).click();
   assert.match(await p.innerText('#labResult'),/Insufficient evidence/);
   assert.equal(await p.innerText('#score'),'+21');await p.click('#resetLab');
   assert.match(await p.innerText('#labResult'),/^\+21 · Mixed/);
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
   await p.click('#ledger summary');
   for(const btn of await p.locator('[data-zone]').all()){
     await btn.click();assert.equal(await btn.getAttribute('aria-pressed'),'true');
     assert((await p.innerText('#zoneNote')).startsWith(await btn.locator('b').first().innerText()));
   }
   assert(await p.locator('#gapGraph svg').isVisible());
   await p.selectOption('#mode','flat');await p.click('#compare summary');
   assert.match(await p.innerText('#compareBreakdown'),/−26/);
   assert.match(await p.innerText('#compareBreakdown'),/\+51/);
   await p.selectOption('#mode','mixed');
   await p.click('.tile[href="#flow"]');assert.equal(new URL(p.url()).hash,'#flow');
   await p.goto(url+'?test='+width+'#seller-pressure');
   await p.waitForTimeout(100);assert(await p.locator('#seller-pressure').evaluate(a=>a.getBoundingClientRect().top>=document.querySelector('header').offsetHeight));
   const stats=await p.evaluate(()=>{
    const ts=[],el=document.getElementById('mode');
    for(let i=0;i<66;i++){
     el.selectedIndex=i%6;const start=performance.now();el.dispatchEvent(new Event('change'));void document.documentElement.scrollHeight;
     if(i>=6)ts.push(performance.now()-start);
    }
    ts.sort((a,b)=>a-b);return {median:ts[29],p95:ts[56],max:ts[59]};
   });timing.push({width,...stats});
   await p.goto(url+'?start='+width);
  }
  console.log(JSON.stringify({statechecks,visits,timing,errors:issues.length,issues:issues.slice(0,14)},null,2));
  if(issues.length)process.exitCode=1;
 }finally{await browser.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1});
