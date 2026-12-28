'use strict';
// 25 Dec, night: the second pass over the group "score" (research/ui30/break/K4.md, mend_score2.md).
// One case for each mend, made up, no browser. Each failed before its mend.   node tests/mend_score2_25dec.cjs
const A=require('assert'),fs=require('fs'),path=require('path'),S=path.join(__dirname,'..','apex','static');
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,5).join(' '));}};
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word";A.ok(js.indexOf(stop)>0);
const log=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldOf,heldState,sideFiles}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldOf,heldState,sideFiles}')(require,__dirname);console.log=log;
const src=f=>fs.readFileSync(path.join(S,f),'utf8'),GOOD={quality:1,value:85,detail:'known input',pending:false};
const CEPE=/(^|[^A-Za-z])(CE|PE)(?![A-Za-z])/;
// ---- K4-5: developer words in the opened folds ------------------------------------------------------------------------
// What the six rows print when the fold is open: the title line, the head of the Details box, the six cards and their details.
const printed=q=>({head:q.get('insHeadline').innerHTML,box:q.get('insReadout').innerHTML,cards:q.nodes.map(c=>c.small.textContent),
  all:[q.get('insHeadline').innerHTML,q.get('insReadout').innerHTML,...q.nodes.flatMap(c=>[c.small.textContent,c.lastElementChild.innerHTML,...c.lastElementChild.children.map(x=>x.innerHTML)])].join('\n')});
