// 29 Dec: the price board of the open trade (eight labelled prices) and the reach of the target by distance, without a browser.
// Every figure is made up. Run: node tests/live_card_prices_29dec.cjs
const A=require('assert'),fs=require('fs'),path=require('path'),S=path.join(__dirname,'..','apex','static');
const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(S,f),'utf8'))(w);
const L=w.ApexLiveCard;
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,5).join(' '));}};
const box=()=>{const o={};return {o,getItem:k=>o[k]??null,setItem(k,v){o[k]=v;}};};
const g={};new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(g);const {STATES,RIG}=g;
const T=RIG.T0;w.ApexBooks={name:c=>({apex_edge:'Pullback after a strong Nifty move',spot_orb45:"Break of the first 45 minutes' range"})[c]||c,short:c=>c};
const ctl=(store=box())=>{let c=0;const k=L.control({store,clock:()=>c,wall:()=>T+c});return {k,store,step:(v,t,s)=>{if(s!=null)c=s;return k.step(v,t);}};};
// the Pullback: bought 136.00 (rule price 135.70), target +20 % and stop −10 % of the rule price, 30 minutes at most
const PB={entry:135.7,paid:136,now:140.1,bid:139.9,ask:140.3,best:151.2,premiumHigh:151.2,premiumLow:131.05,rangeSampled:true,target:162.84,stop:122.13,stopKind:'option',floorArms:null,heldS:430,leavesInS:1370};
const view=(s,x={})=>({...RIG.view(RIG.FOR,{at:T+s}),cost:{rs:612.6,sell:300,even:136.857,est:false,basis:'sweep'},sale:{net:2359,units:715,of:715,ageMs:900},...x});
const held=(s,x={},v={})=>ctl().step(view(s,v),RIG.trade({...PB,at:T+s,...x}),s).m;
const by=(m,k)=>m.board.find(q=>q.k===k),say=q=>[q.label,q.text,q.tag,q.sub];

