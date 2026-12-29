'use strict';
// 29 Dec: the three level-book cards in sr-paper-view.js. A stand-in page only.
const assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path');
let writes=0;
const nodes=[];
function createElement(tag){
  let label='';
  const el={tag,hidden:false,dataset:{},kids:[],attrs:{},appendChild(n){this.kids.push(n);},
    setAttribute(k,v){this.attrs[k]=v;},addEventListener(k,fn){this['on'+k]=fn;},
    set textContent(v){writes++;label=v;},get textContent(){return label;},
    set innerHTML(v){throw Error('Unsafe insertion '+v);}};
  nodes.push(el);return el;
}
const host=createElement('section'),scope={document:{createElement,getElementById:id=>id==='srPaper'?host:null}};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/sr-paper-view.js'),'utf8'))(scope);
const {render}=scope.ApexSRPaperView;
const day='2026-12-29', at=Date.parse(day+'T11:00:00+05:30')/1000;
let cards=[];
const part=(i,name)=>{const all=[];(function walk(n){if(n.className==='lb-'+name)all.push(n);n.kids.forEach(walk);})(cards[i]);return all[0];};
const flat=book=>({v:1,book,day,at,start:100000,cash:100000,fees:0,closed:0,wins:0,losses:0,signals:0,skipped:0,revision:0,
  pending:null,pos:null,trades:[],warning:'',why:'Waiting for futures at a tested level',watch:null});
const show=(level,now=at,ended=false)=>render(null,now,ended,null,false,null,level);

render(null,at);
cards=nodes.filter(n=>n.className==='lb-card');
// Order on the page: the three cards, then the older pair behind a closed fold.
assert.deepEqual(host.kids.map(n=>n.className),['lb-head','lb-row','lb-older','lb-old','pl-lab']);
assert.deepEqual(cards.map(c=>c.dataset.book),['srLevel','srAgree','srTrap']);
assert.deepEqual(cards.map((c,i)=>part(i,'name').textContent),['Buy at the level','Level and score agree','Failed break']);
const older=host.kids[2], old=host.kids[3];
assert.equal(older.textContent,'▸ Score-record pair (older)');
assert.equal(old.hidden,true);
assert.deepEqual(old.kids.map(n=>n.className),['sp-head','sp-pair']);
assert.ok(host.kids[0].kids.some(n=>n.className==='sp-coverage'),'coverage stays visible even when folded');
assert.equal(nodes.filter(n=>n.tag==='details').length,2,'the pair itself is unchanged inside');
older.onclick();
assert.equal(old.hidden,false);assert.equal(older.attrs['aria-expanded'],'true');assert.equal(older.textContent,'▾ Score-record pair (older)');
older.onclick();
assert.equal(old.hidden,true);
assert.equal(part(0,'badge').textContent,'Waiting');
assert.equal(cards[0].dataset.state,'off');

// Flat, then watching a level.
const level=flat('srLevel'), agree=flat('srAgree'), trap=flat('srTrap');
show({srLevel:level,srAgree:agree,srTrap:trap});
assert.equal(part(0,'badge').textContent,'Flat');
assert.equal(part(0,'booked').textContent,'₹0.00');
assert.equal(part(0,'tally').textContent,'0 won – 0 lost');
assert.equal(part(0,'more').hidden,true);
show({srLevel:{...level,watch:{level:25390,side:'support',strength:72,state:'ready'}},srAgree:agree,
  srTrap:{...trap,watch:{level:25440.5,side:'resistance',strength:55,state:'broken'}}});
assert.equal(part(0,'badge').textContent,'Watching 25,390 support');
assert.equal(cards[0].dataset.state,'watch');
assert.equal(part(0,'line').textContent,'Support 25,390 · strength 72');
assert.equal(part(2,'badge').textContent,'Watching 25,440.5 resistance · broken');
assert.equal(part(1,'badge').textContent,'Flat');

// A flat second with nothing new writes nothing.
const idle={srLevel:level,srAgree:agree,srTrap:trap};
show(idle);
const before=writes;
show({srLevel:{...level,at:at+1},srAgree:{...agree,at:at+1},srTrap:{...trap,at:at+1}},at+1);
show(JSON.parse(JSON.stringify(idle)),at+1);
assert.equal(writes,before);

// Signal waiting for its ask, then holding with every price in sight.
const leg={key:'NIFTY|OPT|2026-12-31|25400|CE',strike:25400,expiry:'2026-12-31',rr:'CE',level:25390,strength:72,side:'support',
  score:22.5,quality:.61,fut:25392,line:25384};
show({...idle,srLevel:{...level,revision:1,signals:1,pending:{...leg,action:'buy',at,reason:'Futures came down to support'}}});
assert.equal(part(0,'badge').textContent,'Buying 25400 CALL');
assert.match(part(0,'line').textContent,/^Futures came down to support · Support 25,390 · strength 72 · waiting for a full-size ask$/);
const pos={...leg,qty:910,entry:105,t_in:at-60,buyFee:66.4,net:2400.5,bid:108,peak:3100,peakAt:at-20,trough:-450,troughAt:at-50,markAt:at-1,trigger:at-61};
const holding={...level,revision:2,signals:1,pos};
show({...idle,srLevel:holding});
assert.equal(part(0,'badge').textContent,'Holding 25400 CALL');
assert.equal(cards[0].dataset.state,'hold');
assert.equal(part(0,'open').textContent,'Open +₹2,400.50');
assert.equal(part(0,'open').dataset.tone,'up');
assert.equal(part(0,'line').textContent,
  'Bought ₹105.00 · 10:59:00 · Bid ₹108.00 · Best +₹3,100.00 · Worst −₹450.00 · Support 25,390 · strength 72 · Out if futures under 25,384');
