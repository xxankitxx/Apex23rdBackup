'use strict';
// docs/194 section 2 (25 Dec): the health check reads the live card word by word against ApexInsights.view(). A badge
// alone proves nothing, and six folded rows never count as seen.   node tests/health_card_25dec.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'dashboard_169.cjs'),'utf8'),stop="test('AVWAP timing";
const {model,fakeDOM,data,pos,source}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {model,fakeDOM,data,pos,source}')(require,__dirname);
let bad=0,n=0;
const test=(name,fn)=>{n++;try{fn();console.log('ok  ',name);}catch(e){bad++;console.log('FAIL',name,'·',String(e.message).split('\n').slice(0,3).join(' | '));}};
const VIEW={key:'k',held:true,strike:25000,side:'CE',shown:'+31',word:'HOLD',answered:7,possible:9};
function health(view=VIEW,p=pos){
  const dom=fakeDOM(),w=model(),T=data(102,p),get=dom.get;let ms=Date.parse('2026-12-23T10:03:22+05:30');
  Object.assign(w,{addEventListener(){},ApexPeers:{matches:()=>true},ApexInsights:{show(){},view:()=>view},PanelState:{set(){}},
    syncTradePanels(){},SessionPanel:{},showHeldEvidence(){},innerWidth:1000,innerHeight:800});
  class Clock extends Date{static now(){return ms;}}
  new Function('window','document','requestAnimationFrame','sessionStorage','Date',source('dashboard-health.js'))(w,dom.document,f=>f(),{getItem:()=>null,setItem(){}},Clock);
  const node=t=>({textContent:t,hidden:false,closest:()=>null,checkVisibility(){return !this.hidden;},getBoundingClientRect:()=>({width:90,height:20,top:100,bottom:120,left:10,right:100})});
  for(const id of ['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'])get(id).querySelector=()=>node('');
  get('insReadout').querySelector=()=>null;get('insDetails').open=false;get('peerBooks').dataset.state='partial';get('peerBooks').querySelectorAll=()=>[];
  get('heldcard').querySelectorAll=()=>[];get('heldcard').closest=()=>({});get('peerBooks').closest=()=>({});   // both inside a closed fold
  const frame=w.ApexEvidence.create().next(T,p?'CE':'CE'),card=get('liveCard'),parts={};
  Object.assign(card,node(''));card.querySelector=q=>parts[q];
  return {draw(word,total,leg){Object.assign(parts,{'[data-live="word"]':node(word),'[data-live="total"]':node(total),'[data-live="leg"]':node(leg)});},parts,
    // What the card says of its own number (live-card.js): now, before (an earlier total, dated there) or none.
    says(x){parts['.lc']={dataset:{shows:x},getAttribute:k=>k==='data-shows'?x:null};},
    observe(){w.DashboardHealth.receive('171.1',{day:'2026-12-23',at:T.published_s,analysis:{paused:false,counts:{n:5,expected:5,paused:0}}},'','running');},
    report(later=0){w.DashboardHealth.report(T,frame,'',false);if(later){ms+=later;w.DashboardHealth.report(T,frame,'',false);}
      return get('proofStatus').textContent+'\n'+get('proofBody').textContent;},warning:()=>get('liveProof').dataset.warning};
}
test('the right word, number and option, all visible: confirmed',()=>{const h=health();h.draw('HOLD','+31','Bought 25000 CALL · Pullback');assert.match(h.report(),/total and call shown · six rows folded/);});
for(const [what,args] of [['another word',['AGAINST','+31','25000 CALL']],['an old total',['HOLD','−24','25000 CALL']],['another strike',['HOLD','+31','25100 CALL']],
  ['the other side',['HOLD','+31','25000 PUT']],['an empty card',['','','']]])
  test(what+' is never confirmed, and named as wrong once it lasts',()=>{const h=health();h.draw(...args);
    assert.doesNotMatch(h.report(),/total and call shown|WRONG/);assert.match(h.report(1600),/WRONG CALL ON SCREEN/);assert.equal(h.warning(),'true');});
test('a hidden number is not a shown number',()=>{const h=health();h.draw('HOLD','+31','25000 CALL');h.parts['[data-live="total"]'].hidden=true;assert.doesNotMatch(h.report(),/total and call shown/);});
test('a view of another option than the one held verifies nothing',()=>{const h=health({...VIEW,strike:25100});h.draw('HOLD','+31','25100 CALL');assert.doesNotMatch(h.report(),/total and call shown/);});
test('under three answers it is reported as no call',()=>{const h=health({...VIEW,word:'TOO FEW ANSWERS',answered:2});h.draw('TOO FEW ANSWERS','+31','25000 CALL');
  assert.match(h.report(),/no call yet · 2 of 9 readings/);});
test('an old value without a word is accepted without a word',()=>{const h=health({...VIEW,word:''});h.draw('','+31','25000 CALL');h.parts['[data-live="word"]'].hidden=true;assert.doesNotMatch(h.report(1600),/WRONG/);});
const FLAT={...VIEW,key:'f',held:false,strike:25000,side:'CE'};
test('Doc 197: only an explicit wait for the first answers can clear the flat display warning',()=>{
  for(const [answered,total,warn] of [[0,null,'false'],[2,20,'false'],[5,40,'true']]){
    const h=health({...FLAT,state:answered?'live':'waiting',answered,total},null);
    h.observe();h.says('none');h.parts['.lc'].dataset.waiting='answers';
    const r=h.report(1600);assert.equal(h.warning(),warn);
    if(warn==='false')assert.match(r,/waiting for the first answers/);
    assert.doesNotMatch(r,/total and call shown/);
  }
});
test('after a sale the last trade stands on the card: said so, no alarm, and never counted as a confirmed score',()=>{
  const h=health(FLAT,null);h.observe();h.says('before');h.draw('','−12','25100 PUT');delete h.parts['[data-live="total"]'];
  const t=h.report(1600);assert.match(t,/last trade on the card/);assert.doesNotMatch(t,/WRONG|waiting for score display|total and call shown/);
  assert.equal(h.warning(),'false');assert.match(t,/right on screen 0s/);
});
test('held, no current score: this trade’s earlier total, dated on the card, is not a wrong call',()=>{
  const h=health({...VIEW,state:'waiting',total:null,shown:'–',word:''});h.says('before');
  const t=h.report(1600);assert.match(t,/earlier score shown, dated/);assert.doesNotMatch(t,/WRONG|total and call shown/);
});
test('held and a current score is there, yet the card shows an earlier one or none: that is an alarm',()=>{
  for(const x of ['before','none']){const h=health({...VIEW,state:'live',total:31});h.says(x);h.report();assert.match(h.report(1600),/WRONG CALL ON SCREEN/,x);}
});
test('no number on the card: waiting for score display; a card that says "now" is still compared word for word',()=>{
  let h=health({...VIEW,state:'waiting',total:null,shown:'–',word:''});h.says('none');let t=h.report(1600);
  assert.match(t,/waiting for score display/);assert.doesNotMatch(t,/WRONG/);
  h=health({...VIEW,state:'live',total:31});h.says('now');h.draw('HOLD','+31','25000 CALL');assert.match(h.report(),/total and call shown/);
  h=health({...VIEW,state:'live',total:31});h.says('now');h.draw('HOLD','+30','25000 CALL');h.report();assert.match(h.report(1600),/WRONG CALL ON SCREEN/);
});
console.log(`${n-bad} of ${n} passed`);process.exitCode=bad?1:0;