test('Pullback held: eight tiles in the owner’s order, each with a label, a big figure and one short line',()=>{
  const m=held(430),b=m.board;
  A.deepEqual(b.map(q=>q.label),['BOUGHT AT','NOW','BEST SINCE BUY','LOWEST SINCE BUY','TARGET','STOP','BREAK-EVEN','IF SOLD NOW']);
  A.deepEqual(say(b[0]),['BOUGHT AT','₹136.00','','Rule price ₹135.70']);
  A.deepEqual(say(b[1]),['NOW','₹140.10','+3 %','Bid 139.90 · Ask 140.30']);A.equal(b[1].tone,'for');
  A.deepEqual(say(b[2]),['BEST SINCE BUY','₹151.20','+11.2 %','observed']);A.equal(b[2].tone,'for');
  A.deepEqual(say(b[3]),['LOWEST SINCE BUY','₹131.05','−3.6 %','observed']);A.equal(b[3].tone,'against');
  A.deepEqual(say(b[4]),['TARGET','₹162.84','+20 %','₹22.74 away']);
  A.deepEqual(say(b[5]),['STOP','₹122.13','−10 %','₹17.97 above it']);
  A.deepEqual(say(b[6]),['BREAK-EVEN','₹136.86','','after charges · now ₹3.24 above']);
  A.deepEqual(say(b[7]),['IF SOLD NOW','+₹2,359','+2.4 %','after all charges']);A.equal(b[7].tone,'for');
  for(const q of b)for(const s of say(q))A.doesNotMatch(s,/undefined|NaN|null/);
  A.equal(m.foot,'');A.equal(m.cash.cost,'Charges in and out ₹613');
});
test('stop to target is distance by the same last trade as the tiles, even if the bid crosses a trigger',()=>{
  const h=held(430).hit;
  A.deepEqual([h.value,h.text],[44,'44%']);
  A.equal(h.basis,'Last price · target ₹22.74 away · stop ₹17.97 away');
  A.equal(h.tag,'0% at stop · 100% at target');
  for(const bid of [null,120,141,163])A.deepEqual(held(430,{bid}).hit,h);
  A.equal(held(430,{now:null,bid:121}).hit.value,null);
  for(const [now,text] of [[121,'0%'],[122.13,'0%'],[122.2,'<1%'],[162.8,'>99%'],[162.84,'100%'],[163,'100%']]){
    const z=held(430,{bid:122,now}).hit;A.equal(z.text,text);
    A.equal(z.value===0,now<=122.13);A.equal(z.value===100,now>=162.84);
    A.equal(z.basis.includes('target reached'),now>=162.84);A.equal(z.basis.includes('stop reached'),now<=122.13);
  }
  A.match(held(430,{state:'paused'}).hit.tag,/^Last seen/);
  A.doesNotMatch(fs.readFileSync(path.join(S,'live-card.js'),'utf8'),/CHANCE TO HIT TARGET|counted record/i);
});
test('the entry model describes a premium move independently of the current level and the win history',()=>{
  const chance={p:62.5,p_show:62.5,age:1,source:'held estimate',method:'summit_net_v1',basis:'pair',at:T+430,band:{n:80,won:50,days:18,low:51,high:73}};
  const m=held(430,{chance,entryRace:{touch:60,target:28,stop:36,n:140,minutes:30,guide:false}});
  A.equal(m.hit.entry,'Entry model · premium +20% first 28% · stop first 36% · within 30 min');
  A.equal(m.odds.value,'62.5%');A.equal(m.hit.value,44);
  A.equal(held(430).hit.entry,'');A.match(held(430,{entryRace:{target:27.5,stop:40,guide:true}}).hit.entry,/27\.5% · stop first 40% · outside history$/);
});
test('Opening range held: the target is a Nifty level, the entry model is for the premium',()=>{
  const OR={src:'spot_orb45',entry:149.9,paid:149.9,now:152.4,bid:152.2,ask:152.6,best:155,premiumHigh:155,premiumLow:147.3,target:null,targetNifty:25312.55,niftyToTarget:50.5,stop:134.91,stopKind:'option',stopEst:false,stopNifty:25495.75,niftyToStop:32,floor:null,floorArms:149.9*1.18,delta:-.5,entryRace:{target:23,stop:40,minutes:30}};
  const m=held(300,OR);
  A.deepEqual(say(by(m,'target')),['TARGET · NIFTY','25,312.6','','51 pts away · no fixed option-price target']);
  A.deepEqual(say(by(m,'stop')),['STOP','₹134.91','−10 %','₹17.49 above it · Nifty stop 25,495.8 · lock arms at ₹176.89']);
  A.equal(m.hit.value,Math.round(100*32/(32+50.5)));A.equal(m.hit.text,'39%');
  A.equal(m.hit.basis,'Nifty target 51 pts away · stop 32 pts away');
  A.match(m.hit.entry,/premium \+20% first 23%/);A.doesNotMatch(m.hit.entry,/target|Nifty|record/);
  // the Nifty stop is the nearer one: it is the figure, the option price beside it is "about"
  const ix=held(300,{...OR,stop:141.2,stopKind:'nifty',stopEst:true});
  A.deepEqual(say(by(ix,'stop')).slice(0,2),['STOP · NIFTY','25,495.8']);A.match(by(ix,'stop').sub,/^32 pts away · option about ₹141\.20 · lock arms at ₹176\.89$/);
  A.doesNotMatch(ix.hit.basis,/not counted/);
  // the lock is armed: the floor is the stop, at its own price
  const lk=held(300,{...OR,now:171.45,bid:171.2,best:186.4,premiumHigh:186.4,stop:167.76,stopKind:'floor',floor:167.76,floorArms:null,niftyToTarget:29});
  A.deepEqual(say(by(lk,'stop')),['STOP · LOCKED FLOOR','₹167.76','+11.9 %','₹3.69 above it · Nifty stop 25,495.8']);
  A.match(lk.hit.basis,/option floor nearer, about 7 pts of Nifty away$/);A.equal(lk.hit.value,Math.round(100*7.38/(7.38+29)));
  A.equal(held(300,{...OR,delta:null}).hit.value,null);
  A.equal(held(300,{...OR,delta:-.75}).hit.value,Math.round(100*23.32/(23.32+50.5)));
  A.equal(held(300,{...OR,now:134.9}).hit.value,0);
  A.equal(held(300,{...OR,niftyToTarget:-.1}).hit.value,100);
  const close={...OR,niftyToTarget:.4,niftyToStop:.4,stopKind:'nifty',stopEst:true},j=held(300,close);
  for(const text of [j.hit.basis,by(j,'target').sub,by(j,'stop').sub,L.rail(close).right]){A.match(text,/0\.4 pt away/);A.doesNotMatch(text,/reached/i);}
  A.equal(held(300,{...close,niftyToStop:0}).hit.value,0);
  A.equal(held(300,{...close,niftyToTarget:0}).hit.value,100);
  // an option-price stop nearer than the Nifty stop is the one counted
  const nr=held(300,{...OR,now:148.8,bid:148.8,stop:135.5,niftyToStop:122,niftyToTarget:61});A.equal(nr.hit.value,Math.round(100*26.6/(26.6+61)));A.match(nr.hit.basis,/option-price stop nearer, about 27 pts of Nifty away$/);
  // an armed floor that is not the nearest stop is still named
  A.match(by(held(300,{...OR,floor:140,floorArms:null}),'stop').sub,/floor ₹140\.00 armed$/);
  // the Nifty is not known: no number, and the reason
  const no=held(300,{...OR,niftyToTarget:null});A.deepEqual([no.hit.value,no.hit.text,no.hit.basis,no.hit.tag],[null,'—','Nifty distance to the target not known','']);
  A.match(by(no,'target').sub,/^Nifty distance not known/);
});
test('missing bid, missing low, missing costs: a dash and a short reason, never a guess',()=>{
  let m=held(430,{bid:null,ask:null});A.deepEqual(say(by(m,'now')),['NOW','₹140.10','+3 %','No bid · No ask']);
  m=held(430,{premiumLow:null});A.deepEqual(say(by(m,'low')),['LOWEST SINCE BUY','—','','Not recorded yet']);A.equal(by(m,'best').text,'₹151.20');
  m=held(430,{premiumHigh:null,best:null,premiumLow:null});A.deepEqual(say(by(m,'best')),['BEST SINCE BUY','—','','Not recorded yet']);
  m=held(430,{rangeSampled:false});A.equal(by(m,'best').sub,'');
  m=held(430,{},{cost:null});A.deepEqual(say(by(m,'even')),['BREAK-EVEN','—','','Charges not known yet']);
  m=held(430,{},{sale:null});A.deepEqual(say(by(m,'sold')),['IF SOLD NOW','—','','Awaiting bids']);
  m=held(430,{},{sale:{net:2359,units:715,of:715,ageMs:9000}});A.deepEqual(say(by(m,'sold')).slice(1),['—','','Bids out of date']);
  m=held(430,{paid:null,entry:null});A.deepEqual(say(by(m,'paid')),['BOUGHT AT','—','','Fill price not received yet']);A.equal(by(m,'now').tag,'');
  m=held(430,{state:'paused'});A.match(by(m,'now').sub,/^Last seen \d\d:\d\d:\d\d$/);
  m=held(430,{entry:136});A.equal(by(m,'paid').sub,'715 units');
  m=held(430,{now:136.2,bid:136},{});A.match(by(m,'even').sub,/now ₹0\.66 below$/);
  m=held(430,{},{sale:{net:-1430,units:715,of:715,ageMs:900}});A.deepEqual([by(m,'sold').text,by(m,'sold').tag,by(m,'sold').tone],['−₹1,430','−1.5 %','against']);
});
test('target unknown or stop unknown: the tile and the chance say which is missing',()=>{
  let m=held(430,{target:null});A.deepEqual(say(by(m,'target')),['TARGET','—','','No target set for this trade']);
  A.deepEqual([m.hit.value,m.hit.text,m.hit.basis],[null,'—','No target set for this trade']);
  m=held(430,{stop:null});A.deepEqual(say(by(m,'stop')),['STOP','—','','Stop not set yet']);
  A.deepEqual([m.hit.value,m.hit.text,m.hit.basis],[null,'—','Stop not set yet, so no estimate']);
  m=held(430,{stop:null,floorArms:160.126});A.equal(by(m,'stop').sub,'Stop not set yet · lock arms at ₹160.13');
});
test('time: how long held and the time of day it leaves by, steady from second to second',()=>{
  const c=ctl(),t=s=>RIG.trade({...PB,at:T+s,heldS:s,leavesInS:1800-s});
  const a=c.step(view(430),t(430),430).m.time,b=c.step(view(431),t(431),431.4).m.time;
  A.match(a,/^Held 7m 10s · leaves by \d\d:\d\d · in 22m 50s$/);const by1=x=>/leaves by (\d\d:\d\d)/.exec(x)[1];A.equal(by1(a),by1(b));A.match(b,/^Held 7m 11s · /);
  A.equal(held(430,{leavesInS:0}).time,'Held 7m 10s · leaves now');
  A.equal(c.step(view(430),t(430),850).m.time,a); // frozen snapshot repainted seven minutes later
  A.equal(by1(ctl().step(view(430),t(430),850).m.time),by1(a)); // same after a reload
  A.equal(by1(held(430,{deadline:Date.parse('2026-12-29T14:52:00+05:30')/1000}).time),'14:52');
});
test('the time of a new high or low is the time this tab saw it; a page opened in mid-trade claims none; a reload keeps it',()=>{
  const c=ctl(),t=(s,x)=>RIG.trade({...PB,best:null,premiumHigh:137,premiumLow:135,at:T+s,heldS:s,...x});
  let m=c.step(view(430),t(430),430).m;A.deepEqual([by(m,'best').sub,by(m,'low').sub],['observed','observed']);
  m=c.step(view(440),t(440,{now:142,premiumHigh:142}),440).m;A.match(by(m,'best').sub,/^at \d\d:\d\d · observed$/);A.equal(by(m,'best').text,'₹142.00');A.equal(by(m,'low').sub,'observed');
  c.k.save();m=ctl(c.store).step(view(450),t(450,{now:141,premiumHigh:142}),450).m;A.match(by(m,'best').sub,/^at \d\d:\d\d · observed$/);
  m=ctl(c.store).step(view(450,{fill:T+445}),t(450,{fill:T+445,heldS:5,premiumHigh:140.1}),450).m;A.match(by(m,'best').sub,/^at \d\d:\d\d/);A.equal(by(m,'best').text,'₹140.10');
});
test('an intra-frame high and low across an IST minute boundary retain their separate times',()=>{
  const boundary=Math.ceil((T+400)/60)*60;
  const m=held(boundary-T+.010,{premiumHighAt:boundary-.002,premiumLowAt:boundary+.002});
  const at=x=>'at '+new Date((x+19800)*1000).toISOString().slice(11,16)+' · observed';
  A.equal(by(m,'best').sub,at(boundary-1));A.equal(by(m,'low').sub,at(boundary));
});
test('no trade open, a signal, a sale, the close: no board and no chance',()=>{
  for(const q of ['start','flat','signal','sold','last','closed','shut']){const m=ctl().step(...STATES[q]).m;A.equal(m.board,null,q);A.equal(m.hit,null,q);}
  for(const q of ['for','split','against','target','lock','index','missing','lost','paused','longname']){const m=ctl().step(...STATES[q]).m;A.equal(m.board.length,8,q);
    for(const x of m.board){A.ok(x.label&&x.text,q);for(const s of say(x))A.doesNotMatch(s,/undefined|NaN|null/,q);}A.doesNotMatch(m.hit.text+m.hit.basis+m.hit.tag,/undefined|NaN|null/,q);A.ok(m.hit.value==null||m.hit.value>=1&&m.hit.value<=99,q);}
});