const thin=q=>{                                                   // one row of six answers, and the rows speak the exchange's CE and PE
  q.w.ApexStocks=()=>({quality:0,reason:'Waiting for matched 1m quotes.',scope:'18/50 fresh'});
  q.w.ApexFlows=(s,rr,{strike})=>({position:{quality:0,reason:'One chain only'},sellers:{quality:0,reason:'Need matched wings'},
    flow:{...GOOD,ready:true,bidQty:1000,essential:true,strike,detail:'25000CE bid +0.25 over 11s.',facts:{tables:[{title:'Full-quantity exit · 25000CE · 975 units',head:['Premium','CE','PE'],rows:[['25000CE',1,2],['Other 20 strikes · PE',3,4]]}]}}});
  q.w.ApexLevels=()=>({structure:{quality:0,reason:'Waiting for a confirmed price retest'},anchor:{quality:0,reason:'x',forStrike:()=>({quality:0,reason:'25000 PE has 0 of 15 completed minutes'})}});
};
test('K4-5 the title line of the six rows says how many rows answered and how many stocks were counted',()=>{
  const q=page(memory(),true);q.w.ApexStocks=()=>({...GOOD,scope:'46/50 scored'});
  for(const t of [100.75,101.5,102])q.w.ApexInsights.update(heldOf(t));
  const h=printed(q).head;
  A.match(h,/<span>25000 Call <b class="ins-plus">\+85<\/b> · Well supported<\/span><span>6 of 6 rows answered · 46 of 50 stocks counted · 10:03:22<\/span>/);
  A.doesNotMatch(h,/factors|Tab|bserve|covered|scored/);
});
test('K4-5 without a score the title and the head of the Details box say so: no "observed", "ungraded", "covered"',()=>{
  const q=page(memory(),true);thin(q);
  for(const t of [100.75,101.5,102])q.w.ApexInsights.update(heldOf(t));
  const p=printed(q);
  A.match(p.head,/25000 Call <b class="ins-partial">\+25\.5 pts<\/b> · no score yet<\/span><span>1 of 6 rows answered · 18 of 50 stocks priced · 10:03:22<\/span>/);
  A.match(p.box,/<b class="ins-partial">\+25\.5<\/b><strong>Points so far · no score yet<\/strong>/);A.match(p.box,/<strong>30% of the points answered<\/strong>/);
  A.equal(p.cards[2],'+25.5 pts · 30/30 answered');
  A.doesNotMatch(p.head+p.box.split('ins-dials')[0]+p.cards[2],/factors|Tab ·|bserved|ungraded|covered/);   // the badges and sentences after it are the model's own
  A.match(q.get('insRequirements').innerHTML,/^<span class="need">45 more points needed for a score<\/span>/);A.doesNotMatch(q.get('insRequirements').innerHTML,/coverage|Coverage/);   // the badge under the cards
});
test('K4-5 a reading on very little says on how many of the 100 points it stands',()=>{
  const q=page(memory(),true);thin(q);const f=q.w.ApexFlows;
  q.w.ApexFlows=(...a)=>{const r=f(...a);return {...r,flow:{...r.flow,quality:.5}};};          // 15 of 100 points
  for(const t of [100.75,101.5,102])q.w.ApexInsights.update(heldOf(t));
  const p=printed(q);
  A.match(p.box,/<strong>Too little evidence · \+12\.75 on 15 of 100 points<\/strong>/);A.match(p.head,/25000 Call · Too little evidence<\/span>/);
  A.doesNotMatch(p.head+p.box.split('ins-dials')[0],/covered/);
});
test('K4-5 CE and PE are CALL and PUT in every sentence, table and card of the six rows',()=>{
  const q=page(memory(),true);thin(q);
  for(const t of [100.75,101.5,102])q.w.ApexInsights.update(heldOf(t));
  const all=printed(q).all;
  A.doesNotMatch(all,CEPE);
  for(const s of ['25000 CALL bid +0.25 over 11s.','Full-quantity exit · 25000 CALL · 975 units','<th scope="col">CALL</th><th scope="col">PUT</th>','<th scope="row">25000 CALL</th>','Other 20 strikes · PUT','25000 PUT has 0 of 15 completed minutes'])A.ok(all.includes(s),s);
});
test('K4-5 the same in the tables of the session panel; other words are left alone',()=>{
  for(const f of ['insights.js','session-panel.js']){
    const cut=/\n  const plain=[^\n]+\n  const esc=[^\n]+\n/.exec(src(f).replace(/\r/g,''));A.ok(cut,f);
    const esc=new Function(cut[0]+';return esc;')();
    A.deepEqual(['25450PE bid','Δ CE','CE and PE share flat seconds','(25450 PE)','NIFTY OPT 2026-12-29 25400 CE','Flat ATM PE'].map(esc),
      ['25450 PUT bid','Δ CALL','CALL and PUT share flat seconds','(25450 PUT)','NIFTY OPT 2026-12-29 25400 CALL','Flat ATM PUT'],f);
    A.deepEqual(['OPEN PEAK PEL ICE SPICE','25,450 <b>&</b>','Pullback'].map(esc),['OPEN PEAK PEL ICE SPICE','25,450 &lt;b&gt;&amp;&lt;/b&gt;','Pullback'],f);
  }
});
// The status line under System and events (dashboard-health.js), on made-up publications.
const dj=fs.readFileSync(path.join(__dirname,'dashboard_169.cjs'),'utf8'),D=new Function('require','__dirname',dj.slice(0,dj.indexOf("test('AVWAP timing"))+';return {model,fakeDOM,data,pos,source}')(require,__dirname);
const VIEW={key:'k',held:true,strike:25000,side:'CE',shown:'+31',word:'HOLD',answered:7,possible:9,state:'live',total:31};
const disk=()=>{const m=new Map();return {m,getItem:k=>m.get(k)??null,setItem:(k,v)=>{m.set(k,String(v));}};};
function health(o={}){
  const dom=D.fakeDOM(),w=D.model(),get=dom.get,day='2026-12-23';let T={...D.data(102,o.flat?null:{...D.pos,...o.pos},o.bids||1000),now:day+' 10:03:22'},ms=Date.parse(day+'T10:03:22+05:30');
  o.model?.(w);
  Object.assign(w,{addEventListener(){},ApexPeers:{matches:()=>true,flatStatus:()=>null},ApexInsights:{show(){},view:()=>({...VIEW,held:!o.flat})},PanelState:{set(){}},ApexBooks:{name:c=>'Leader'},
    syncTradePanels(){},SessionPanel:{},showHeldEvidence(){},innerWidth:1000,innerHeight:800});
  class Clock extends Date{static now(){return ms;}}
  new Function('window','document','requestAnimationFrame','sessionStorage','localStorage','Date',D.source('dashboard-health.js'))(w,dom.document,f=>f(),disk(),disk(),Clock);
  const node=t=>({textContent:t,hidden:false,closest:()=>null,checkVisibility(){return !this.hidden;},getBoundingClientRect:()=>({width:90,height:20,top:100,bottom:120,left:10,right:100})});
  for(const id of ['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'])get(id).querySelector=()=>node('');
  get('insReadout').querySelector=()=>null;get('insDetails').open=false;get('peerBooks').dataset.state=o.peers||'complete';get('peerBooks').querySelectorAll=()=>[];
  get('heldcard').querySelectorAll=()=>[];get('heldcard').closest=()=>({});get('peerBooks').closest=()=>({});
  const calc=w.ApexEvidence.create(),card=get('liveCard'),parts={'[data-live="word"]':node('HOLD'),'[data-live="total"]':node('+31'),'[data-live="leg"]':node('25000 CALL'),'.lc-name':node('Leader')};
  Object.assign(card,node(''));card.querySelector=q=>parts[q];
  const frame=calc.next(T,'CE');w.DashboardHealth.received(T);ms+=300;
  w.DashboardHealth.receive('171.1',{day,at:101,analysis:{paused:false,counts:{expected:3,n:3,paused:0}}},'','running');     // the observer is there and on time
  w.DashboardHealth.report(T,frame,'',o.original===true);
  return {line:get('proofStatus').textContent,body:get('proofBody').textContent,get,w,events:dom.events};
}
test('K4-5 the status line says its facts in plain words: no "Tab 0.3s", no "Coverage 42.00/75", no "Peers complete"',()=>{
  const few=w=>{w.ApexStocks=()=>({quality:0,reason:'x'});const f=w.ApexFlows;w.ApexFlows=(...a)=>{const r=f(...a);return {...r,sellers:{quality:0,reason:'x'}};};};   // 72 of 100 points
  let l=health({model:few}).line;
  A.equal(l,'10:03:22 IST · data 0.3 s old · six rows: no score yet, 72 of the 75 points needed · other books compared');
  A.doesNotMatch(l,/Tab|Coverage|Peers|\d\/75/);
  l=health().line;A.equal(l,'10:03:22 IST · data 0.3 s old · six rows: Well supported · other books compared');
});
test('K4-5 each reason for no six-row score, and each state of the comparison of books, has its plain words',()=>{
  A.match(health({pos:{mark_stale:true}}).line,/· six rows: no score, the held price is old ·/);
  // enough points, but the bids do not take the 975 units: with and without a matched pair of order readings
  A.match(health({bids:500,model:w=>{const f=w.ApexFlows;w.ApexFlows=(...a)=>{const r=f(...a);return {...r,flow:{...r.flow,ready:false}};};}}).line,/· six rows: no score yet, waiting for order changes ·/);
  A.match(health({bids:500}).line,/· six rows: no score yet, too few bids for the whole quantity ·/);
  A.match(health({peers:'partial'}).line,/· other books partly compared$/);A.match(health({peers:'paused'}).line,/· other books: comparison paused$/);
  for(const st of ['unavailable','inactive'])A.match(health({peers:st}).line,/· other books not compared$/,st);
  A.match(health({flat:true}).line,/· Flat · no other books to compare$/);
});
// ---- K4-6: the button "Show scores" under System and events --------------------------------------------------------------
test('K4-6 the button "Show scores" comes while the six rows are put away ("Use original view"), and brings them back',()=>{
  const away=health({original:true});let shown=0;
  A.equal(away.get('recoverScores').hidden,false,'the button stays hidden in the original view');
  away.w.ApexInsights.show=()=>{shown++;};away.events.recoverScoresclick();A.equal(shown,1);
  A.equal(health().get('recoverScores').hidden,true,'no button while the six rows are in the page');
});
// ---- K4-8: an opened row keeps its last tables while its reading is missing ----------------------------------------------
const EXIT={title:'Full-quantity exit',head:['Premium','Bid','Ask'],rows:[['25000CE',1,2]]},QUEUE={title:'Seven other premiums',head:['Premium','Orders'],rows:[['24950CE',5],['25050CE',6]]};
const flowGood=(s,rr,{strike})=>({position:GOOD,sellers:GOOD,flow:{...GOOD,ready:true,bidQty:1000,essential:true,strike,detail:'bid +0.25 over 11s.',facts:{badges:[{tone:'plus',text:'bid up'}],tables:[EXIT,QUEUE]}}});
const flowGone=facts=>(s,rr,{strike})=>({position:GOOD,sellers:GOOD,flow:{quality:0,reason:'Building queue history',ready:false,bidQty:1000,essential:true,strike,facts}});
const rowOf=q=>{const c=q.nodes[2],k=c.lastElementChild.children;return {lead:k[0].innerHTML,facts:k[1].innerHTML,end:k[4].innerHTML,small:c.small.textContent,all:k.map(x=>x.innerHTML).join('')};};
const opened=()=>{const q=page(memory(),true);q.w.ApexFlows=flowGood;q.nodes[2].open=true;for(const t of [100.75,101.5,102])q.w.ApexInsights.update(heldOf(t));return q;};
const NOTE='<div class="ins-meta"><i class="ins-aged">Snapshot of 10:03:22 IST · no usable reading since</i></div>',tableOf=(html,name)=>{const m=new RegExp('<table[^>]*><caption>'+name+'[\\s\\S]*?</table>').exec(html);return m&&m[0];};
test('K4-8 an opened row keeps the tables of its last reading, under a line with their time, while its reading is missing',()=>{
  const q=opened(),first=rowOf(q),exit=tableOf(first.facts,'Full-quantity exit'),queue=tableOf(first.facts,'Seven other premiums');
  A.ok(exit&&queue);A.doesNotMatch(first.all,/Snapshot|no usable reading/);
  q.w.ApexFlows=flowGone();for(const t of [102.5,103])q.w.ApexInsights.update(heldOf(t));               // the reading brings no table at all
  const gone=rowOf(q);
  A.equal(gone.lead,'<div class="ins-meta">Unavailable · 30 points held back</div><p>Building queue history</p>');A.equal(gone.small,'Need 10s history');   // the row says that it has no reading now
  A.equal(gone.facts,'');A.equal(gone.end,NOTE+exit+queue,'the tables went with the reading');
  q.w.ApexFlows=flowGood;for(const t of [103.5,104])q.w.ApexInsights.update(heldOf(t));
  const back=rowOf(q);A.equal(back.facts,first.facts);A.equal(back.end,first.end);A.doesNotMatch(back.all,/Snapshot|no usable reading/);
});
test('K4-8 a table the missing reading still brings is shown fresh and once; only the lost one stands under the line',()=>{
  const q=opened(),first=rowOf(q),queue=tableOf(first.facts,'Seven other premiums');
  q.w.ApexFlows=flowGone({tables:[{...EXIT,rows:[['25000CE',7,8]]}]});for(const t of [102.5,103])q.w.ApexInsights.update(heldOf(t));
  const part=rowOf(q);
  A.match(part.facts,/<caption>Full-quantity exit<\/caption>.*<td>7<\/td><td>8<\/td>/);A.equal(part.end,NOTE+queue);
  A.equal(part.all.split('<caption>Full-quantity exit').length,2,'the exit table stands twice');
});
test('K4-8 tables of another trade never stay, and a row that has a reading shows only its own',()=>{
  const q=opened();A.match(rowOf(q).facts,/<table/);
  const next=t=>{const s=heldOf(t);s.pos={...s.pos,key:s.pos.key+'x',t_in:s.pos.t_in+60};s.conductor.alignment={...s.conductor.alignment,key:s.pos.key,t_in:s.pos.t_in};return s;};
  q.w.ApexFlows=flowGone();for(const t of [102.5,103])q.w.ApexInsights.update(next(t));       // the next purchase, its reading missing from the start
  A.doesNotMatch(rowOf(q).all,/<table|Snapshot/);
  const q2=opened();
  q2.w.ApexFlows=(...a)=>{const r=flowGood(...a);return {...r,flow:{...r.flow,facts:{badges:[{tone:'plus',text:'bid up'}]}}};};   // a reading, but no table in it now
  for(const t of [102.5,103])q2.w.ApexInsights.update(heldOf(t));
  const own=rowOf(q2);A.doesNotMatch(own.all,/<table|Snapshot/);A.match(own.facts,/bid up/);A.match(own.lead,/^<div class="ins-meta">Reading \+85/);
});
// ---- row 151, second half: the view names the basis of the price paid ---------------------------------------------------
test('151 the cost of a held trade carries the basis of the price paid: order book, best offer, or the rule\'s price',()=>{
  const cost=fillIn=>{const q=page(memory(),false),s=heldState();s.heroes=data(102,pos).heroes;q.w.apexPanelData=sideFiles();
    q.w.SessionPanel.choose=(st,frame)=>({...frame,pack:{at:st.published_s,analysis:{queue:{k:s.pos.strike+'|'+s.pos.rr,held:true,qty:s.pos.qty,result:{buyFee:300.1,sellFees:312.5,basisKind:'account',even:150.32,fillIn}}}}});
    q.w.ApexInsights.update(s);return q.view().cost;};
  A.deepEqual({...cost('sweep')},{rs:612.6,sell:312.5,points:Math.round(612.6/heldState().pos.qty*100)/100,even:150.32,est:false,basis:'sweep'});
  for(const k of ['touch','ltp'])A.deepEqual([cost(k).basis,cost(k).est],[k,true],k);
  for(const k of [null,undefined,7,'made up'])A.deepEqual([cost(k).basis,cost(k).est],[null,true],String(k));       // not said: the card keeps "estimate"
});
// ---- K4-3: the Panels list of the header ---------------------------------------------------------------------------------
const html=src('index.html').replace(/\r/g,''),ins=src('insights.js').replace(/\r/g,''),plainText=h=>h.replace(/<[^>]+>/g,' ').replace(/&amp;/g,'&').replace(/\s+/g,' ').trim();
const listCode=()=>{const a=ins.indexOf('  const links=[['),b=ins.indexOf('  const titles=new Map(links);',a);A.ok(a>0&&b>a);return ins.slice(a,b);};
const IDS=['insAnchor','insStocks','insFlow','insPosition','insStructure','insSellers'],CARDS=['AVWAP','Nifty 50','Queue change','Open interest','Support & resistance','Seller pressure · wing IV proxy'];
// The sections of index.html as the list's loop meets them: id, aria-label, and the heading with its small print apart.
const sections=()=>[...html.matchAll(/<section\b([^>]*)>([\s\S]*?)<\/section>/g)].map(m=>{
  const at=k=>(new RegExp('\\b'+k+'="([^"]*)"').exec(m[1])||[])[1]||'',h=/<h2>([\s\S]*?)<\/h2>/.exec(m[2]);
  const kids=h?h[1].split(/(<small[\s\S]*?<\/small>)/).map(t=>t.startsWith('<small')?{nodeType:1,nodeValue:null}:{nodeType:3,nodeValue:plainText(t)}):null;
  return {id:at('id'),classList:at('class').split(' '),getAttribute:k=>k==='aria-label'?at('aria-label')||null:null,querySelector:q=>q==='h2'&&kids?{childNodes:kids}:null,h2:kids?kids.filter(k=>k.nodeType===3).map(k=>k.nodeValue).join(' ').trim():''};});
