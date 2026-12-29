'use strict';
// Browser integration for the live card fixture. No socket, order, or recorded input.
const assert=require('node:assert/strict');
module.exports=async (page,read)=>{
  const js=read('insights.js'), app=read('app.js');
  const levels=js.slice(js.indexOf('let srLocal='),js.indexOf('function signalSummary('));
  const resize=app.slice(app.indexOf('const bar = document.querySelector("header.bar")'),app.indexOf('// The links at the top:'));
  for(const file of ['insight-extremes.js','sr-history.js','sr-view.js','sr-paper-view.js'])
    await page.addScriptTag({content:read(file)});
  await page.addScriptTag({content:resize});
  const proof=await page.evaluate(levels=>{
    const el=id=>document.getElementById(id), store=new Map(), storage={
      getItem:k=>store.get(k),setItem:(k,v)=>store.set(k,v)};
    let now, saved, paper, paused=false;
    const side={...Object.fromEntries(['ApexExtremes','ApexSRHistory','ApexSRView','ApexSRPaperView'].map(k=>[k,window[k]])),
      SessionPanel:{dayHistory:()=>saved,dayPaper:()=>paper}};
    const reset=()=>new Function('window','el','set','tag','esc','clockNow','sessionStorage',
      'let paused=false;'+levels+';return (s,a,p)=>{paused=p;dayLevels(s,a);saveRecentSR(true);}')(side,el,
       (e,h)=>e.innerHTML=h, (n,t)=>'<b class="ins-'+(n>0?'up':'down')+'">'+t+'</b>',String,()=>now,storage);
    let run=reset();
    const t=Date.parse('2026-12-28T11:16:54+05:30')/1000;
    const obs=(time,score,idx=0)=>{
      now=time;
      const s={mode:'live',published_s:time,now:new Date((time+19800)*1000).toISOString().slice(0,19).replace('T',' '),
        w0:'2026-12-29',phase:'CTS',feed:'LIVE',spot:25515.1+idx,spot_range:{age:.1},fut_ltp:25576.1+idx,
        fut_age:.3,fut_trade_age_s:.5,health:{lag_s:.1}};
      const r={id:'structure',budget:15,value:-score,quality:.8,points:-score*.12,reactions:{FUT:{
        support:{level:25564.3+idx,count:3,strength:68-idx},
        resistance:{level:25592.5+idx,count:2,strength:43-idx}}}};
      return [s,{at:time,side:'PE',rows:[null,null,null,null,r]}];
    };
    const check=()=>[el('topSR').textContent,el('topSRJump').dataset.state,
      el('srHistory').querySelectorAll('tr.sr-row:not([hidden])').length];
    const a=obs(t-2,-28.4), archive=side.ApexSRHistory.create();
    archive.observe(...a);saved=archive.snapshot();
    run(a[0]);const restored=check();
    run(...obs(t-1,31.2));saved=JSON.parse(JSON.stringify(saved));run(obs(t)[0]);
    const newer=check();run=reset();run(obs(t)[0]);const reload=check();
    run(obs(t+6)[0]);const stale=check();run(obs(t+7)[0],null,true);const held=check();
    run({...obs(t+8)[0],feed:'DONE'});const closed=check();
    saved=null;run({...obs(t+86400)[0],w0:'2026-12-31'});const next=check();
    store.clear();run=reset();
    paper={v:1,day:'2026-12-28',at:t,start:100000,cash:100000,fees:0,closed:0,wins:0,losses:0,
      signals:4,skipped:3,why:'Watching futures and the option bid',
      arm:{at:t,strike:25500,rr:'CE',expiry:'2026-12-29',score:28.12,fut:25576.1,quality:.8}};
    const values=[-12,-8.23,-17.32,-36,-28.46,-19,1.4,5.7,8.32,13.7,19.55,28.12];
    values.forEach((v,i)=>run(...obs(t+(i-11)*39,v,i-11)));
    window.checkAfterSale=()=>{const [s,a]=obs(t+2,-6.45);paper=null;run(s,a);return check();};
    return {restored,newer,reload,stale,held,closed,next,normal:check()};
  },levels);
  assert.deepEqual(proof.restored,['−28.40','live',1]);
  assert.deepEqual(proof.newer,['+31.20','live',1]);
  assert.deepEqual(proof.reload,proof.newer);
  assert.equal(proof.stale[1],'old');assert.equal(proof.held[1],'paused');
  assert.equal(proof.closed[1],'closed');assert.deepEqual(proof.next,['—','waiting',0]);
  assert.deepEqual(proof.normal,['+28.12','live',10]);
  assert.match(await page.locator('#srPaper').innerText(),/Watching/);
  await page.locator('#srPaper summary').click();
  assert.match(await page.locator('#srPaper').innerText(),/Independent paper experiment/);
  await page.locator('#srPaper summary').click();
  assert.equal(await page.locator('#srRankMode').getAttribute('aria-pressed'),'true');
  assert.equal(await page.locator('#srSupports .sr-col-0 .sr-val').first().innerText(),'+3.37');
  assert.equal(await page.locator('#srResistances .sr-col-0 .sr-val').first().innerText(),'−4.32');
  await page.locator('#srRankMode').click();
  assert.equal(await page.locator('#srRankMode').getAttribute('aria-pressed'),'false');
  for (const [id,expected] of [['srSupports',['+28.12','+19.55','+13.70','+8.32','+5.70']],
      ['srResistances',['−36.00','−28.46','−19.00','−17.32','−12.00']]]) {
    assert.deepEqual(await page.locator('#'+id+' .sr-col-0 .sr-val').allTextContents(),expected);
  }
  assert.equal(await page.locator('.sr-event').count(),2);
  assert.match(await page.locator('.sr-row').first().innerText(),/25,515.10/);
  assert.match(await page.locator('.sr-row').first().innerText(),/68\/100/);
  assert.equal(await page.locator('#topSRJump').getAttribute('href'),'#srHistory');
};
