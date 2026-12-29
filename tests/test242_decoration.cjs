// Generated UI events only. No app, gateway or market files.
'use strict';
const assert = require('node:assert/strict');
const test = require('node:test');
const app = require('node:fs').readFileSync(require('node:path').join(__dirname, '../apex/static/app.js'), 'utf8');
function part(a, b) {
  const start = app.indexOf(a), end = app.indexOf(b, start);
  assert(start >= 0 && end > start);
  return app.slice(start, end);
}
function flashes() {
  let ms = 0;
  const frames = [], timers = new Map(), RM = {matches:false};
  const price = new Function('requestAnimationFrame','performance','setTimeout','clearTimeout','RM','fmt',
    part('function paintPx(', '// Staleness') + '\nreturn paintPx;')(
    fn => frames.push(fn), {now:()=>ms}, (fn,wait) => { timers.set(fn, ms+wait); return fn; },
    fn => timers.delete(fn), RM, String);
  const element = () => {
    const colors = new Set();
    return {firstChild:{}, colors, classList:{add:k=>colors.add(k), remove:(...ks)=>ks.forEach(k=>colors.delete(k))}};
  };
  return {price,element,frames,timers,RM, time(t) {ms=t;}, paint(t) {ms=t;frames.splice(0).forEach(f=>f(t));}};
}
test('100 price changes write directly, a reversal produces one final flash per element', () => {
  const d = flashes(), a = d.element(), b = d.element();
  for (let i=0; i<100; i++) {
    const px = i % 2 ? 2 : 1;
    d.time(i/10); d.price(a,px,3-px);
    assert.equal(a.firstChild.nodeValue,String(px));
  }
  d.price(b,10,11);
  assert.equal(d.frames.length,2);
  assert.equal(d.timers.size,0);
  d.paint(16);
  assert.deepEqual([...a.colors],['flash-up']);
  assert.deepEqual([...b.colors],['flash-down']);
  assert.deepEqual([...d.timers.values()],[329.9,329.9]);
  d.time(23); d.price(a,1,2);
  assert.equal(d.timers.size,1);
  assert.equal(a.colors.size,0);
  d.paint(32);
  assert.deepEqual([...a.colors],['flash-down']);
  assert.deepEqual([...d.timers.values()],[329.9,343]);
  for (const callback of d.timers.keys()) callback();
  assert.equal(a.colors.size+b.colors.size,0);
});
test('hidden tab delay, quiet updates, detachment and reduced motion cannot resurrect a pending flash', () => {
  for (const mode of ['hidden','quiet','detached','reduced']) {
    const d = flashes(), a = d.element();
    d.price(a,8,7);
    if (mode==='quiet') d.price(a,9,8,true);
    if (mode==='detached') a.isConnected=false;
    if (mode==='reduced') d.RM.matches=true;
    d.paint(mode==='hidden' ? 321 : 16);
    assert.equal(a.firstChild.nodeValue, mode==='quiet'?'9':'8');
    assert.equal(a.colors.size+d.timers.size,0);
  }
});
function triangle() {
  const events = {}, RM = {matches:true};
  const result = {writes:0,stale:false,px:123,RM};
  const g = new Proxy({}, {get(_, key) {
    if (key==='clearRect') return () => result.writes++;
    if (key==='createRadialGradient') return () => ({addColorStop(){}});
    return () => {};
  }});
  const cv = {w:400,h:300,addEventListener(k,f){events[k]=f;}};
  const run = new Function('cv','events','RM','result','g',`
    const document={fonts:cv}, $=()=>cv, fit=()=>[g,cv.w,cv.h], isStale=()=>result.stale;
    const C={}, NUMF='font', clamp=(x,a,b)=>Math.max(a,Math.min(b,x)), nil=x=>x==null;
    const alpha=()=>'', lit=()=>{}, unlit=()=>{}, halo=()=>{}, fmt=String, flashAt=-10000;
    let DPR=1, S={};
    const corners=()=>({dir:1,push:.5,crowd:.4,fresh:1,spot:true,sp:result.px,ep:true});
    ${part('const anim = { push:', '// ── straddle watch')}
    return {draw(){drawTriangle(.04,2000)},publish(){S={...S}},zoom(){DPR=2}};
  `)(cv,events,RM,result,g);
  return Object.assign(result,{cv,events,...run});
}
test('reduced motion skips 29 identical redraws and honors live spot, fallback, staleness and display changes', () => {
  const h = triangle();
  for (let i=0;i<30;i++) h.draw();
  assert.equal(h.writes,1);
  for (const change of [()=>h.px++,()=>h.px--,()=>h.stale=true,h.publish,h.zoom,
                        ()=>h.cv.w++,()=>h.cv.h++,h.events.loadingdone,h.events.contextrestored]) {
    const n = h.writes;
    change(); h.draw(); h.draw();
    assert.equal(h.writes,n+1);
  }
  h.RM.matches=false;
  const n=h.writes;
  h.draw(); h.draw();
  assert.equal(h.writes,n+2);
  h.RM.matches=true;
  h.draw(); h.draw();
  assert.equal(h.writes,n+3);
});
