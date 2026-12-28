'use strict';
// Doc 195, agent 05: the price that gives the money back, on the live card. No browser, no server, no engine.
//   node tests/even_price_195.cjs        (the eight trades are the account's own of 23 and 24 December 2026)
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const S=path.join(__dirname,'..','apex','static'),SLICE=1755;
let n=0,bad=0;const test=(s,f)=>{n++;try{f();console.log('ok  ',s);}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,3).join(' | '));}};
const box={ApexLevels:{cross:()=>null,source:()=>({a:null,b:null})},evidenceObserver:false};
vm.runInNewContext(fs.readFileSync(path.join(S,'insight-research.js'),'utf8'),{window:box,console,Intl,Math,Number,JSON,Date});const R=box.ApexResearch;
const w={performance:{now:()=>0}};for(const f of ['score-trail.js','live-card.js'])new Function('window',fs.readFileSync(path.join(S,f),'utf8'))(w);const L=w.ApexLiveCard;
const g={};new Function('window',fs.readFileSync(path.join(__dirname,'live_card_25dec_states.js'),'utf8'))(g);const RIG=g.STATES&&g.RIG;
// even_price_195.json: quantity, paid, charge of buying, sold at, booked result, and the recorded seconds near break-even
const TR=JSON.parse(fs.readFileSync(path.join(__dirname,'even_price_195.json'),'utf8'));
const pos=t=>({entry:t.paid,true_fill:true,fill_entry:t.paid,buy_fee:t.buyFee,fill_in:t.fillIn});
const net=(t,px)=>R.heldResult(R.heldBasis(pos(t),t.qty,SLICE),t.qty,px*t.qty,R.fees(t.qty,px*t.qty,false,SLICE)).netRs;

test('sold at the real price, the result is the booked one, to the paisa',()=>{for(const t of TR)A.ok(Math.abs(net(t,t.sold)-t.booked)<=.011,t.when+' '+net(t,t.sold)+' '+t.booked);});
test('sold at the break-even price the whole quantity gives back exactly what was paid; at the price paid it loses both charges',()=>{for(const t of TR){
  const r=R.heldResult(R.heldBasis(pos(t),t.qty,SLICE),t.qty,t.paid*t.qty,R.fees(t.qty,t.paid*t.qty,false,SLICE));
  A.ok(r.even>t.paid,'no break-even price');A.ok(Math.abs(net(t,r.even))<1,t.when+' '+net(t,r.even));A.ok(net(t,Math.ceil(r.even*100)/100)>=-.5);
  A.ok(net(t,t.paid)<-250&&net(t,t.paid)>-360,String(net(t,t.paid)));}});
test('the break-even price does not move with the market, and is the same with no bid to sell to',()=>{const t=TR[0],hb=R.heldBasis(pos(t),t.qty,SLICE),a=[.5,1,1.4].map(k=>R.heldResult(hb,t.qty,t.paid*k*t.qty,R.fees(t.qty,t.paid*k*t.qty,false,SLICE)).even);A.equal(a[0],a[1]);A.equal(a[1],a[2]);A.equal(R.heldResult(hb,t.qty,null,null).even,a[0]);A.ok(a[0]>0);});
test('no price is invented: a print, a missing charge, the source book, two slices',()=>{const t=TR[0],e=p=>R.heldResult(R.heldBasis(p,t.qty,SLICE),t.qty,1,1).even;
  A.equal(e({...pos(t),fill_in:'ltp'}),null);A.equal(e({...pos(t),buy_fee:null}),null);A.equal(e({entry:t.paid}),null);
  const q=2600,p={...pos(t),buy_fee:R.fees(q,t.paid*q,true,SLICE)},x=R.heldResult(R.heldBasis(p,q,SLICE),q,1,1).even;A.ok(Math.abs(x*q-R.fees(q,x*q,false,SLICE)-t.paid*q-p.buy_fee)<2);});

const T=1766554614.2,ctl=()=>L.control({store:{getItem:()=>null,setItem(){}},clock:()=>0,wall:()=>T});
const V=o=>({...RIG.view(RIG.FOR),...o});
const card=(t,now,sale,o={})=>{const even=R.heldResult(R.heldBasis(pos(t),t.qty,SLICE),t.qty,1,1).even,px=now*t.qty,ch=t.buyFee+R.fees(t.qty,px,false,SLICE);
  return ctl().step(V({sale:sale==null?null:{net:sale,units:t.qty,of:t.qty,ageMs:900},cost:{rs:Math.round(ch*100)/100,points:1,even,est:t.fillIn!=='sweep'},...o}),RIG.trade({units:t.qty,paid:t.paid,now,netRs:px-t.paid*t.qty-t.buyFee,stop:t.paid*.9,target:t.paid*1.2,best:Math.max(now,t.paid)})).m;};
