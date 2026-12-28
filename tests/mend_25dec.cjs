'use strict';
// 25 Dec evening: what fresh testers proved wrong on the new card and its score. One case for each, made up, no browser.
// The letters are theirs: research/ui30/break/K1.md, K3.md and research/ui30/check/doc194_checks.csv (row numbers).
const A=require('assert'),fs=require('fs'),path=require('path'),S=path.join(__dirname,'..','apex','static');
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,5).join(' '));}};
// ---- the card -------------------------------------------------------------------------------------------------------
const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(S,f),'utf8'))(w);
const g={};new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(g);const {STATES,RIG}=g,L=w.ApexLiveCard,TR=w.ApexScoreTrail,T=1766554614.2;
w.ApexBooks={name:c=>({apex_edge:'Pullback after a strong Nifty move',spot_orb45:"Break of the first 45 minutes' range"})[c]||c,short:c=>({apex_edge:'Pullback',spot_orb45:'Opening range'})[c]||c};
const box=()=>{const o={};return {o,getItem:k=>o[k]??null,setItem(k,v){o[k]=v;}};};
const ctl=(store=box())=>{let c=0;const k=L.control({store,clock:()=>c,wall:()=>T+c});return {k,store,step:(v,t,s)=>{if(s!=null)c=s;return k.step(v,t);}};};
const pend=o=>RIG.trade({status:'pending',netRs:null,netPct:null,bestRs:null,fill:null,heldS:null,leavesInS:null,now:null,paid:null,...o});
test('K1-1 between a signal and its purchase the box of that very book says so, the other waits its turn, a finished one stays finished',()=>{
  const waits=[{src:'apex_edge',side:null,points:null,text:null,used:null},{src:'spot_orb45',side:null,points:null,text:null,used:null}],q=o=>ctl().step(STATES.signal[0],pend({waits,...o})).m.waits.map(x=>x.text);
  A.deepEqual(q({}),['signal now','waits its turn']);A.deepEqual(q({src:'spot_orb45'}),['waits its turn','signal now']);
  A.deepEqual(q({waits:[waits[0],{...waits[1],used:true}]}),['signal now','done for today']);
});
test('K1-1 a box without words from the engine says nothing about signals',()=>{A.equal(ctl().step(null,RIG.flat({waits:[{src:'apex_edge',side:null,points:null,text:null,used:null}]})).m.waits[0].text,'–');});
test('46, K3-17 while a sale waits for its price the card says so: no order to hold beside it, no "leaves in 0s"',()=>{
  const m=ctl().step(STATES.for[0],RIG.trade({why:'selling, waiting for a price',leavesInS:0})).m;
  A.deepEqual([m.own,m.word,m.alt,m.time],['● SELLING, WAITING FOR A PRICE','','BEING SOLD','Held 9m 56s']);A.equal(m.total,STATES.for[0].shown);
  A.match(m.say,/^selling, /);A.equal(ctl().step(STATES.for[0],RIG.trade({leavesInS:0})).m.time,'Held 9m 56s · leaves now');A.equal(ctl().step(...STATES.for).m.own,'● HOLDING');
});
test('24, K3-18 on its last day the option "expires TODAY"',()=>{
  const day=e=>ctl().step({...STATES.for[0],expiry:e},RIG.trade({expiry:e})).m.lots;           // the made-up trade is of 24 December
  A.equal(day('2026-12-29'),'11 lots · expires 29 Dec');const at=STATES.for[0].at,d=new Date((at+19800)*1000).toISOString().slice(0,10);A.equal(day(d),'11 lots · expires TODAY');
});
test('K1-11 "If sold now" is never above what the price now would leave after the charge of selling',()=>{
  const c=(net,rs1,sell)=>ctl().step({...STATES.for[0],sale:{net,units:715,of:715,ageMs:900,est:true},cost:{rs:612.6,points:.86,sell}},RIG.trade({netRs:rs1})).m.money.c;
  A.equal(c(2614,275,310),'If sold now, after charges about −₹35');A.equal(c(2190,2753,310),'If sold now, after charges about +₹2,190');A.equal(c(2614,275),'If sold now, after charges about +₹275');
});
test('K3-4, K2-13 its age is said from 6 seconds on: the bids are 3 to 5 s old on a healthy page, and at 3 s the words came and went',()=>{const c=ms=>ctl().step({...STATES.for[0],sale:{net:2190,units:715,of:715,ageMs:ms}},RIG.trade()).m.money.c;for(const ms of [900,3100,4900,5900])A.doesNotMatch(c(ms),/ s old$/,ms+'');A.match(c(6100),/ · 6 s old$/);A.match(c(14000),/ · 14 s old$/);});
test('K3-19 all the bids are there but the money is not known: no "only 845 of 845"',()=>{const c=o=>ctl().step({...STATES.for[0],sale:o},RIG.trade()).m.money.c;A.equal(c({net:null,units:845,of:845,ageMs:900}),'If sold now: not known yet');A.equal(c({net:null,units:390,of:845,ageMs:900}),'Bids seen take only 390 of 845');});
test('K3-7 a page closed during the trade and opened after the sale: the total is the last one seen, not the one at the sale',()=>{
  const c=ctl();c.step(...STATES.for,0);c.k.save();const f=STATES.for[0].at,clock=s=>new Date((s+19800)*1000).toISOString().slice(11,19),sold=(at)=>({...STATES.sold[1],receipt:{...STATES.sold[1].receipt,in:clock(T),at}});
  // 28 Dec (docs/218 UI-02): after a sale the card is back at the market at once; the sale stands in the receipt line and the LAST TRADE box
  for(const d of [700,4]){const m=ctl(c.store).step(STATES.sold[0],sold(clock(f+d)),3).m;A.deepEqual([m.status,m.alt],['flat','']);A.match(m.foot,/^SOLD \+₹20,810 /);}
});
test('K3-8 the distance to a level is the one between the two printed prices',()=>{const q=lv=>ctl().step({...STATES.for[0],levels:lv},RIG.trade()).m.small[1].text;
  A.equal(q({price:25410.4,above:{at:25449.6,away:39.2},below:{at:25400.4,away:10},ageMs:400}),'▲ 40 to 25,450 · ▼ 10 to 25,400');A.equal(q({price:25477.6,above:{at:25478.2,away:.6},below:null,ageMs:400}),'▲ at 25,478');});
