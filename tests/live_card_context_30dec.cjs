'use strict';
// Constructed publications through the real Insights and LIVE views. No
// server, subscriptions, recorded data or engine.
const A=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=file=>fs.readFileSync(path.join(__dirname,file),'utf8');
const basics=read('dashboard_169.cjs'), panel=read('live187_panel.cjs');
const {page,data,memory}=new Function('require','__dirname',
  basics.slice(0,basics.indexOf("test('AVWAP timing"))+
  panel.slice(panel.indexOf('function page(store,foldOpen,session)'),panel.indexOf("test('fold closed:"))+
  ';return {page,data,memory}')(require,__dirname);
const {w,get,view}=page(memory(),false);
for(const f of ['score-trail.js','live-card.js'])new Function('window',read('../apex/static/'+f))(w);
const T=Date.parse('2026-12-23T10:03:22+05:30')/1000, fill=T-51;
let now=T;
const p={key:'NIFTY|OPT|2026-12-24|25000|CE',strike:25000,rr:'CE',src:'apex_edge',source_instance:'apex_edge',
  expiry:'2026-12-24',t_in:fill,trigger_t:fill-1,qty:975};
const member=(book,state,rr=null,strike=null,extra={})=>({book,instance:book,state,rr,strike,...extra});
const other=member('spot_orb45','neutral');
function publish(rows=[other],patch={},options={}){
  const s=data(now,{...p}), expected=rows.map(x=>x.book);
  s.forecast={rows:[{side:'CE',strike:25000,tag:'held',up:.55,down:.30}]};
  s.voice={hold:{cond:{readings:[{dir:1},{dir:-1}]}},now:{side:'CE',score:2}};
  s.conductor={policy:rows.length===1?'pair':'summit',src:p.src,members:[p.src,...expected].map(book=>({book})),
    alignment:{...p,expected,rows,...patch}};
  w.ApexInsights.update({...s,...options});
  return view();
}
const ctl=()=>w.ApexLiveCard.control({store:memory(),clock:()=>now-T,wall:()=>now}), live=ctl();
const purchase=JSON.stringify([p.key,p.t_in,p.trigger_t,p.src,p.source_instance,p.exit_plan]);
const t=(o={})=>({status:'held',key:purchase,instrument:p.key,src:p.src,strike:p.strike,side:p.rr,expiry:p.expiry,
  fill,units:p.qty,heldS:now-fill,at:now,ageMs:0,state:'live',now:103,waits:[],...o});
const readCard=(v,trade=t())=>live.step(v,trade).m;
const test=(title,f)=>{f();console.log('OK',title);};

test('same conductor is visible with the fold shut and cannot add another vote',()=>{
  const v=publish(),m=readCard(v);
  A.equal(get('insDetails').open,false);
  A.equal(m.peers.rows.length,1);
  A.equal(m.peers.rows[0].text,'Neutral · Opening range');
  const plain=readCard({...v,peers:null});
  A.equal(m.total,plain.total);
  A.deepEqual(m.tiles,plain.tiles);
  A.equal(m.tiles.length,9);
});

test('the account token from app.js matches the peer publication and rejects a changed exit plan',()=>{
  const src=read('trade_view_25dec.cjs');
  const {page:account,PB,held}=new Function('require','__dirname',src.slice(0,src.indexOf("test('Pullback: stop"))+
    ';return {page,PB,held}')(require,__dirname);
  const rig=account(),v=publish();
  rig.clock.ms=now*1000;
  rig.set(held({...PB,...p,lots:15}));
  const trade=rig.refresh();
  A.equal(trade.key,v.peers.purchase);
  A.equal(readCard(v,trade).peers.rows[0].tone,'neutral');
  rig.set(held({...PB,...p,lots:15,exit_plan:'source'}));
  A.equal(readCard(v,rig.refresh()).peers,null);
});

test('all four peer states are named, with strikes only for actual positions',()=>{
  ++now;
  const v=publish([member('spot_orb45','for','CE',24950),member('ts_c20_9y','against','PE',25050),
    member('noise_brk','neutral',null,null,{pending:true}),member('spot_pb45','for','CE',25000,{stale:true})]);
  A.deepEqual(readCard(v).peers.rows.map(r=>r.text),['In favour · Opening range · 24950 CALL',
    'Against · Leader · 25050 PUT','Neutral · Breakout · pending','Unavailable · Filler']);
});