// An old mark is not shown as today's value.
show({...idle,srLevel:holding},at+3.5);
assert.equal(part(0,'open').textContent,'Open —');
assert.doesNotMatch(part(0,'line').textContent,/Bid/);
show({...idle,srLevel:{...holding,revision:3,pending:{...leg,action:'sell',at,reason:'Level broken'}}});
assert.equal(part(0,'badge').textContent,'Selling 25400 CALL');
assert.match(part(0,'line').textContent,/Level broken$/);

// Sold: the reason on the badge for a minute, the booked figure and the count, the closes behind a fold.
const trade={...pos,t_out:at-5,exit:102,fees:290.15,net:-3020.15,reason:'Level broken',sellTrigger:at-6,sellQuote:at-5.1,sellDepth:at-5.1};
const won={...pos,rr:'PE',key:'k',strike:25400,side:'resistance',level:25440,t_in:at-900,t_out:at-600,exit:127,fees:310,net:19710,reason:'Net target'};
const done={...level,revision:4,signals:2,cash:116689.85,fees:600.15,closed:2,wins:1,losses:1,trades:[trade,won],why:'Sold · Level broken'};
show({...idle,srLevel:done});
assert.equal(part(0,'badge').textContent,'Sold · Level broken');
assert.equal(part(0,'badge').dataset.tone,'down');
assert.equal(part(0,'booked').textContent,'+₹16,689.85');
assert.equal(part(0,'booked').dataset.tone,'up');
assert.equal(part(0,'tally').textContent,'1 won – 1 lost');
assert.equal(part(0,'line').textContent,'Last 25400 CALL · 10:59:00 → 10:59:55 · −₹3,020.15 · Level broken');
const more=part(0,'more'), list=part(0,'list');
assert.equal(more.hidden,false);assert.equal(more.textContent,'▸ Latest closes · 2');
assert.equal(list.hidden,true);
more.onclick();
assert.equal(list.hidden,false);assert.equal(more.textContent,'▾ Latest closes · 2');
const shown=list.kids.filter(n=>!n.hidden);
assert.equal(shown.length,2);
assert.deepEqual(shown[0].kids.map(n=>n.textContent),['25400 CALL · Level broken','10:59:00 → 10:59:55',
  'Support 25,390 · strength 72 · score +22.50 · 61% covered','₹105.00 → ₹102.00 · 910 units','−₹3,020.15',
  'Charges ₹290.15 · Best +₹3,100.00 · Worst −₹450.00 · Futures at signal 25,392']);
assert.equal(shown[0].kids[4].dataset.tone,'down');
assert.match(shown[1].kids[0].textContent,/25400 PUT · Net target/);
// The fold stays as the owner left it across publications; a minute later the badge is plain again.
show({...idle,srLevel:{...done,at:at+70}},at+70);
assert.equal(list.hidden,false);
assert.equal(part(0,'badge').textContent,'Flat');
assert.equal(part(0,'badge').dataset.tone,'even');

// Guards: wrong book, another day, a future clock, a stopped book, a stale record, the session's end.
show({srLevel:agree,srAgree:level,srTrap:trap});
assert.deepEqual([0,1,2].map(i=>part(i,'badge').textContent),['Waiting','Waiting','Flat']);
assert.equal(part(0,'booked').textContent,'');
show({...idle,srLevel:{...done,day:'2026-12-28'}});
assert.equal(part(0,'badge').textContent,'Waiting');
show({...idle,srLevel:done},at-1);
assert.equal(part(0,'badge').textContent,'Waiting');
show({...idle,srLevel:{...done,disabled:true,warning:'<b>Account recovery failed</b>'}});
assert.equal(part(0,'badge').textContent,'Stopped');
assert.equal(part(0,'booked').textContent,'Booked —');
assert.equal(part(0,'warning').textContent,'<b>Account recovery failed</b>');
assert.equal(part(0,'more').hidden,true);
show({...idle,srLevel:holding},at+9);
assert.equal(part(0,'badge').textContent,'Stale · 11:00:00');
show({...idle,srLevel:{...done,ended:true}},at+9,true);
assert.equal(part(0,'badge').textContent,'Session ended');
assert.equal(part(0,'booked').textContent,'+₹16,689.85');
show(null,at,true);
assert.equal(part(0,'badge').textContent,'No record');

// Sizes a person can read, nothing hand-drawn into the page, and no developer words on the cards.
const css=fs.readFileSync(path.join(__dirname,'../apex/static/sr-paper.css'),'utf8');
for(const m of css.matchAll(/font(?:-size)?:[^;]*?(\d+)px/g))assert.ok(Number(m[1])>=12,'no text under 12px: '+m[0]);
const words=[];
for(const c of [host.kids[0],...cards])(function walk(n){words.push(n.textContent);n.kids.forEach(walk);})(c);
assert.doesNotMatch(words.join(' '),/undefined|null|NaN|pending|revision|snapshot|srLevel|srAgree|srTrap/);
console.log('PASS level-book cards · order, fold for the older pair, flat/watching/buying/holding/selling/sold, prices in sight, guards, no idle writes');