test('K1-8 the levels move slowly: their age is said from 10 seconds on',()=>{const q=ms=>ctl().step({...STATES.for[0],levels:{...STATES.for[0].levels,ageMs:ms}},RIG.trade()).m.small[1].more;A.equal(q(4200),'');A.equal(q(12000),'12 s old');});
test('K3-15 a target that is passed is reached, not "−6 points away"',()=>{const r=x=>L.rail(RIG.trade({target:null,targetNifty:25370,niftyToTarget:x})).right;A.match(r(-6),/^TARGET NIFTY 25,370\.0? ?· reached$|^TARGET NIFTY 25,370 · reached$/);A.match(r(1.2),/ · 1 point away$/);A.match(r(29),/ · 29 points away$/);});
test('K3-16 an option that lost most of its price keeps its own stop: it is no Nifty level',()=>{const r=L.rail(RIG.trade({now:3.02,stop:20.4,paid:30}));A.equal(r.left,'STOP 20.40');A.match(L.rail(RIG.trade({stop:25610.5})).left,/^STOP NIFTY 25,610\.5$/);});
test('152 under the pointer: how far the silent answers could still move the total, and that it decides nothing',()=>{const q=o=>ctl().step({...STATES.missing[0],...o},RIG.trade()).m.totalTip;A.match(q({lo:-4,hi:33.4}),/between −4 and \+33/);A.match(q({}),/buys nothing and sells nothing/i);});
// ---- 25 Dec night, the mender of the card: research/ui30/break/K2.md, K5.md and rows 137, 151 of the checks
const none0={...RIG.flat({waits:[],skipped:[],buysUntil:null,today:{rs:null,won:null,lost:null}}),at:null,ageMs:null,state:'waiting'};          // the trade view before its first publication
test('K2-1 before anything has arrived the card does not say "No trade open", "Live" or "None yet today": a trade may be held',()=>{
  const v0={...STATES.flat[0],total:null,shown:'–',word:'',answered:0,state:'waiting',at:null,ageMs:null,rows:[],other:null,levels:null,stocks:{line:'Waiting for the stocks'}};
  for(const [v,t] of [[v0,none0],[null,none0],[null,null]]){const m=ctl().step(v,t).m;A.deepEqual([m.name,m.own,m.fresh,m.money.c,m.small[0].text,m.skips.none,m.count],['Waiting for data','○ NOT KNOWN YET','WAITING','','Waiting','–','']);A.ok(m.tiles.every(q=>q.text==='–'&&q.sub===''));A.equal(m.alt,'WAITING');}
  const m=ctl().step(...STATES.flat).m;A.deepEqual([m.name,m.own,m.fresh,m.small[0].text,m.skips.none],['No trade open','○ NOT BOUGHT','Live','None yet today','None']);A.equal(m.count,'6 of 6 answered');A.equal(m.tiles[2].sub,'after the buy');
});
test('K2-8 the line about the stocks says its age in a pause, as the levels beside it do',()=>{
  const lab=o=>ctl().step({...STATES.for[0],...o},RIG.trade()).m.small[2].label;
  A.equal(lab({}),'MARKET');A.equal(lab({ageMs:16000,state:'paused'}),'MARKET · 16 s old');A.equal(lab({ageMs:4000,state:'paused'}),'MARKET');
  A.equal(lab({ageMs:16000,state:'paused',stocks:{line:'Waiting for the stocks'}}),'MARKET');
  const line=STATES.for[0].stocks.line;A.equal(lab({stocks:{line,ageMs:42000}}),'MARKET · 42 s old');A.equal(lab({ageMs:16000,state:'paused',stocks:{line,ageMs:21000}}),'MARKET · 21 s old');A.equal(lab({stocks:{line,ageMs:4000}}),'MARKET');
});
test('K2-9 in a pause the money has one age, the one of the price; beside a fresh price, or when they are much older, the bids keep their own',()=>{
  const mo=(tAge,sAge)=>{const m=ctl().step({...STATES.for[0],sale:{net:2190,units:715,of:715,ageMs:sAge}},RIG.trade({ageMs:tAge,state:tAge>3000?'paused':'live'})).m.money;return [m.tag,m.c];};
  A.deepEqual(mo(16000,21000),['16 s old','If sold now, after charges +₹2,190']);A.deepEqual(mo(16000,900),['16 s old','If sold now, after charges +₹2,190']);
  A.deepEqual(mo(400,14000),['','If sold now, after charges +₹2,190 · 14 s old']);A.deepEqual(mo(5000,58000),['5 s old','If sold now, after charges +₹2,190 · 58 s old']);
});
test('137 without a trade the card says what buying and selling the candidate now would cost, when the score gives it',()=>{
  const c=(o,t=STATES.flat[1])=>ctl().step({...STATES.flat[0],...o},t).m.money.c;
  A.equal(c({cost:{inOut:693.6,units:845}}),'Buying and selling now costs about ₹694');A.equal(c({cost:{inOut:0,units:845}}),'No money in a trade');A.equal(c({cost:{rs:612.6,points:.86}}),'No money in a trade');
  A.equal(c({}),'No money in a trade');A.equal(c({cost:{inOut:693.6,units:845},state:'paused',ageMs:9000}),'No money in a trade');A.equal(c({cost:{inOut:693.6,units:845}},STATES.signal[1]),'No money in this yet');
});
test('151 under the pointer on PAID: whether the price of the purchase is from the order book or an estimate',()=>{
  const p=k=>ctl().step({...STATES.for[0],cost:k},RIG.trade()).m.paidTip;
  A.match(p({rs:612.6,sell:300,even:137.1,est:false}),/^PAID: the order book/);A.match(p({rs:612.6,sell:300,even:137.1,est:true}),/^PAID is an estimate: not the order book/);A.match(p({rs:612.6,sell:300,even:null,est:true}),/^PAID is an estimate/);
  A.equal(p(null),'');A.equal(p({rs:612.6,points:.86}),'');A.equal(ctl().step(...STATES.flat).m.paidTip,'');
  A.match(p({rs:612.6,sell:300,even:137.1,est:false,basis:'sweep'}),/^PAID: the order book/);
  A.match(p({rs:612.6,sell:300,even:137.1,est:true,basis:'touch'}),/^PAID is an estimate: the best offer at the purchase/);
  A.match(p({rs:612.6,sell:300,even:null,est:true,basis:'ltp'}),/^PAID is an estimate: the last traded price/);
});
test('K5-8 after the close the day stands big and the last trade under it; a minute after a sale in the session the trade itself stays big',()=>{
  const t={...STATES.closed[1],src:'apex_edge',strike:25350,side:'CE',netRs:-2054,netPct:-1.7};
  let M=ctl().step(null,t).m.money;A.deepEqual([M.label,M.text,M.tone,M.a,M.b,M.c],['TODAY AFTER CHARGES','+₹18,631','for','','2 won · 2 lost','Last trade −₹2,054']);
  M=ctl().step(null,{...t,today:null}).m.money;A.deepEqual([M.label,M.text],['RESULT AFTER CHARGES','−₹2,054']);
  // 28 Dec (docs/218 UI-02): after a sale the card is back at the market at once; the sale stands in the receipt line and the LAST TRADE box
  M=ctl().step(...STATES.sold).m.money;A.deepEqual([M.label,M.text,M.b,M.c],['TODAY AFTER CHARGES','+₹18,631','1 won · 0 lost','No money in a trade']);
});
test('K5-2 before the open the card shows no option, no total, no points and no OLD: it says that the market is not open yet',()=>{
  const pre={...RIG.flat({skipped:[],today:{rs:0,won:0,lost:0}}),state:'none',why:'the market is not open yet',buysOpen:false};
  const one=RIG.view([.3,null,null,null,null,null,null,null,null],{held:false,state:'paused',ageMs:48000});          // one answer of six, as on 24 December at 09:10
  for(const v of [one,{...one,state:'old',ageMs:400000},STATES.flat[0],null]){const m=ctl().step(v,pre).m;
    A.deepEqual([m.name,m.own,m.leg,m.lots,m.total,m.alt,m.word,m.count,m.fresh,m.shows,m.plus],['Market not open yet','○ NOT BOUGHT','No option yet','','–','WAITING','','','Live','none',null]);
    A.ok(m.tiles.every(q=>q.text==='–'&&!/old/.test(q.sub)));A.deepEqual([m.other.text,m.other.more,m.time,m.skips.rows[0].why],['–','','Not buying now','the market is not open yet']);A.equal(m.small[2].text,'Waiting for the stocks');}
  A.equal(ctl().step(one,{...pre,buysFrom:'09:25'}).m.time,'Buys from 09:25');          // a time only when the trade view carries it
  const o=ctl();A.equal(o.step(one,pre,0).m.fresh,'Live');A.equal(o.step(one,pre,70).m.fresh,'OLD');          // the trade view itself stopped: its words are old, and the light says so
  A.match(fs.readFileSync(path.join(S,'app.js'),'utf8'),/v\.why = pre \? "the market is not open yet"/);          // the words the card knows the state by are the trade view's own
});
test('K5-2 after the open option, total and tiles wait together for the first total with enough answers; levels and market stay; then the card is as ever',()=>{
  const c=ctl(),open=RIG.flat({buysOpen:false}),two=RIG.view([.3,null,null,.5,null,null,null,null,null],{held:false,at:T+1});
  let m=c.step(two,open,1).m;A.deepEqual([m.name,m.leg,m.lots,m.total,m.alt,m.count,m.shows,m.fresh],['No trade open','No option yet','waiting for the first answers','–','WAITING','2 of 6 answered','none','Live']);
  A.ok(m.tiles.every(q=>q.text==='–'));A.equal(m.other.text,'–');A.equal(m.small[1].text,'▲ 40 to 25,450 · ▼ 10 to 25,400');A.match(m.small[2].text,/of Nifty seen/);A.equal(m.small[2].label,'MARKET FOR 25500 PUT');
  m=ctl().step({...two,state:'old',ageMs:346000},open,1).m;A.deepEqual([m.fresh,m.count,m.total,m.alt],['WAITING','','–','WAITING']);          // the score of before the open, still there in the first seconds
  m=c.step({...STATES.flat[0],at:T+9},open,9).m;A.deepEqual([m.leg,m.total,m.count,m.shows],['25500 PUT',STATES.flat[0].shown,'6 of 6 answered','now']);
  m=c.step({...two,at:T+12},open,12).m;A.deepEqual([m.leg,m.total,m.word],['25500 PUT',two.shown,'TOO FEW ANSWERS']);          // later in the day a thin total is shown as it is
  A.equal(c.step(two,{...open,state:'none',why:'the market is not open yet'},13).m.total,'–');A.equal(c.step({...two,at:T+20},open,20).m.total,'–');          // a tab left open over the night starts anew
  const h=ctl();h.step(...STATES.for,0);A.equal(h.step({...two,at:T+700},open,3).m.total,two.shown);          // after a trade the day is long begun
});
test('K5-3 the pill near an exit says what happens there and at which price',()=>{
  const near=o=>ctl().step(STATES.for[0],RIG.trade(o)).m.nearText;
  A.equal(near({near:'stop',paid:154.06,now:143.65,stop:138.65}),'⚠ NEAR STOP · TRIGGER 138.65');A.equal(ctl().step(...STATES.lock).m.nearText,'◆ NEAR FLOOR · TRIGGER 167.76');          // 28 Dec: the price there starts the sale; the fill is what the bids give
  A.equal(near({near:'target',target:null,targetNifty:25312.55,niftyToTarget:12}),'◎ NEAR TARGET · TRIGGER NIFTY 25,312.6');A.equal(near({near:'target'}),'◎ NEAR TARGET · TRIGGER 163.20');A.equal(near({near:'target',now:3.02,stop:25610.5,target:25380}),'◎ NEAR TARGET · TRIGGER NIFTY 25,380');
  A.equal(near({near:'stop',stop:128.6,stopEst:true,stopNifty:25495.75,stopKind:'nifty'}),'⚠ NEAR STOP · TRIGGER NIFTY 25,495.8');A.equal(near({near:'stop',stop:25610.5}),'⚠ NEAR STOP · TRIGGER NIFTY 25,610.5');
  A.equal(near({}),'');A.equal(near({near:'stop',stop:null}),'⚠ NEAR STOP');A.equal(ctl().step(...STATES.flat).m.nearText,'');A.equal(ctl().step(...STATES.against).m.near,'stop');A.equal(ctl().step(...STATES.lock).m.near,'lock');          // the frame's colour and the words said aloud go by the old names
  A.match(ctl().step(...STATES.lock).m.say,/near the floor trigger$/);
});
test('K5-9 the two boxes of the books carry the complete names, the same as the heading',()=>{
  const m=ctl().step(...STATES.flat).m;A.deepEqual(m.waits.map(x=>x.name),[w.ApexBooks.name('apex_edge'),w.ApexBooks.name('spot_orb45')]);A.equal(ctl().step(...STATES.index).m.name,m.waits[1].name);
  const keep=w.ApexBooks;w.ApexBooks=null;try{A.deepEqual(ctl().step(STATES.flat[0],RIG.flat({waits:[{src:'apex_edge',name:'Pullback after a strong Nifty move',short:'Pullback',side:'PE',points:25}]})).m.waits.map(x=>x.name),['Pullback after a strong Nifty move']);}finally{w.ApexBooks=keep;}
});
test('K5-18 the option with the best score is not called a candidate, and after the close none is offered',()=>{
  A.equal(ctl().step(...STATES.flat).m.lots,'best score now');const c=ctl();c.step(RIG.view(RIG.FOR,{at:T+1015}),STATES.for[1],0);A.equal(c.step(...STATES.sold,2).m.small[0].label,'LAST TRADE');
  const t={...STATES.closed[1],src:'apex_edge',strike:25500,side:'PE',netRs:20810};for(const v of [null,STATES.sold[0]]){const s=ctl().step(v,t).m.small[0];A.deepEqual([s.label,s.text,s.more,s.tone],['LAST TRADE','+₹20,810','25500 PUT','for']);}
  for(const q of Object.keys(STATES)){const m=ctl().step(...STATES[q]).m;A.notEqual(m.lots,'best candidate',q);A.doesNotMatch(m.small.map(x=>x.label).join(),/CANDIDATE/,q);}
});
test('K5-6 a tile of one to three points is marked pale; four and more, and nought, are as before; sign and arrow stay',()=>{
  const m=ctl().step(RIG.view([.09,-.18,.27,.36,-.27,.99,0,-.36,.18]),RIG.trade()).m;          // points 1, −2, 3, 4, −3, 11, 0, −4, 2
  A.deepEqual(m.tiles.map(q=>q.text),['▲ +1','▼ −2','▲ +3','▲ +4','▼ −3','▲ +11','● 0','▼ −4','▲ +2']);A.deepEqual(m.tiles.map(q=>q.low),[true,true,true,false,true,false,false,false,true]);
  A.deepEqual(m.tiles.map(q=>q.tone),['for','against','for','for','against','for','even','against','for']);A.ok(ctl().step(...STATES.flat).m.tiles.every(q=>q.text!=='–'||q.low===false));
  const css=fs.readFileSync(path.join(S,'live-card.css'),'utf8'),js=fs.readFileSync(path.join(S,'live-card.js'),'utf8');A.match(css,/\.k-for\.low \{ background:/);A.match(css,/\.k-against\.low \{ background:/);A.doesNotMatch(css,/opacity/);
  A.match(js,/q\.hollow \? ' hollow' : q\.low && !q\.wait \? ' low' : ''/);          // an old tile and a last answer that does not count keep their own look
});
test('K5-10 the label over the money of a held trade is RESULT NOW, ahead or behind; after the sale it is the result after charges',()=>{
  for(const rs1 of [8260,-112432,0,40,-40])A.equal(ctl().step(STATES.for[0],RIG.trade({netRs:rs1})).m.money.label,'RESULT NOW',rs1+'');
  A.equal(ctl().step(...STATES.sold).m.money.label,'TODAY AFTER CHARGES');A.equal(ctl().step(...STATES.flat).m.money.label,'TODAY AFTER CHARGES');
});
test('K2-15 after the last purchase time a box without words from the engine says that nothing is bought now, not a bare dash',()=>{
  const waits=[{src:'apex_edge',side:null,points:null,text:null,used:null},{src:'spot_orb45',side:null,points:null,text:null,used:true}],q=o=>ctl().step(STATES.flat[0],RIG.flat({waits,...o})).m.waits.map(x=>x.text);
  A.deepEqual(q({buysOpen:false}),['not buying now','done for today']);A.deepEqual(q({buysOpen:true}),['–','done for today']);A.deepEqual(q({}),['–','done for today']);
  A.deepEqual(ctl().step(null,{...RIG.flat({waits}),state:'none',why:'the market is not open yet',buysOpen:false}).m.waits.map(x=>x.text),['not buying now','done for today']);          // and before the open, 09:00 to 09:15
});
test('K2-16 a pause while the stocks are still waited for: the words about buyers and sellers say their age',()=>{
  const o=x=>ctl().step({...STATES.for[0],stocks:{line:'Waiting for the stocks'},queue:{line:'No clear buyer or seller'},...x},RIG.trade()).m.small[2];
  A.equal(o({ageMs:16000,state:'paused'}).more,'No clear buyer or seller · 16 s old');A.equal(o({}).more,'No clear buyer or seller');A.equal(o({ageMs:4000,state:'paused'}).more,'No clear buyer or seller');
  A.equal(o({ageMs:16000,state:'paused',queue:{line:'Waiting for order changes'}}).more,'Waiting for order changes');
  const s=ctl().step({...STATES.for[0],ageMs:16000,state:'paused'},RIG.trade()).m.small[2];A.deepEqual([s.label,s.more],['MARKET · 16 s old','Buyers lifting the ask']);          // one age in the box
});
test('beside the stop and the profit lock: what a sale there would leave after charges, to ten rupees, standing still; none for a Nifty level',()=>{
  // 780 units paid 149.90, charge of buying 76.20; now 150.55, where selling costs 249.10. At the stop 135.50 the page's own charges are 226.50:
  // (135.50 − 149.90) × 780 − 76.20 − 226.50 = −11,534.70. The card has the charge at the price now and takes it in proportion: −11,532.40.
  const buy=76.2,net=px=>(px-149.9)*780-buy,v={...STATES.for[0],cost:{rs:325.3,sell:249.1,even:150.32,est:false}},t=RIG.trade({src:'spot_orb45',lots:12,units:780,paid:149.9,now:150.55,netRs:net(150.55),stop:135.5,target:null,targetNifty:25312.55,niftyToTarget:60});
  const c=ctl();A.equal(c.step(v,t,0).m.rail.left,'STOP 135.50 · −₹11,530');
  A.equal(c.step({...v,cost:{...v.cost,sell:300}},{...t,now:143,netRs:net(143)},2).m.rail.left,'STOP 135.50 · −₹11,530');          // the charge of selling moved: the figure stands
  A.equal(c.step({...v,cost:{...v.cost,sell:237.8}},{...t,now:143,netRs:net(143),stop:140},3).m.rail.left,'STOP 140.00 · −₹8,030');          // the stop moved: counted anew. (140 − 149.90) × 780 − 76.20 − 233.30 = −8,031.50
  const l=STATES.lock[1],r=ctl().step({...STATES.lock[0],cost:{rs:357,sell:281,even:150.32,est:false}},l).m.rail;A.deepEqual([r.left,r.marks.map(q=>q.text)],['',['PAID 149.90','FLOOR TRIGGER 167.76 · +₹13,580']]);
  A.equal(ctl().step({...STATES.index[0],cost:v.cost},STATES.index[1]).m.rail.left,'STOP about 128.60 · NIFTY 25,495.8');A.equal(ctl().step(v,RIG.trade({stop:25610.5,target:25380})).m.rail.left,'STOP NIFTY 25,610.5');
  A.equal(ctl().step(...STATES.for).m.rail.left,'STOP 122.40');A.equal(ctl().step({...v,strike:25400},t).m.rail.left,'STOP 135.50');A.equal(L.rail(t).left,'STOP 135.50');          // charges not known, or another option's: no figure
  for(const q of [ctl().step(v,t).m.rail,r,ctl().step(v,{...t,now:136.2,netRs:net(136.2),near:'stop'}).m.rail]){const xs=L.spread(q.marks,q.left,q.right,1196,8.6),wide=x=>x.length*8.6+14;          // the bar at 1280
    for(let i=1;i<xs.length;i++)A.ok(xs[i]-7>=xs[i-1]-7+wide(q.marks[i-1].text)-1);if(xs.length){A.ok(xs[0]-7>=wide(q.left)-1);A.ok(xs[xs.length-1]-7+wide(q.marks[xs.length-1].text)<=1196-wide(q.right)+1);}}
});
test('a tile without an answer prints a dash and no word; how many answered stands once, under the word of the total',()=>{
  for(const q of Object.keys(STATES)){const m=ctl().step(...STATES[q]).m,bare=m.tiles.filter(x=>x.text==='–');A.ok(bare.every(x=>x.sub!=='waiting'),q);if(bare.some(x=>!x.sub)&&!['closed','shut'].includes(q))A.ok(/ of \d answered$/.test(m.count)||m.alt==='WAITING'||m.alt==='NOT KEPT',q+' '+m.count+' '+m.alt);}
  const m=ctl().step(...STATES.reload).m;A.deepEqual([m.tiles[0].text,m.tiles[0].sub,m.count],['–','','8 of 9 answered']);A.equal(ctl().step(...STATES.missing).m.tiles[1].sub,'waiting · 42 s');          // a last answer that does not count keeps its word
  const shut=ctl().step(null,{...STATES.closed[1],src:'apex_edge',strike:25350,side:'CE',netRs:-2054}).m;A.equal(shut.alt,'NOT KEPT');A.ok(shut.tiles.every(q=>q.text==='–'&&q.sub===''));          // after the close with no total kept: nine dashes, not nine times "no answer"
  const c=ctl();c.step(RIG.view(RIG.FOR.map((x,i)=>i===6?null:x),{at:T+1015}),STATES.for[1],0);A.deepEqual(c.step(...STATES.sold,2).m.tiles.map(q=>q.sub).filter(Boolean),['after the buy','after the buy','after the buy']);          // 28 Dec: after a sale the tiles are the market's again, and three of them speak only for a held trade
});
test('K5-13 in a window of 700 to 1100 px the total and the money stand side by side and the line of the total below them',()=>{
  const css=fs.readFileSync(path.join(S,'live-card.css'),'utf8'),m=css.match(/^@media \(min-width:700px\) and \(max-width:1100px\) \{(.*)\}\s*$/m);A.ok(m,'no rule for 700 to 1100 px');
  A.match(m[1],/\.lc-body \{ grid-template-columns:1fr 1fr; \}/);A.match(m[1],/\.lc-body > \.lc-mid \{ order:3; grid-column:1\/-1; \}/);A.doesNotMatch(m[1],/opacity/);
});
// ---- the line of the score
const K='25500 PUT|2026-12-29|1',go=(k,s,v,x={})=>k.push({key:K,tin:T,at:T+s,total:v,n:9,of:9,whole:true,...x});
test('K1-3 the line says "since bought" only when its first total is the one at the purchase',()=>{
  const a=TR.create({store:box(),clock:()=>0});go(a,.5,51,{n:6,whole:false});go(a,4,31);go(a,5,31);A.equal(TR.words(a.view()).since,'No change since the first full score (was +31)');A.equal(TR.words(a.view()).plain,'0 since the first full score');
  const b=TR.create({store:box(),clock:()=>0});go(b,1,31);go(b,5,36);A.equal(TR.words(b.view()).since,'+5 since bought (was +31)');A.equal(TR.words(b.view()).plain,'+5 since bought');
  const c=TR.create({store:box(),clock:()=>0});for(let s=0;s<=TR.CFG.settle;s++)go(c,s,10,{n:7,whole:false});go(c,30,20,{n:8});A.equal(TR.words(c.view()).since,'+10 since the first score (was +10 on 7 answers)');A.equal(TR.words(c.view()).plain,'+10 since the first score');
});
test('K1-13 the line counts with the printed total, not with a hidden decimal',()=>{const c=ctl(),v=(s,total,shown)=>({...RIG.view(RIG.FOR,{at:T+s}),total,shown});c.step(v(1,6,'+6'),RIG.trade({heldS:1}),1);const r=c.step(v(9,19.7,'+19'),RIG.trade({heldS:9}),9);A.deepEqual([r.line.total,r.line.start.change],[19,13]);});
test('K3-11 the highest and lowest move in the same moment as the total',()=>{const nodes={},h={classList:{add(){}},querySelector:q=>nodes[q]??={getContext:()=>new Proxy({},{get:()=>()=>{},set:()=>true}),width:0,height:0}};
  const m=TR.mount(h,{watch:f=>f(600,100)}),k=TR.create({store:box(),clock:()=>0});go(k,1,20);go(k,9.1,25);m.draw(k.view());A.match(nodes['.sct-ends'].textContent,/high \+25/);go(k,9.6,31);m.draw(k.view());A.match(nodes['.sct-ends'].textContent,/high \+31/);});
test('K5-12 one arrow on the line, the last minute; the change since the purchase is a plain signed number beside it, never a second arrow',()=>{
  const nodes={},h={classList:{add(){}},querySelector:q=>nodes[q]??={getContext:()=>new Proxy({},{get:()=>()=>{},set:()=>true}),width:0,height:0}},m=TR.mount(h,{watch:f=>f(600,100)});
  const k=TR.create({store:box(),clock:()=>0});go(k,1,40);for(let s=2;s<=70;s++)go(k,s,s<5?40-7.5*(s-1):10+(s-5)*20/65);          // down since bought, up in the last minute
  let w=TR.words(k.view());A.deepEqual([w.back,w.plain,w.since],['▲ 18 in the last minute','−10 since bought','−10 since bought (was +40)']);A.doesNotMatch(w.plain+w.since,/[▲▼●]/);
  m.draw(k.view());A.deepEqual([nodes['.sct-back'].textContent,nodes['.sct-back'].className,nodes['.sct-since'].textContent,nodes['.sct-since'].className??''],['▲ 18 in the last minute','sct-back sct-good','−10 since bought','']);
  A.match(h.title,/^−10 since bought \(was \+40\)\. Highest \+40 /);
  const j=TR.create({store:box(),clock:()=>0});go(j,1,31);go(j,5,36);w=TR.words(j.view());A.deepEqual([w.back,w.plain],['Just bought','+5 since bought']);          // no minute yet: a word, no arrow
  w=TR.words(j.view(),true);A.deepEqual([w.back,w.plain],['Final','+5 since bought']);A.deepEqual([TR.words(null).back,TR.words(null).plain,TR.words(null,true).back],['The line starts at the purchase','','No line was kept']);
});
// ---- the score -------------------------------------------------------------------------------------------------------
const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),stop="test('fold closed: word";A.ok(js.indexOf(stop)>0);
const log=console.log;console.log=()=>{};
const {E,page,memory,data,pos,heldOf}=new Function('require','__dirname',js.slice(0,js.indexOf(stop))+';return {E,page,memory,data,pos,heldOf}')(require,__dirname);console.log=log;
const IDS=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'];
const call=(total,holding=true,k=5)=>({total,n:total==null?0:k,of:9,holding,rows:IDS.map((id,i)=>({id,label:id,weight:1,x:total!=null&&i<k?total/100:null})),...E.callState(total,total==null?0:k,holding)});
const hero=(s,strike,rr)=>({...s.heroes.find(h=>h.rr===rr),strike}),chain=(t,atm)=>{const s=data(t);return {...s,atm,heroes:[24950,25000,25050,25100,25150].flatMap(k=>['CE','PE'].map(rr=>hero(s,k,rr)))};};
const flat=()=>{const q=page(memory(),false);q.by={};q.w.ApexEvidence.callTotal=(s,a)=>call(q.by[a.strike+a.side]??0,!!s.pos,q.k??5);q.see=s=>{q.w.ApexInsights.update(s);const v=q.view();return [v.strike,v.side,v.shown];};return q;};
test('K1-2 from the signal to the purchase the option of the signal has its own score, not a dash',()=>{
  const q=flat();q.by={'25000CE':10,'25000PE':50,'25050PE':43,'25050CE':-40};A.deepEqual(q.see(chain(101,25000)),[25000,'PE','+50']);
  const key='NIFTY|OPT|'+data(101).w0+'|25050|PE';A.deepEqual(q.see({...chain(101.5,25000),pos_pending:{key}}),[25050,'PE','+43']);
  const v=q.view();A.deepEqual([v.other.strike,v.other.side,v.other.shown],[25050,'CE','−40']);A.deepEqual(q.see(chain(102.5,25000)),[25000,'PE','+50']);
});
test('K1-5 the strike shown waits ten seconds before it follows the Nifty to the next one, goes at once when it is two away, and starts new after a trade',()=>{
  const q=flat();q.by={'25000PE':62,'25050PE':43,'25100PE':20,'25050CE':1,'25000CE':1,'25100CE':1};q.see(chain(101,25000));
  A.deepEqual([[102,25050],[102.5,25000],[103,25050],[112.5,25050]].map(([t,k])=>q.see(chain(t,k))[0]),[25000,25000,25000,25000]);A.equal(q.see(chain(113.1,25050))[0],25050);
  const r=flat();r.by=q.by;r.see(chain(101,25000));A.equal(r.see(chain(102,25100))[0],25100);
});
test('K1-4 a total that wobbles round the line of 20 writes no small text that comes and goes',()=>{const q=flat();for(const [t,x] of [[102,24],[103,18],[104,21],[105,17]]){q.by={'25000CE':x};q.w.ApexInsights.update(heldOf(t));A.equal(q.view().note,'',t);}A.equal(q.view().word,'HOLD');});
test('K1-6 a pause says "data check", not the whole sentence of the engine',()=>{const src=fs.readFileSync(path.join(S,'insights.js'),'utf8');A.match(src,/\^data guard · \.\*\/,'data check'\)/);});
test('K1-12, K3-2 after a silence the total stands, with its age, until as many answers are back; five seconds at most',()=>{
  const q=flat();q.by={'25000CE':30};q.k=9;const see=t=>{q.w.ApexInsights.update(heldOf(t));const v=q.view();return [v.shown,v.answered,v.at];};
  see(102);see(103);q.k=6;q.by={'25000CE':-44};A.deepEqual(see(108),['+30',9,103]);A.deepEqual(see(108.5),['+30',9,103]);q.k=9;q.by={'25000CE':28};A.deepEqual(see(109),['+28',9,109]);
  q.k=6;q.by={'25000CE':12};A.deepEqual(see(110),['+12',6,110]);                                  // no silence before it: shown at once
  q.k=9;see(111);q.k=6;A.deepEqual(see(116).slice(0,2),['+12',9]);A.deepEqual(see(121.2).slice(0,2),['+12',6]);                      // not back after five seconds: shown as it is
});
test('K3-14 "2 of 9 answered" stands once, in its own place',()=>{const q=flat();q.k=2;q.by={'25000CE':30};for(let t=102;t<=108;t++)q.w.ApexInsights.update(heldOf(t));const v=q.view();A.deepEqual([v.note,v.answered,v.word],['',2,'TOO FEW ANSWERS']);});
test('K1-8 the levels belong to the Nifty future: another strike has them at once, with their true age',()=>{
  const q=flat(),none={quality:0,value:null,pending:true,reason:'x'};let on=true;q.by={'25000PE':50,'25050PE':50};
  q.w.ApexLevels=()=>({structure:on?{...none,facts:{ruler:{price:25010,above:{at:25050,away:40,tested:true,held:2,failed:1},below:{at:25000,away:10,tested:false,held:0,failed:0}}}}:none,anchor:{...none,forStrike:()=>none}});
  q.see(chain(101,25000));A.ok(q.view().levels);on=false;const key='NIFTY|OPT|'+data(101).w0+'|25050|PE';q.see({...chain(103,25000),pos_pending:{key}});const v=q.view();A.equal(v.strike,25050);A.ok(v.levels,'waiting for the levels');A.ok(v.levels.ageMs>=2000&&v.levels.ageMs<2500,v.levels.ageMs+'');A.equal(v.levels.line,'Room down 10 · not tested yet');
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' cases of the evening of 25 December');process.exit(bad?1:0);