const TEN=TR.find(t=>t.when==='24 Dec 10:00:13'),ELEVEN=TR.find(t=>t.when==='24 Dec 11:06:54');      // bought at the best offer; bought by walking the visible offers
test('the card says the price and the charges, in seven words; “about” when the purchase was booked at the best offer',()=>{let m=card(ELEVEN,154.0615,-700);A.equal(m.money.d,'Break-even 154.49 · charges ₹356');
  m=card(TEN,149.9,-650);A.equal(m.money.d,'Break-even about 150.32 · charges ₹324');A.ok(m.money.d.split(/\s+/).length<=7);});
test('without the price the charges keep their own name; nothing is called the whole cost',()=>{const t=TEN,m=card(t,150,-600,{cost:{rs:324.6,points:.43,even:null}});A.equal(m.money.d,'Charges in and out ₹325');A.equal(card(t,150,-600,{cost:null}).money.d,'Charges in and out not known yet');});
test('a mark on the bar just right of PAID, and never when the price is unknown',()=>{const r=card(TEN,152,900).rail,p=r.marks.find(q=>q.k==='PAID');A.ok(r.even>p.at&&r.even-p.at<2.5,JSON.stringify([r.even,p.at]));A.equal(card(TEN,152,900,{cost:{rs:324.6,points:.43}}).rail.even??null,null);});
test('between PAID and break-even: the bar is not green, and the profit is not green while a sale loses',()=>{const m=card(TEN,150.2,-420);A.equal(m.rail.tone,'against');A.equal(m.money.tone,'even');A.equal(m.money.aTone,'even');A.match(m.money.text,/^\+₹/);});
test('past it, with a sale that leaves money: green; without a fresh sale figure the price decides; at a loss: red',()=>{
  let m=card(TEN,151.5,900);A.deepEqual([m.rail.tone,m.money.tone],['for','for']);
  m=card(TEN,151.5,null);A.equal(m.rail.tone,'for');m=card(TEN,150.2,null);A.equal(m.rail.tone,'against');
  m=card(TEN,151.5,-50,{sale:{net:-50,units:TEN.qty,of:TEN.qty,ageMs:14000}});A.equal(m.rail.tone,'for');            // a figure 14 s old colours nothing
  m=card(TEN,148,-3000);A.deepEqual([m.rail.tone,m.money.tone],['against','against']);});
test('from the publication to the card: the price travels through the page’s own view',()=>{
  const js=fs.readFileSync(path.join(__dirname,'live187_panel.cjs'),'utf8'),log=console.log;console.log=()=>{};
  const {page,memory,data,pos:P,heldState,sideFiles}=new Function('require','__dirname',js.slice(0,js.indexOf("test('fold closed: word"))+';return {page,memory,data,pos,heldState,sideFiles}')(require,__dirname);console.log=log;
  const q=page(memory(),false),s=heldState(),t=TEN;s.heroes=data(102,P).heroes;Object.assign(s.pos,{qty:t.qty,...pos(t)});q.w.apexPanelData=sideFiles();
  const hb=R.heldBasis(s.pos,t.qty,SLICE),result=R.heldResult(hb,t.qty,150*t.qty,R.fees(t.qty,150*t.qty,false,SLICE));
  q.w.SessionPanel.choose=(st,frame)=>({...frame,pack:{at:st.published_s,analysis:{queue:{k:s.pos.strike+'|'+s.pos.rr,held:true,qty:t.qty,result:JSON.parse(JSON.stringify(result))}}}});
  q.w.ApexInsights.update(s);const c=q.view().cost;A.ok(c,'no cost in the view');A.equal(c.even,result.even);A.equal(c.est,true);A.ok(Math.abs(c.even-150.317)<.002);});
// every held second of the eight trades, as recorded: last price, what a sale of everything would have left
test('the recorded seconds of the eight trades: never green while a sale of everything would lose',()=>{
  let green=0,wrong=0,all=0;for(const t of TR)for(const [now,sale] of t.seconds){all++;const m=card(t,now,sale);if(m.rail.tone==='for'||m.money.tone==='for'){green++;if(sale<=0)wrong++;}}
  console.log('      '+wrong+' wrong of '+green+' green seconds, '+all+' in all');A.ok(all>300);A.equal(wrong,0);});
console.log(n-bad+' of '+n);process.exitCode=bad?1:0;