// ---- the page itself: a small stand-in for the browser, enough to mount the card and draw it
function dom(html){
  const mk=(tag,cls)=>{const e={tag,children:[],parent:null,dataset:{},style:{},_cls:cls||'',textContent:'',title:'',hidden:false,_a:{},addEventListener(){},setAttribute(k,v){this._a[k]=v;},getAttribute(k){return this._a[k];},
    get className(){return this._cls;},set className(v){this._cls=v;},get firstElementChild(){return this.children[0]||null;},
    querySelectorAll(sel){const out=[],parts=sel.trim().split(/\s+/).filter(p=>p!=='>'),hit=(n,p)=>p[0]==='.'?(' '+n._cls+' ').includes(' '+p.slice(1)+' '):n.tag===p;
      const walk=n=>{for(const c of n.children){if(hit(c,parts[parts.length-1])){let a=c.parent,i=parts.length-2;while(i>=0&&a&&a!==this.parent){if(hit(a,parts[i]))i--;a=a.parent;}if(i<0)out.push(c);}walk(c);}};walk(this);return out;},
    querySelector(sel){return this.querySelectorAll(sel)[0]||null;},
    set innerHTML(h){this.children=[];let cur=this;for(const m of h.matchAll(/<(\/?)([a-z0-9]+)([^>]*)>/g)){if(m[1])cur=cur.parent;else{const k=mk(m[2],(/class="([^"]*)"/.exec(m[3])||[])[1]);if(/\shidden(\s|$)/.test(m[3]))k.hidden=true;k.parent=cur;cur.children.push(k);cur=k;}}}};return e;};
  const host=mk('section','');host.innerHTML=html||'';return host;
}
test('the card mounts and draws every state; a held trade fills all eight tiles and the chance, a flat one empties them',()=>{
  const win={performance:{now:()=>0},innerWidth:1366};new Function('window',fs.readFileSync(path.join(S,'live-card.js'),'utf8'))(win);
  const host=dom(''),ui=win.ApexLiveCard.mount(host,{watch:f=>f(1200),calm:()=>true});
  const lis=host.querySelectorAll('.lc-board li');A.equal(lis.length,8);
  const draw=(v,t,s)=>{let c=s;const r=win.ApexLiveCard.control({store:box(),clock:()=>c,wall:()=>T+c}).step(v,t);ui.draw(r.m,r.line,r.now);return r.m;};
  const m=draw(view(430),RIG.trade({...PB,at:T+430,entryRace:{touch:60,target:28,stop:36}}),430);
  A.deepEqual(lis.map(li=>li.children[0].textContent),m.board.map(q=>q.label));
  A.deepEqual(lis.map(li=>li.children[1].children[0].textContent),['₹136.00','₹140.10','₹151.20','₹131.05','₹162.84','₹122.13','₹136.86','+₹2,359']);
  A.deepEqual(lis.map(li=>li.dataset.k),['paid','now','best','low','target','stop','even','sold']);
  const one=q=>host.querySelector(q);
  A.equal(one('.lc-hitNum').textContent,'44%');A.equal(one('.lc-hitPin').style.left,'44%');A.equal(one('.lc-hitBar').dataset.shown,'yes');
  A.match(one('.lc-hitBasis').textContent,/^Last price · target ₹22\.74 away · stop ₹17\.97 away/);A.match(one('.lc-race').textContent,/^Entry model · premium \+20% first 28%/);
  A.match(one('.lc-time').textContent,/leaves by/);A.equal(one('.lc').dataset.status,'held');A.equal(one('.lc-receipt').textContent,'');
  for(const q of Object.keys(STATES)){const [v,t]=STATES[q];draw(v,t,5);}
  draw(...STATES.flat,6);A.ok(lis.every(li=>li.children[1].children[0].textContent===''&&li.children[2].textContent===''));A.equal(one('.lc-hitNum').textContent,'');A.equal(one('.lc-hitBar').dataset.shown,'no');A.equal(one('.lc-race').textContent,'');
  A.equal(one('.lc').dataset.status,'flat');
});
test('a queued age refresh cannot undo a direct quote. A queued pause, sale or changed purchase wins',()=>{
  const host=dom(''),listeners={},frames=[];
  let t=RIG.trade({...PB,at:T+430,key:'fill1'}),interval;
  const win={performance:{now:()=>0},innerWidth:1366,localStorage:box(),addEventListener(){},
    document:{readyState:'loading',hidden:false,getElementById:k=>k==='liveCard'?host:null,addEventListener:(k,f)=>listeners[k]=f},
    ResizeObserver:class{observe(){}},matchMedia:()=>({matches:true}),setInterval:f=>interval=f,
    requestAnimationFrame:f=>frames.push(f),ApexTrade:{view:()=>t,quotePending:(key,at)=>key===t.key&&at===(T+431)*1000},ApexInsights:{view:()=>view(430)}};
  new Function('window',fs.readFileSync(path.join(S,'live-card.js'),'utf8'))(win);
  listeners.DOMContentLoaded();frames.shift()();
  const tile=host.querySelectorAll('.lc-board li')[1],now=()=>tile.children[1].children[0].textContent;
  const push=(key,x)=>win.ApexLiveCard.quote(key,x,x-.1,x+.1,(T+431)*1000);
  A.equal(now(),'₹140.10');
  interval();push('fill1',143);push('fill1',144);
  A.equal(now(),'₹144.00');A.equal(tile.children[2].textContent,'Bid 143.90 · Ask 144.10');
  frames.shift()();
  A.equal(now(),'₹144.00');A.equal(tile.children[2].textContent,'Bid 143.90 · Ask 144.10');
  // The model still has the old print until its trailing animation frame.
  // A score notification and age timer can both run in the meantime.
  t={...t,at:T+430.5}; // Same price so the model advanced without sending a trade event.
  push('fill1',145);listeners['apex:view']();
  A.equal(now(),'₹145.00');A.equal(tile.children[2].textContent,'Bid 144.90 · Ask 145.10');
  interval();frames.shift()();A.equal(now(),'₹145.00');
  // A replacement state can fire a synchronous insight event before its
  // account model exists. Never display the previous state's stale mark.
  for(const [incoming,settled] of [[146,146],[147,144]]){
    push('fill1',incoming);
    win.ApexTrade.publicationPending=()=>true;
    win.ApexTrade.quotePending=()=>settled===incoming;
    listeners['apex:view']();A.equal(now(),'₹'+incoming.toFixed(2));
    t={...t,now:settled,at:t.at+1};
    win.ApexTrade.publicationPending=()=>false;
    listeners['apex:trade']({detail:t});listeners['apex:view']();
    frames.shift()();A.equal(now(),'₹'+settled.toFixed(2));
  }
  t={...t,state:'paused',now:142};interval();push('fill1',200);A.equal(now(),'₹144.00');
  frames.shift()();push('fill1',210);A.equal(now(),'₹142.00');
  t={...t,state:'live'};interval();frames.shift()();
  t={...t,key:'fill2',now:120};interval();push('fill1',211);push('fill2',212);A.equal(now(),'₹142.00');
  frames.shift()();push('fill1',213);A.equal(now(),'₹120.00');
  t=STATES.sold[1];interval();push('fill2',214);A.equal(now(),'₹120.00');
  frames.shift()();push('fill2',215);A.equal(now(),'');
});
test('the stylesheet: the board is shown only while held, nothing under 12 px, no faded text',()=>{
  const css=fs.readFileSync(path.join(S,'live-card.css'),'utf8'),sizes=[...css.matchAll(/font(?:-size)?:[^;{}]*?(\d+(?:\.\d+)?)px/g)].map(x=>+x[1]);
  A.ok(Math.min(...sizes)>=12);A.doesNotMatch(css,/grayscale|saturate|opacity/);
  A.match(css,/\.lc-prices \{ display:none; \}/);A.match(css,/\.lc\[data-status=held\] \.lc-prices \{ display:block;/);
  const fig=/\.lc-board b \{[^}]*font:700 (\d+)px/.exec(css),lab=/\.lc-board small \{[^}]*font:700 (\d+)px/.exec(css),hit=/\.lc-hitNum \{[^}]*font:700 (\d+)px/.exec(css);
  A.ok(+fig[1]>=20&&+lab[1]>=12&&+hit[1]>=30);for(const x of css.matchAll(/\.lc-board b \{ font-size:(\d+)px/g))A.ok(+x[1]>=20);
  const js=fs.readFileSync(path.join(S,'live-card.js'),'utf8');A.doesNotMatch(js,/lc-paidHere|lc-print"|lc-quote|lc-market/);
});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' price-board cases');process.exit(bad?1:0);
