'use strict';
// Offline UI-07 checks. The production selector, quote stream, age logic and both
// price displays run against a tiny DOM. No sockets, server, trading engine or tapes.
const fs=require('node:fs'), path=require('node:path'), A=require('node:assert/strict');
const app=fs.readFileSync(path.join(__dirname,'../apex/static/app.js'),'utf8').replace(/\r\n/g,'\n');
const cut=(a,b)=>{const i=app.indexOf(a),j=app.indexOf(b,i+a.length);A(i>=0&&j>i,a);return app.slice(i,j);};
const decl=k=>{const m=app.match(new RegExp('^const '+k+' = .*$','m'));A(m,k);return m[0];};
const day='2026-12-30', w0='2027-01-05', key=(k,r,w=w0)=>`NIFTY|OPT|${w}|${k}|${r}`;
function page() {
  const els={}, $=id=>els[id]??={textContent:'',dataset:{},classList:{toggle(){}},hidden:false};
  const clock={ms:Date.parse(day+'T04:18:36Z')};
  class D extends Date {static now(){return clock.ms;}}
  const source=[
    ...['nil','NFC','NF','fmt','sgn','tone','validPrice','put','QUOTE_MS','recentQuote','twoSided','idOf','MON','dmy','sideWord','ATM','setHTML'].map(decl),
    'let S,tickDown=false;const live={},RM={matches:true},quotes={},INST={},instrumentIds=new Map(),last={},legs={},ages=[],window={};',
    'const isStale=()=>!!live.stale, updateDayRange=()=>{},spotNow=s=>s.spot,paintPx=()=>{};',
    cut('const H = {','const hms ='),cut('function hdrNum(', 'const delta = '),
    cut('function setAtmIds(','function renderHeader('),cut('function onTick(', 'function paintPx('),
    'return {INST,quotes,ATM,live,register(i){INST[i.id]=i;instrumentIds.set(i.key,i.id);},tick:onTick,render(s,age=0){S=s;live.sourceSeen=Date.now()-age;renderAtm(s);},age(){renderAtm(S);},disconnect(){tickDown=true;}};',
  ].join('\n');
  const api=new Function('$','Date',source)($,D), heroes=[];
  const pair=(id,k,ce,pe,iv,w=w0)=>{
    for(const [j,rr,px,delta] of [[id,'CE',ce,.51],[id+1,'PE',pe,-.49]]){
      const inst={id:j,rr,strike:k,expiry:w,key:key(k,rr,w)};
      api.register(inst); heroes.push({...inst,iv,delta});
      api.tick([j,px,px-.1,px+.1,1,2,3,4,0]);
    }
  };
  pair(39,25450,199,111,12);pair(41,25500,162,123,13);pair(43,25550,142,154,14);
  const state={day,now:day+' 09:48:36',phase:'CTS',mode:'live',feed:'LIVE',spot:25470.8,spot_range:{age:.1},
    w0,heroes,atm:25550,atm_iv:14,iv5:.4,straddle:{atm:25550,px:296,vwap:295,state:'ABOVE VWAP'}};
  return {...api,$,clock,state,pair,t:id=>$(id).textContent,show:(x,delay)=>api.render({...state,...x},delay)};
}
let tests=0;
const check=(name,fn)=>{try{fn(page());tests++;}catch(e){console.error(name);throw e;}};
check('spot pair differs by two strikes, price tiles agree, model IV and straddle stay on their own strike',g=>{
  const before=JSON.stringify(g.state);
  g.render(g.state);
  A.deepEqual(['topStrike','topCE','topPE','atmce','atmpe','topModelStrike','topIv','topStraddle'].map(g.t),
    ['25,450','199.00','111.00','199.00','111.00','25,550','14.00','296.00']);
  A.equal(g.t('topCEIv'),'IV 12.0 · Δ 0.51');A.equal(g.t('topPEIv'),'IV 12.0 · Δ −0.49');
  A.match(g.$('topCE').title,/25450 CALL.*2027-01-05.*09:48:36 IST/);
  A.equal(JSON.stringify(g.state),before);
});
check('tie goes lower, spot roll changes both legs, rejects late old tick, accepts matching tick immediately',g=>{
  for(const [spot,id] of [[25474.99,39],[25475,39],[25475.01,41]]){
    g.show({spot});A.equal(g.ATM.ce,id);A.equal(g.ATM.pe,id+1);
  }
  g.tick([39,333,332,334,1,1,1,1,0]);A.equal(g.t('topCE'),'162.00');
  g.tick([41,161,160,162,1,1,1,1,0]);A.equal(g.t('topCE'),'161.00');A.equal(g.t('atmce'),'161.00');
  A.equal(g.t('topCEIv'),'IV 13.0 · Δ 0.51');
  g.show({spot:25550});A.equal(g.t('topCE'),'142.00');A.equal(g.t('topPE'),'154.00');
});
check('a held leg must match all contract fields and never follows an ATM roll',g=>{
  const pos=g.INST[39];
  g.show({pos});A.equal(g.$('topCEHeld').hidden,false);A.equal(g.$('ceheld').hidden,false);
  g.show({pos,spot:25490});A.equal(g.$('topCEHeld').hidden,true);A.equal(g.$('ceheld').hidden,true);
  for(const wrong of [{strike:25500},{expiry:'2027-01-12'},{key:g.INST[40].key},{rr:'PE'},{unresolved:true}]){
    g.show({pos:{...pos,...wrong}});A.equal(g.$('topCEHeld').hidden,true);
  }
});
check('missing, mismatched or orphaned contract never substitutes an adjacent premium',g=>{
  g.show();g.INST[40].rr='CE';g.show();
  A.equal(g.t('topStrike'),'25,450');A.equal(g.t('topCE'),'—');A.equal(g.t('topPE'),'—');
  A.equal(g.t('topCEIv'),'IV — · Δ —');A.equal(g.t('topIv'),'14.00');
  delete g.INST[40];g.show();A.equal(g.t('topCE'),'—');A.equal(g.t('topPE'),'—');
  g.show({spot:25400});A.equal(g.t('topStrike'),'25,400');A.equal(g.t('topPE'),'—');
});
check('new expiry without corresponding quotes, wrong hero and old straddle',g=>{
  const w='2027-01-12';g.show();g.show({w0:w});
  for(const k of ['topCE','topPE','topIv','topStraddle']) A.equal(g.t(k),'—');
  g.pair(50,25450,206,117,17,w);g.show({w0:w});
  A.equal(g.t('topCE'),'206.00');A.equal(g.t('topPE'),'117.00');
  g.tick([39,222,221,223,1,2,3,4,0]);A.equal(g.t('topCE'),'206.00');
  g.show({heroes:[{...g.INST[39],expiry:w,iv:88}],straddle:{...g.state.straddle,expiry:w}});
  A.equal(g.t('topCEIv'),'IV — · Δ —');A.equal(g.t('topStraddle'),'—');
});
check('rejected spot, missing age, delayed publication, transport interruption and wrong session',g=>{
  g.show();
  g.register({id:1,key:'NIFTY|SPOT'});g.tick([1,25550,0,0,0,0,0,0,0]);
  A.equal(g.t('topStrike'),'25,450');
  for(const override of [{spot:null},{spot:0},{spot:NaN},{spot_range:{}},{spot_range:{age:-1}},{spot_range:{age:5.1}},
    {phase:'PRE'},{phase:'CLOSED'},{feed:'DOWN'},{day:'2026-12-29'},{w0:'2026-12-29'},{w0:'2027-02-30'},{blackout:{on:true}}]){
    g.show(override);A.equal(g.t('topStrike'),'—');A.equal(g.t('atmce'),'—');A.equal(g.t('topPE'),'—');
  }
  g.show({spot_range:{age:4}},1000);A.equal(g.t('topStrike'),'25,450');
  g.show({spot_range:{age:4}},1001);A.equal(g.t('topStrike'),'—');
  g.show({},4501);A.equal(g.t('topStrike'),'—');
  g.live.stale=true;g.show();A.equal(g.t('topStrike'),'—');
  g.live.stale=false;g.disconnect();g.show();A.equal(g.t('topStrike'),'—');
});
check('quote age and stale publication clear prices, extras and held markers in both layouts',g=>{
  g.show({pos:g.INST[39]});g.clock.ms+=4501;g.age();
  for(const k of ['topStrike','topCE','topPE','atmce','atmpe','topModelStrike','topIv','topStraddle'])A.equal(g.t(k),'—',k);
  A.equal(g.$('topCEHeld').hidden,true);A.equal(g.t('topCEIv'),'IV — · Δ —');
  g.show();A.equal(g.t('topCE'),'—');A.equal(g.t('topCEInfo'),'Quote too old');
});
check('a new premium tick cannot extend a spot snapshot beyond five seconds',g=>{
  g.show({spot_range:{age:4.9}});A.equal(g.t('topCE'),'199.00');
  g.clock.ms+=101;g.tick([39,205,204,206,1,1,1,1,0]);
  A.equal(g.t('topStrike'),'—');A.equal(g.t('topCE'),'—');A.equal(g.t('atmpe'),'—');
  A.equal(g.t('topModelStrike'),'25,550'); A.equal(g.t('topIv'),'14.00');
});
console.log('spot_atm_30dec:',tests,'checks passed');
