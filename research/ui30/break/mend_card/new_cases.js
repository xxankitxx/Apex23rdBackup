// ---- 25 Dec night, the mender of the card: research/ui30/break/K2.md, K5.md and rows 137, 151 of the checks
const none0={...RIG.flat({waits:[],skipped:[],buysUntil:null,today:{rs:null,won:null,lost:null}}),at:null,ageMs:null,state:'waiting'};          // the trade view before its first publication
test('K2-1 before anything has arrived the card does not say "No trade open", "Live" or "None yet today": a trade may be held',()=>{
  const v0={...STATES.flat[0],total:null,shown:'–',word:'',answered:0,state:'waiting',at:null,ageMs:null,rows:[],other:null,levels:null,stocks:{line:'Waiting for the stocks'}};
  for(const [v,t] of [[v0,none0],[null,none0],[null,null]]){const m=ctl().step(v,t).m;A.deepEqual([m.name,m.own,m.fresh,m.money.c,m.small[0].text,m.skips.none,m.count],['Waiting for data','○ NOT KNOWN YET','WAITING','','Waiting','–','']);A.ok(m.tiles.every(q=>q.text==='–'&&q.sub==='waiting'));}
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
});
test('K5-8 after the close the day stands big and the last trade under it; a minute after a sale in the session the trade itself stays big',()=>{
  const t={...STATES.closed[1],src:'apex_edge',strike:25350,side:'CE',netRs:-2054,netPct:-1.7};
  let M=ctl().step(null,t).m.money;A.deepEqual([M.label,M.text,M.tone,M.a,M.b,M.c],['TODAY AFTER CHARGES','+₹18,631','for','','2 won · 2 lost','Last trade −₹2,054']);
  M=ctl().step(null,{...t,today:null}).m.money;A.deepEqual([M.label,M.text],['RESULT AFTER CHARGES','−₹2,054']);
  M=ctl().step(...STATES.sold).m.money;A.deepEqual([M.label,M.text,M.c],['RESULT AFTER CHARGES','+₹20,810','Today +₹18,631 · 1 won · 0 lost']);
});