const namesOf=nodes=>new Map(new Function('document','ids','factors',listCode()+';return links;')({querySelectorAll:()=>nodes},IDS,CARDS));
test('K4-3 the fixed names of the Panels list are the headings that stand on the page',()=>{
  const names=namesOf([]);
  const summary=id=>{const m=new RegExp('<details[^>]*\\bid="'+id+'"[^>]*>\\s*<summary>([\\s\\S]*?)</summary>').exec(html);A.ok(m,id);return [plainText(m[1].replace(/<span[\s\S]*?<\/span>/g,' ')),plainText(m[1])];};
  for(const id of ['insHow','insBasket','insReview','insLedger','insMethod','sessionRoom','sessionZones','sessionBreadth','sessionQueue','sessionRisk','sessionHealth','insWatch'])A.equal(names.get(id),summary(id)[0],id);
  const fold=id=>{const at=html.indexOf('id="'+id+'"'),from=html.lastIndexOf('<details class="fold"',at);A.ok(at>0&&from>0,id);return plainText(/<summary><b>([\s\S]*?)<\/b>/.exec(html.slice(from))[1]);};
  A.equal(names.get('proofDetails'),'System and events');A.equal(names.get('proofDetails'),fold('proofDetails'));        // no heading of its own: the fold's
  const six=/<details id="marketEvidence"[^>]*>\s*<summary><span>([^<]+)<\/span>/.exec(html);A.ok(six);A.equal(names.get('marketEvidence'),six[1]);A.equal(six[1],'The six rows (one of the nine readings)');
  // a box with a sub-line or without a heading of its own: the heading it stands under, then words that stand there
  const [head,whole]=summary('insDetails');A.equal(head,'Details');
  for(const id of ['insDetails','insReadout']){const [a,b]=names.get(id).split(' · ');A.equal(a,head,id);A.ok(whole.includes(b),id+': '+b);}
  A.equal(names.get('swatch'),sections().find(x=>x.id==='swatch').h2);
  A.ok(src('held.js').includes("'"+names.get('heldcard')+"'"),'heldcard');A.ok(src('app.js').includes(names.get('peerBooks')+' · '),'peerBooks');
  A.ok(names.get('liveCard').startsWith(sections().find(x=>x.id==='liveCard').getAttribute('aria-label')),'liveCard');
  A.ok(src('live-card.js').includes('TOTAL SCORE')&&/total score$/.test(names.get('liveCard')),'liveCard: the card prints TOTAL SCORE');
  IDS.forEach((id,i)=>A.equal(names.get(id),CARDS[i]));
  for(const old of ['Market evidence','Dashboard status','Score method','Points by factor','Combined reading','Six rows and sentences','One total and one word','How to read the total','All-in scenarios','Level history','Cash anchors','Side Watch'])A.ok(![...names.values()].includes(old),old);
});
test('K4-3 a section is named by its own heading; only one without a heading by its aria-label',()=>{
  const all=sections(),names=namesOf(all);
  A.ok(all.length>=30,'sections found: '+all.length);
  for(const x of all)if(!['swatch','liveCard'].includes(x.id))A.equal(names.get(x.id),x.h2||x.getAttribute('aria-label'),x.id);
  A.deepEqual(['ladder','comparison','sessionTrades','heavy','trace','mmap','oimap','shadow','indb'].map(id=>names.get(id)),
    ['Ten hero contracts','Comparison books',"Today's paper trades",'Heavyweights, last 15 seconds','Futures, last 5 minutes','OI money map','Where the walls are','Shadow books today','Indicator breaches and setups']);
  A.equal(names.size,new Set(names.values()).size,'two entries with one name');
});
test('K4-3 a name the page writes after the list was built is taken when the list is opened ("Trigger")',()=>{
  const a=ins.indexOf('  const links=[['),b=ins.indexOf("  nav.addEventListener('pointerdown',menu);",a);A.ok(a>0&&b>a);
  const all=sections(),vortex=all.find(x=>x.id==='vortex');let label='Trigger';                       // as index.html had it on 25 Dec; a box without a heading of its own
  vortex.getAttribute=k=>k==='aria-label'?label:null;
  const nav={options:[],add(o){this.options.push(o);}},byId=new Map(all.map(x=>[x.id,Object.assign(x,{closest:()=>null})]));
  class Option{constructor(text,value){this.text=text;this.value=value;this.disabled=false;}}
  const el=id=>byId.get(id)||{id,closest:()=>null,getAttribute:()=>null,querySelector:()=>null};
  const made=new Function('document','ids','factors','nav','Option','el','host','watch','let classic=false,paused=null,state={pos:{}};'+ins.slice(a,b)+';return {menu};')
    ({querySelectorAll:()=>all},IDS,CARDS,nav,Option,el,{contains:()=>false},{});
  const text=()=>nav.options.find(o=>o.value==='vortex').text;
  A.equal(text(),'Trigger');
  label='What the two live books wait for';made.menu();            // app.js writes it with its first drawing
  A.equal(text(),'What the two live books wait for');
  A.equal(nav.options.find(o=>o.value==='ladder').text,'Ten hero contracts');A.equal(nav.options.find(o=>o.value==='proofDetails').text,'System and events');
});
// ---- insights.css: the three rules about the header's link list that gave no element a value ---------------------------
test('css: the header\'s link list is styled in style.css alone: no doubled rule in insights.css, and the three are there',()=>{
  const mine=src('insights.css'),theirs=src('style.css');
  A.doesNotMatch(mine,/\.jumps/);
  A.match(theirs,/\.jumps a\[hidden\]\s*\{\s*display:\s*none/);A.match(theirs,/\.jumps a\[aria-current="location"\]\s*\{\s*color:\s*#82e0f7;\s*background:\s*#123144/);
  A.match(theirs,/header\.bar \.bar-top \.jumps:has\(#liveJump\)\s*\{\s*flex-wrap:\s*nowrap/);
  A.ok(html.indexOf('/static/style.css')>0&&html.indexOf('/static/style.css')<html.indexOf('/static/insights.css'),'style.css is loaded on the page, before insights.css');
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' cases of the group score, second pass, 25 December');process.exit(bad?1:0);