test('mounted strip keeps the wider vote separate and clears prior members on flat',()=>{
  const source=read('live_card_prices_29dec.cjs');
  const dom=new Function(source.slice(source.indexOf('function dom(html)'),source.indexOf("test('the card mounts"))+';return dom')();
  const screen={performance:{now:()=>0},innerWidth:1250};
  new Function('window',read('../apex/static/live-card.js'))(screen);
  const body=dom(''), ui=screen.ApexLiveCard.mount(body,{watch:f=>f(1250),calm:()=>true});
  const cell=k=>body.querySelector('.lc-'+k);
  ++now;
  w.apexPanelData={agree:{agree:[{held:true},{held:false}],disagree:[{held:false}]}};
  const v=publish(), m=readCard(v);
  ui.draw(m,null,now);
  A.equal(cell('peer0').textContent,'Neutral · Opening range');
  A.equal(cell('peer0').dataset.tone,'neutral');
  A.match(cell('peerNote').textContent,/IST .*no extra score/);
  const books=v.rows.find(r=>r.id==='books');
  A.match(books.hint,/Wider set/);
  A.match(books.say,/2 on the same side and 1 opposite/);
  ++now; w.apexPanelData={};
  const f=publish([member('spot_orb45','against','PE',24900)]);
  A.equal(f.rows.find(r=>r.id==='books').hint,'Conductor only');
  ui.draw(readCard(f),null,now);
  A.equal(cell('peer0').dataset.tone,'against');
  ui.draw(readCard(null,t({status:'flat'})),null,now);
  A.equal(cell('peer0').textContent,'');
  A.equal(cell('peerNote').textContent,'');
});

test('reject mismatched purchase, stale publication, missing member, pause, blackout, and sale',()=>{
  ++now;
  const v=publish();
  for(const o of [{src:'noise_brk'},{units:65},{fill:fill+1},{key:'another-plan'},{instrument:p.key.replace('24|','25|')},
    {expiry:'2026-12-31'},{state:'paused'},{state:'old'},{status:'sold'}])
    A.equal(readCard(v,t(o)).peers,null);
  now+=6; A.equal(readCard(v).peers,null);
  A.equal(readCard(publish([other],{t_in:fill-1})).peers,null);
  A.equal(readCard(publish([other],{rows:[]})).peers.rows[0].tone,'unavailable');
  ++now; A.equal(readCard(publish([other],{}, {blackout:{on:true}})).peers,null);
  ++now; A.ok(readCard(publish()).peers);
});

test('a superseded reversal remains dated and separate from the live alert until the trade ends',()=>{
  const event=(symbol,tone)=>({symbol,tone,kind:'change',line:symbol,at:now,ageMs:0,validUntil:now+3});
  const change=(symbol,tone)=>readCard({...publish(),stockEvent:event(symbol,tone)});
  ++now; A.equal(change('AXISBANK','against').earlier,undefined);
  const last=now;
  now+=4;
  const b=change('HDFCBANK','for');
  A.equal(b.event.symbol,'HDFCBANK');
  const clock=new Date((last+19800)*1000).toISOString().slice(11,19);
  A.equal(b.earlier,'Earlier · '+clock+' IST · AXISBANK turned against');
  now+=5;
  const later=readCard(publish());
  A.equal(later.event,null);A.match(later.earlier,/HDFCBANK turned in favour/);
  A.equal(readCard(publish(),t({fill:now,key:'B'})).earlier,undefined);
  A.equal(readCard(null,t({status:'sold'})).earlier,undefined);
});

test('the first chart point at 51 seconds cannot imply a just-filled purchase',()=>{
  const plot=w.ApexScoreTrail.create({store:memory(),clock:()=>0});
  plot.push({key:'purchase',tin:fill,at:T,total:14,n:9,of:9,whole:true});
  const note=w.ApexScoreTrail.words(plot.view());
  A.equal(note.back,'No 1 min comparison');
  A.doesNotMatch(note.plain,/since bought/);
});
