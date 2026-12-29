'use strict';
// Offline Chrome, real page and CSS, generated public snapshots. No live
// WebSocket, server, browser profile, historical data or trading engine.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const src=path.join(__dirname,'../apex/static');
const read=f=>fs.readFileSync(path.join(src,f),'utf8');
const html=read('index.html').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')
  .replace(/<link[^>]*href="\/static\/([^"]+\.css)"[^>]*>/g,(_,f)=>'<style>'+read(f)+'</style>')
  .replace(/<link[^>]*>/g,'');
const day='2026-12-30',at=Date.parse(day+'T11:20:30+05:30')/1000;
const last={signal:at-90,rr:'CE',strike:25000,entry:102.25,qty:975,pattern:'covering',
  why:'Possible covering only. CE OI fell 10000 between polls after earlier price pressure. Bid, volume, futures and flow advanced. Closers unknown.',
  model:{expected:2183.45,stable:-32,need:6.5,blocks:8}};
const obs={v:1,day,at,opportunities:14,quoted:11,positive:6,marked:9,missed:3,missing:2,entryPairs:4,limitPairs:5,exitPairs:2,
  oi:'Monitoring OI changes',status:'Watching for a range turn or OI decline',last};
(async()=>{
  const browser=await chromium.launch({headless:true,executablePath:process.env.UI_CHROME||undefined,
    args:['--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']});
  try{
    const page=await browser.newPage({offline:true,reducedMotion:'reduce'});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.setContent(html);
    await page.addScriptTag({content:read('sr-paper-view.js')});
    const show=async (o,now=at,ended=false)=>page.evaluate(({o,day,at,now,ended})=>{
      const x={day,at,forward:o,ended:!!o?.ended,ready:true,breaks:9};
      ApexSRPaperView.render(null,now,ended,null,false,null,null,x);
      const root=document.querySelector('#srPaper .pl-review');
      const panels=[...root.querySelectorAll('.pl-test')];
      const fields=panels.map(n=>[...n.children].map(c=>c.textContent));
      const rects=panels.map(n=>{
        const r=n.getBoundingClientRect();
        return [r.x,r.y,r.right,r.bottom];
      });
      const all=[root,...panels,...panels.flatMap(n=>[...n.children])];
      return {fields,rects,
        n:document.querySelectorAll('#srPaper .pl-review').length,
        invalid:all.filter(n=>!n.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})||
          !n.getBoundingClientRect().height||n.clientWidth&&n.scrollWidth>n.clientWidth+1||
          n.clientHeight&&n.scrollHeight>n.clientHeight+1).map(n=>n.className),
        oldBooks:document.querySelectorAll('#srPaper .lb-card').length};
    },{o,day,at,now,ended});
    let checks=0;
    for(const width of [1440,1051,1050,390,320]){
      await page.setViewportSize({width,height:930});
      const test=async (...args)=>{
        const {fields,rects,n,invalid,oldBooks}=await show(...args);
        assert.equal(n,1);
        assert.equal(oldBooks,6);
        assert.deepEqual(invalid,[],'Clipping or invisible elements at '+width+' px: '+invalid.join(','));
        assert.deepEqual(fields.map(f=>f[0]),['Opportunity watch','Last 60-second forecast','Later full-size bids']);
        assert.doesNotMatch(fields.flat().join(' '),/NaN|undefined|Infinity/);
        rects.forEach(([x,y,right,bottom],i)=>{
          assert.ok(x>=0&&right<=width+.5&&right>x&&bottom>y,JSON.stringify({width,rects}));
          if(i)assert.ok(width>1050?x>=rects[i-1][2]-.5&&y===rects[0][1]:
            y>=rects[i-1][3]-.5&&x===rects[0][0],JSON.stringify({width,rects}));
        });
        checks++;
        return fields.map(f=>f.slice(1).join(' '));
      };
      const live=await test(obs);
      assert.match(live[0],/14 signals.*11 priced.*Watching.*Monitoring OI/);
      assert.match(live[1],/11:19:00.*Possible covering.*25000 CALL.*₹102\.25 × 975.*Median \+₹2,183\.45.*IV unchanged −₹32\.00.*6\.5 futures pts/);
      assert.match(live[2],/6 of 9 positive at 60s.*3 unfilled.*2 missing marks.*4 delayed.*5 limit.*2 exit comparisons.*No booked P&L/);
      const moved=await test({...obs,last:{...last,pattern:'rotation',rr:'PE',why:'Both premiums agree',strike:24950}});
      assert.match(moved[1],/Range turn.*24950 PUT/);
      assert.doesNotMatch(moved[1],/25000 CALL/);
      const noFill=await test({...obs,last:{...last,model:null,miss:'No later full ask'}});
      assert.match(noFill[1],/No later full ask/);
      assert.doesNotMatch(noFill[1],/Median|₹/);
      const pending={...obs,last:{...last,model:null,entry:null,qty:null}};
      assert.match((await test(pending))[1],/Waiting for a later ask/);
      assert.match((await test(pending,at+6))[1],/Ask unverified/);
      assert.match((await test({...pending,ended:true},at+1,true))[1],/Ask unverified/);
      assert.match((await test({...obs,last:null,ended:true},at+1,true))[1],/Last forecast unavailable/);
      assert.match((await test({...obs,last:null,opportunities:0,quoted:0,marked:0,positive:0}))[1],/No candidate yet/);
      const stale=await test(obs,at+6);
      assert.match(stale[0],/Last update 11:20:30/);
      assert.doesNotMatch(stale[0],/Watching|Monitoring OI/);
      const partial=await test({...obs,interruptions:1});
      assert.match(partial[0],/Partial session/);
      for(const o of [null,{...obs,day:'2026-12-29'},{...obs,disabled:true},{...obs,at:at+1}]){
        const off=await test(o);
        assert.match(off[0],o?.disabled?/Evidence unavailable/:/Waiting for observer/);
        assert.doesNotMatch(off.join(' '),/25000|₹|positive|14 signals/);
      }
      const closing=await test(obs,at+1,true);
      assert.match(closing[0],/Close unverified/);
      const done=await test({...obs,ended:true},at+20,true);
      assert.match(done[0],/Session ended/);
      assert.doesNotMatch(done[0],/Watching|Monitoring OI/);
      assert.match(done[2],/6 of 9 positive/);
      const today=await test(obs,at+86400);
      assert.doesNotMatch(today.join(' '),/25000|₹|14 signals/);
    }
    assert.deepEqual(errors,[]);
    console.log('PASS offline Chrome · '+checks+' generated dashboard states · 1440, 1051, 1050, 390 and 320 px · 3 panels, 0 overflows');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
