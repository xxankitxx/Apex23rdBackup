// 25 Dec: the panels under the live card. A pause, a late file or a failed poll never empties one; another trade's picture is
// never kept; no panel gives a second verdict.   node tests/panels_25dec.cjs
const assert=require('assert'),fs=require('fs'),path=require('path');
const ST=path.join(__dirname,'..','apex','static'),read=f=>fs.readFileSync(path.join(ST,f),'utf8').replace(/\r\n/g,'\n');
let n=0,bad=0;const test=(name,fn)=>{try{fn();n++;console.log('ok',name);}catch(e){bad++;console.log('FAIL',name,'·',String(e.message).split('\n')[0]);}};
const js=read('panels.js'),cut=(s,a,b)=>{const i=s.indexOf(a),j=s.indexOf(b,i);assert.ok(i>=0&&j>i,a);return s.slice(i,j);};
function panels(){
  const els={},get=id=>els[id]??={id,hidden:false,textContent:'',innerHTML:'x',dataset:{},classList:{remove(){}}},sets=[];
  const known={},PanelState={set(p,state,o={}){sets.push([p.id,state]);p.dataset.pstate=state;const k=known[p.id];
    if(state==='live'){known[p.id]=o.id;return true;}const keep=['old','paused'].includes(state)&&k!=null&&k===o.id;if(!keep)delete known[p.id];return keep;}};
  const w={PanelState,apexPanelData:{}},P={};
  const api=new Function('window','P','$','let '+cut(js,'reference=null;','function renderAgree(')+';return {matchesFill,rest,shown,missed};')(w,P,get);
  return {w,P,get,sets,...api};
}
const pos={key:'NIFTY|OPT|2026-12-24|25000|CE',t_in:101.2,rr:'CE',strike:25000,src:'apex_edge',qty:975};
const s=(t,p,x={})=>({mode:'live',feed:'LIVE',now:'2026-12-23 10:03:22',published_s:t,champion:'conductor',pos:p,...x});
test('a pause keeps the picture of the same trade, hands nothing to the score, and does not count as a new fill',()=>{
  const p=panels();p.w.syncTradePanels(s(102,pos),false);
  p.shown('tcard',102);p.shown('agree',102);p.get('tcardbody').textContent='CARD';p.w.apexPanelData.card={a:1};p.w.apexPanelData.agree={b:1};
  p.w.syncTradePanels(s(103,pos,{blackout:{on:true}}),true);
  assert.equal(p.get('tcardbody').textContent,'CARD');assert.equal(p.get('tcard').dataset.pstate,'paused');
  assert.equal(p.w.apexPanelData.card,null);assert.equal(p.w.apexPanelData.agree,null);
  p.w.syncTradePanels(s(104,pos),false);assert.equal(p.get('tcardbody').textContent,'CARD');
});
test('after the sale the picture stays as that trade; the next purchase takes it away',()=>{
  const p=panels();p.w.syncTradePanels(s(102,pos),false);p.shown('tcard',102);p.get('tcardbody').textContent='CARD';
  p.w.syncTradePanels(s(110,null),false);assert.equal(p.get('tcardbody').textContent,'CARD');assert.equal(p.get('tcard').dataset.pstate,'old');
  p.w.syncTradePanels(s(130,{...pos,t_in:129}),false);assert.notEqual(p.get('tcardbody').textContent,'CARD');
  assert.equal(p.get('tcard').dataset.pstate,'waiting');assert.equal(p.get('tcard').hidden,false);
});
test('one failed poll drops nothing; a card over 12 s old is not scored',()=>{
  const p=panels();p.w.syncTradePanels(s(102,pos),false);p.shown('tcard',102);p.P.tcLast={made:102};p.w.apexPanelData.card={made:102};
  p.missed('tcard');assert.ok(p.w.apexPanelData.card);
  p.w.syncTradePanels(s(115,pos),false);assert.equal(p.w.apexPanelData.card,null);assert.equal(p.P.tcLast,null);
});
test('the dial works for the pair: the counted share while held, else the book\'s own record',()=>{
  const f=new Function(cut(js,'  function tcChance(hl) {','  const tcBook')+';return tcChance;')();
  const o={source:'held estimate',p:62.4,book_n:100,book_won:47},a=f({net_odds:o});
  assert.deepEqual([a.live,a.k,a.run.lost,a.run.won],[true,6,53,47]);
  const b=f({net_odds:{...o,source:'unavailable',p:null}});assert.deepEqual([b.live,b.k],[false,5]);
  const c=f({net_odds:{source:'unavailable',p:null}});assert.deepEqual([c.k,c.run],[null,null]);
  assert.equal(f({chance:{k10:7,p:70},run:{n:4,lost:1,won:3}}).k,7);
});
test('voice: no HOLD verdict; near only from the live card',()=>{
  const v=read('voice.js');assert.ok(!/HOLD_PILL|"HOLD"/.test(v));
  const g=w=>new Function('window',cut(v,'const NEAR_PILL','const vesc')+';return heldPill;')(w);
  assert.equal(g({})({level:'NEAR'})[0],'IN A TRADE');
  assert.equal(g({ApexTrade:{view:()=>({near:'stop'})}})({level:'HOLD'})[0],'NEAR STOP');
  assert.equal(g({ApexTrade:{view:()=>{throw 1;}}})({level:'HOLD'})[0],'IN A TRADE');
  assert.equal(g({})({level:'EXITING'})[0],'SELLING');
});
test('one remark: at most one change a minute, a warning too; then the warning first; never another trade\'s after a sale',()=>{
  const c=read('commentary.js');
  const pick=new Function('CMT','hms','itemKey',cut(c,'const RANK','const ONE_WORD')+';return {pickOne,firstWords};')({ONE_S:60},t=>t.split(':').reduce((a,x)=>a*60+ +x,0),x=>x.key);
  const it=(key,time,tone,t)=>({key,time,tone,t,text:key}),T=36000;
  const a=it('a','10:00:00','information',T),b=it('b','10:00:20','praise',T+20),w=it('w','10:00:30','warning',T+30);
  assert.equal(pick.pickOne([a],T+1,null,0).key,'a');
  assert.equal(pick.pickOne([b,a],T+21,a,T+1).key,'a');assert.equal(pick.pickOne([b,a],T+62,a,T+1).key,'b');
  // K5-7 (25 Dec): this line expected 'w', a warning at once. On the day's own remarks that gave a new text every 17 s (27 in 225 s).
  assert.equal(pick.pickOne([w,b,a],T+31,a,T+1).key,'a');assert.equal(pick.pickOne([w,b,a],T+62,a,T+1).key,'w');
  assert.equal(pick.pickOne([w,b],T+31,a,T+1).key,'w');      // nothing stands (the old remark has left the list): the warning at once
  assert.equal(pick.firstWords('Theta takes 2.5 points; the rest is long.'),'Theta takes 2.5 points; the rest is long.'.slice(0,22)+'; the rest is long.');
  assert.equal(pick.firstWords('This first sentence is long enough. More.'),'This first sentence is long enough.');
  assert.ok(!c.includes('cmt-on"')&&!/sec\.hidden = true/.test(c));
});
test('held strip: the same fill keeps its figures, another fill does not, flat says so',()=>{
  const mk=()=>({textContent:'',className:'',hidden:true,kids:[],append(...k){this.kids.push(...k);},replaceChildren(...k){this.kids=k;}});
  const panel=mk(),w={ApexEvidence:{sig:x=>String(x)}};new Function('window','document',read('held.js'))(w,{getElementById:()=>panel,createElement:mk});
  const cell=()=>panel.kids[1].kids[3].textContent,title=()=>panel.kids[0].kids[0].textContent;
  assert.equal(panel.hidden,false);assert.equal(title(),'No trade on');
  const f=t=>({reviews:[{held:true,trade:{strike:25000,rr:'CE',t_in:t},entry:null}],current:{strike:25000,side:'CE',rows:Array.from({length:6},(_,i)=>({id:'r'+i,label:'r',quality:1,points:7}))}});
  w.showHeldEvidence(f(1));assert.equal(cell(),'7');
  w.showHeldEvidence({...f(1),current:null});assert.equal(cell(),'7');
  w.showHeldEvidence({...f(2),current:null});assert.equal(cell(),'—');
  // A pause hands over nothing. That is not "no trade": the figures of this fill stay, dated, however long it lasts.
  w.showHeldEvidence(f(2));w.showHeldEvidence(null);assert.equal(cell(),'7');assert.notEqual(title(),'No trade on');
  w.ApexTrade={view:()=>({status:'sold'})};w.showHeldEvidence(null);assert.equal(title(),'No trade on');assert.equal(cell(),'—');
  delete w.ApexTrade;w.showHeldEvidence(f(3));w.showHeldEvidence({reviews:[],current:f(3).current});assert.equal(title(),'No trade on');
  assert.equal(panel.hidden,false);
});
// ---- the session folds: the real panel-state.js, a clock of its own, bodies that print the snapshot they were given
function folds(){
  const els={},timers=[],made=[];let ms=0;
  const node=id=>({id,hidden:false,open:true,dataset:{},innerHTML:'',lastElementChild:{innerHTML:''},parentElement:{open:true,addEventListener(){}},
    addEventListener(k,fn){this['on'+k]=fn;},prepend(x){this.label=x;},append(x){made.push(x);},querySelector:()=>null});
  const get=id=>els['session'+id]??=node(id),document={hidden:false,getElementById:id=>els[id]??=node(id),createElement:()=>node('made')};
  const w={ApexEvidence:{validLag:()=>true}},perf={now:()=>ms};
  new Function('window','document','performance',read('panel-state.js'))(w,document,perf);
  new Function('window','document','performance','setTimeout','clearTimeout',read('session-panel.js').replace('window.SessionPanel={','window.panels=panels;window.SessionPanel={'))(
    w,document,perf,(fn,t)=>timers.push({at:ms+t,fn}),i=>{if(timers[i-1])timers[i-1].fn=null;});
  const real={...w.panels};for(const id of Object.keys(w.panels))w.panels[id]=d=>id+' '+(d?.tag??'none');
  const go=sec=>{const end=ms+sec*1000;for(;;){const t=timers.filter(x=>x.fn&&x.at<=end).sort((a,b)=>a.at-b.at)[0];if(!t)break;ms=Math.max(ms,t.at);const f=t.fn;t.fn=null;f();}ms=end;};
  const counts={fill:{expected:10,n:10,factors:[10,9,8,7,6,5]},byReference:{CE:{expected:10,n:10,factors:[10,9,8,7,6,5]}}};
  const pack=(at,tag,held)=>({at,held:held?{}:null,health:{skipped:0,failures:0},analysis:{tag,counts,rows:[],warnings:[],distress:[],opinion:'watching'}});
  const frame=(at,p,x)=>({current:{at,side:'CE',strike:25000,rows:[]},reviews:[],...(p?{pack:p}:{}),...x});
  const body=id=>id==='Watch'||id==='Pulse'?get(id).innerHTML:get(id).lastElementChild.innerHTML;
  const label=()=>get('Evidence').label?.textContent??'';
  const all=()=>JSON.stringify([label(),...['Pulse','Room','Zones','Breadth','Queue','Risk','Health','Watch'].map(body)]);
  return {w,ui:w.SessionPanel,get,go,pack,frame,body,label,all,real};
}
const FIVE=['Room','Zones','Breadth','Queue','Risk'],T0=1782187200,live=(t,p,x)=>s(t,p,{w0:'2026-12-24',atm:25000,...x});
test('session folds: a late answer of the observer changes nothing for ten seconds; then the picture is dated, never emptied',()=>{
  const p=folds(),at=T0+100;p.ui.paint(live(at,pos),p.frame(at,p.pack(at,'A',1)));
  for(const id of FIVE)assert.match(p.body(id),new RegExp(id+' A'));assert.equal(p.label(),'LIVE');
  const was=p.all();
  for(let i=1;i<=9;i++){p.go(1);p.ui.paint(live(at+i,pos),p.frame(at+i,null));assert.equal(p.all(),was,'changed after '+i+' s');}
  p.go(2);p.ui.paint(live(at+11,pos),p.frame(at+11,null));assert.match(p.label(),/^OLD \d\d:\d\d:\d\d$/);
  p.go(600);p.ui.paint(live(at+611,pos),p.frame(at+611,null));
  for(const id of FIVE){assert.match(p.body(id),new RegExp(id+' A'));assert.equal(p.get(id).hidden,false);}
  p.ui.paint(live(at+612,pos),p.frame(at+612,p.pack(at+611,'B',1)));assert.equal(p.label(),'LIVE');assert.match(p.body('Room'),/Room B/);
});
test('session folds: a short pause changes nothing, a long one dates them by itself',()=>{
  const p=folds(),at=T0+100;p.ui.paint(live(at,pos),p.frame(at,p.pack(at,'A',1)));const was=p.all();
  p.ui.clear('paused','Scores paused',live(at,pos));p.go(5);assert.equal(p.all(),was);assert.match(p.body('Watch'),/Watch A/);
  p.ui.paint(live(at+5,pos),p.frame(at+5,p.pack(at+5,'A',1)));p.go(8);assert.equal(p.label(),'LIVE');
  p.ui.clear('paused','Scores paused',live(at+5,pos));p.go(6);assert.match(p.label(),/^PAUSED \d\d:\d\d:\d\d$/);
  for(const id of [...FIVE,'Watch'])assert.match(p.body(id),new RegExp('IST · paused since.*'+id+' A'));
});
test('session folds: another trade empties them at once, except the two that do not depend on it; another day empties all',()=>{
  const p=folds(),at=T0+100;p.ui.paint(live(at,pos),p.frame(at,p.pack(at,'A',1)));
  p.ui.paint(live(at+1,{...pos,t_in:at}),p.frame(at+1,null));
  for(const id of ['Room','Zones','Queue','Watch','Pulse'])assert.doesNotMatch(p.body(id),new RegExp(id+' A'));
  for(const id of ['Room','Zones','Queue','Watch'])assert.ok(p.body(id).length>10,id+' says why it is empty');
  for(const id of ['Breadth','Risk'])assert.match(p.body(id),new RegExp(id+' A'));assert.equal(p.label(),'WAITING');
  p.ui.paint(live(at+2,null),p.frame(at+2,null));assert.doesNotMatch(p.body('Room'),/Room A/);
  p.ui.paint(live(at+3,pos,{now:'2026-12-24 09:16:00'}),p.frame(at+3,null));assert.doesNotMatch(p.body('Risk'),/Risk A/);
  p.ui.paint(live(at,pos),p.frame(at,p.pack(at,'A',1)));p.ui.clear('none','Session closed',live(at,pos));assert.doesNotMatch(p.body('Room'),/Room A/);
});
test('session folds: one opened during the wait shows the dated snapshot, and an inexact one adds no line',()=>{
  const p=folds(),at=T0+100;p.get('Zones').open=false;p.ui.paint(live(at,pos),p.frame(at,p.pack(at,'A',1)));
  p.ui.paint(live(at+30,pos),p.frame(at+30,null));p.go(30);p.ui.paint(live(at+31,pos),p.frame(at+31,null));
  p.get('Zones').open=true;p.get('Zones').ontoggle();assert.match(p.body('Zones'),/Zones A/);assert.match(p.body('Zones'),/\d\d:\d\d:\d\d IST/);
  const d={rows:[],rank:null,cost:[],peak:null,ledger:[]},f=p.frame(at,p.pack(at,'A',1));
  assert.equal(p.real.Room(d,{...f,sessionStamp:at}),p.real.Room(d,f));
  p.ui.paint(live(at+40,pos),p.frame(at+40,p.pack(at+40,'C',1),{sessionStamp:at+40}));const a=p.body('Pulse');
  p.ui.paint(live(at+40.5,pos),p.frame(at+40.5,p.pack(at+40,'C',1)));assert.equal(p.body('Pulse'),a);
});
test('no owned file hides on a pause',()=>{
  assert.ok(!/body\.stale/.test(read('twins.css')+read('session-panel.css')));
  assert.ok(!/host\.hidden=true/.test(read('session-panel.js')));
});
console.log(n+' passed'+(bad?', '+bad+' failed':''));process.exitCode=bad?1:0;
