'use strict';
// Ideas 4 and 6. Constructed publications only. No account, recording, service or network.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
const window={ApexLevels:{cross:()=>null}};
for(const name of ['flows','research']){
  const filename=path.resolve(__dirname,'../apex/static/insight-'+name+'.js');
  vm.runInNewContext(fs.readFileSync(filename,'utf8'),{window},{filename});
}
const flow=window.ApexFlows,R=window.ApexResearch;
const day='2026-12-22',T=Date.parse(day+'T10:00:00+05:30')/1000,K=25000;
const key=(k,rr)=>'NIFTY|OPT|'+day+'|'+k+'|'+rr;
const plain=x=>JSON.parse(JSON.stringify(x));
const near=(a,b,eps=.011)=>assert.ok(Math.abs(a-b)<=eps,a+' is not near '+b);

// cfg.px(leg,i) -> {bid,ask,iv}; cfg.oi -> {leg: change at each later poll}; cfg.polls -> receipt seconds.
function make(i,cfg={}){
  const t=T+i,atm=cfg.atm??K,polls=cfg.polls||[0,90];
  const at=Math.max(...polls.filter(p=>p<=i)),index=polls.indexOf(at);
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=atm+n,q=cfg.px?.(strike+rr,i)||{},bid=q.bid??100,ask=q.ask??bid+.2;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:1000+Math.floor(i+200),age_s:.2,depth_age_s:.2,
      bid,depth_bid:bid,ask,depth_bqty:200,bqty:200,aqty:200,sbo:4,sso:5,imb_q:0,imb_o:0,
      iv:q.iv??15,vega:2,delta:rr==='CE'?.5:-.5,gamma:.001,theta:-.01};
  }));
  const fut=cfg.fut?.(i)??K,chain=[];
  for(let k=K-500;k<=K+500;k+=50)
    chain.push([k,10000+index*(cfg.oi?.[k+'CE']||0),10000+index*(cfg.oi?.[k+'PE']||0)]);
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm,w0:day,w1:'2026-12-29',heroes,
    reconnects:cfg.reconnects||0,health:{lag_s:.1},blackout:{on:false,gaps_today:0},fut_age:.1,fut_bid:fut,fut_ask:fut+1,
    fut_ltp:fut+.5,fut_trade_age_s:.5,greek_age_s:.3,lot_size:65,slice_limit:1755,book:{capital:14000},
    chain_stamp_s:T+at,pressure:{chain_age:i-at,pair_skew_s:2},chain_expiry:day,chain};
}
function run(cfg,from,to,skip=()=>false){
  flow.reset();
  for(let i=from;i<to;i++)if(!skip(i))flow.prepare(make(i,cfg));
}
const read=(s,side='CE')=>flow(s,side,{qty:130});
const row=(facts,leg,table=0)=>facts.tables[table].rows.find(r=>String(r[0]).startsWith(leg));
const badge=(facts,text)=>facts.badges.find(b=>b.text.includes(text));
let cases=0;
function test(label,fn){
  try{fn();cases++;}catch(e){console.error(label);throw e;}
}

// ---- Idea 4 · one class per contract, premium qualifies the assumed sign ----
// dir +1 builds the call picture, -1 the mirrored put picture.
function oiCase(dir){
  const rr=dir>0?'CE':'PE',leg=n=>(K+dir*n)+rr;
  const quotes={[leg(0)]:{bid:102,iv:16},[leg(50)]:{bid:98,iv:14},[leg(-50)]:{bid:103,iv:16},[leg(100)]:{bid:98,iv:14}};
  return {rr,leg,cfg:{oi:{[leg(0)]:2000,[leg(50)]:3000,[leg(-50)]:-4000,[leg(100)]:-1000},
    px:(name,i)=>i>=90?quotes[name]:null,fut:i=>K+(i>=90?10*dir:0)}};
}
const expected=(sum,total=210000)=>100*Math.tanh(10*Math.abs(sum/total))*Math.sign(sum);
for(const dir of [1,-1]){
  const {rr,leg,cfg}=oiCase(dir);
  test(rr+' four OI and premium classes, each counted once',()=>{
    run(cfg,0,90);
    const p=read(make(90,cfg),rr).position,f=p.facts;
    assert.equal(row(f,leg(0))[6],'Long build-up');assert.equal(row(f,leg(0))[8],'×0 set aside');
    assert.equal(row(f,leg(50))[6],'Short build-up');assert.equal(row(f,leg(50))[8],'×1 confirmed');
    assert.equal(row(f,leg(-50))[6],'Short covering');assert.equal(row(f,leg(-50))[8],'×1 confirmed');
    assert.equal(row(f,leg(100))[6],'Long unwinding');assert.equal(row(f,leg(100))[8],'×0 set aside');
    // docs/183 H-04. These four changes net to zero on their side. Until doc 184 the unequal
    // weights alone read expected(1000). Now a raw net of zero counts zero and the residual is shown.
    assert.equal(f.record.oi_proxy_value,0);
    assert.equal(p.value,0);assert.equal(f.record.oi_value,0);
    assert.equal(p.reason,'Balanced change');
    const x=rr.toLowerCase();
    assert.deepEqual([f.record['oi_offset_'+x],f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[5000,-1000,0,-1000]);
    assert.equal(badge(f,rr+' residual -1000 from unequal confirmation · not scored').tone,'need');
    assert.deepEqual([f.record.oi_confirmed,f.record.oi_half,f.record.oi_set_aside],[2,0,2]);
    assert.equal(f.record.oi_interval_s,90);assert.equal(f.record.oi_age_s,0);assert.equal(f.record.oi_prior_age_s,90);
    assert.ok(badge(f,'Polls 90s apart · latest 0s old'));
    // Plausible covering: OI down, bid through the prior ask, residual IV up, futures against the writer.
    assert.equal(row(f,leg(-50))[7],'4/4');
    assert.equal(badge(f,'Short covering signs at '+leg(-50)+' (4 of 4 checks)').tone,'plus');
    assert.equal(row(f,leg(100))[7],'2/4 · conflict');
    assert.equal(badge(f,'Conflict: '+leg(100)+' OI down, premium down').tone,'need');
    assert.ok(badge(f,leg(0)+' OI up with premium and IV up'));
    assert.ok(row(f,leg(-50))[3].includes('through prior ask'));
    // The opposite side reads the exact negative, with the tone reversed.
    const other=read(make(90,cfg),rr==='CE'?'PE':'CE').position;
    assert.equal(other.value+p.value,0);assert.equal(other.quality,p.quality);
    assert.equal(badge(other.facts,'Short covering signs').tone,'minus');
    assert.deepEqual(other.facts.tables,f.tables);
  });
  // With a raw net on the side the classes still decide how much of it counts.
  //   inside  raw net -2000, after weights -1000: the weighted amount counts.
  //   capped  raw net -2000, after weights -3000: only the raw net counts.
  const inside={...cfg,oi:{...cfg.oi,[leg(100)]:-3000}},capped={...cfg,oi:{...cfg.oi,[leg(-50)]:-6000}};
  test(rr+' premium classes count up to the raw net and never beyond it',()=>{
    run(inside,0,90);
    let p=read(make(90,inside),rr).position,f=p.facts;
    const x=rr.toLowerCase();
    near(p.value,expected(1000));near(f.record.oi_value,p.value);assert.equal(p.reason,'Supportive OI change');
    near(f.record.oi_proxy_value,expected(2000));
    assert.deepEqual([f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[-1000,-1000,0]);
    assert.ok(!badge(f,'residual'));
    assert.equal(read(make(90,inside),rr==='CE'?'PE':'CE').position.value,-p.value);
    run(capped,0,90);
    p=read(make(90,capped),rr).position;f=p.facts;
    near(p.value,expected(2000));
    assert.deepEqual([f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[-3000,-2000,-1000]);
    assert.ok(badge(f,rr+' residual -1000 from unequal confirmation'));
  });
  test(rr+' no double attribution: the table reproduces the score',()=>{
    for(const [fixture,counted] of [[cfg,0],[inside,-1000],[capped,-2000]]){
      run(fixture,0,90);
      const f=read(make(90,fixture),rr).position.facts,rows=f.tables[0].rows,sum={CE:0,PE:0};
      assert.equal(new Set(rows.map(r=>r[0])).size,rows.length);
      // Counted ΔOI is a number in every row. The column adds up to the scored change.
      for(const r of rows){
        const right=/(CE|PE)( · held)?$/.exec(r[0])[1];
        assert.ok(r[9]===null||Number.isFinite(r[9]));
        sum[right]+=r[9]??0;
      }
      const d=rr==='CE'?1:-1;
      near(sum[rr],counted,1e-9);near(sum[rr==='CE'?'PE':'CE'],0,1e-9);
      near(f.record.oi_value,expected(d*(sum.PE-sum.CE)));
      // The second table carries the same total and the three amounts behind it.
      const line=f.tables[1].rows.find(r=>r[0]===rr);
      near(line[7],sum[rr],1e-9);near(line[2]-2*line[3],Math.abs(line[4]),1e-9);near(line[5]-line[6],line[7],1e-9);
      assert.equal(rows.filter(r=>String(r[0]).startsWith('Other')).length,2);
      assert.ok(f.tables[0].note.includes('counted once'));
      assert.ok(JSON.stringify(f).length<6000);
    }
  });
  test(rr+' no look-ahead: later quotes cannot re-class a received poll',()=>{
    run(cfg,0,90);
    const first=plain(read(make(90,cfg),rr).position);
    const wild={...cfg,px:(name,i)=>i>90||i===45?{bid:300,iv:40}:cfg.px(name,i),fut:i=>i>90?K+40:cfg.fut(i)};
    run(wild,0,90);
    read(make(90,wild),rr);
    for(let i=91;i<=100;i++)flow.prepare(make(i,wild));
    const later=plain(read(make(100,wild),rr).position);
    assert.equal(later.value,first.value);
    assert.deepEqual(later.facts.tables,first.facts.tables);
    assert.equal(later.facts.record.oi_age_s,10);
    // A reading prepared before the next receipt keeps its own poll pair.
    run(cfg,0,90);
    const pending=flow.prepare(make(90,cfg));
    for(let i=91;i<=100;i++)flow.prepare(make(i,wild));
    assert.deepEqual(plain(pending(rr,{qty:130}).position),first);
  });
  test(rr+' conflicting premium alone, premium flat and unknown premium',()=>{
    // Premium up without residual IV: the classic label shows, the weight stays at half.
    const flat={...cfg,px:(name,i)=>i>=90&&name===leg(0)?{bid:102}:null};
    run(flat,0,90);
    let f=read(make(90,flat),rr).position.facts;
    assert.equal(row(f,leg(0))[6],'Long build-up');assert.equal(row(f,leg(0))[8],'×½ proxy');
    assert.equal(row(f,leg(50))[6],'OI up · premium flat');
    assert.equal(f.record.oi_confirmed,0);assert.equal(f.record.oi_set_aside,0);
    // A poll first seen late has no matched premium. Everything is the half-weight proxy.
    run(cfg,20,90);
    const p=read(make(90,cfg),rr).position;f=p.facts;
    assert.equal(badge(f,'No premium matched to these polls').tone,'need');
    assert.equal(f.record.oi_premium_seen,0);assert.equal(f.record.oi_fut_move,null);
    assert.equal(f.record.oi_proxy_value,0);assert.equal(p.value,0);
    assert.equal(f.tables[0].rows.filter(r=>r[8]&&r[8]!=='×½ proxy').length,0);
  });
  test(rr+' held strike outside the ATM band has OI but no premium',()=>{
    const k=K+dir*300,held={...cfg,oi:{...cfg.oi,[k+rr]:500}};
    run(held,0,90);
    const s=make(90,held);
    s.pos={id:2*k+Number(rr==='CE'),rr,strike:k,key:key(k,rr),qty:130,t_in:s.published_s-1,trigger_t:s.published_s-1.5,entry:90};
    const r=read(s,rr),line=row(r.position.facts,k+rr+' · held');
    assert.equal(r.flow.essential,false);
    assert.equal(line[6],'OI up · no premium here');assert.equal(line[3],null);assert.equal(line[8],'×½ proxy');
  });
}
test('one poll, stale poll, out-of-sync receipts, gap and reconnect',()=>{
  const {cfg}=oiCase(1);
  run(cfg,0,60);
  let p=read(make(60,cfg)).position;
  assert.equal(p.value,null);assert.equal(p.reason,'One chain only');
  assert.equal(badge(p.facts,'One poll only · 60s old').tone,'need');assert.equal(p.facts.record.oi_polls,1);
  run(cfg,0,200);
  p=read(make(200,cfg)).position;
  assert.ok(badge(p.facts,'Polls 90s apart · latest 110s old · fading'));assert.ok(p.quality<.8);
  for(let i=201;i<226;i++)flow.prepare(make(i,cfg));
  p=read(make(226,cfg)).position;
  assert.equal(p.reason,'Chain unavailable');assert.ok(badge(p.facts,'No accepted poll within 135s'));
  run(cfg,0,90);
  const skewed=make(90,cfg);skewed.pressure.pair_skew_s=6;
  p=read(skewed).position;
  assert.equal(p.reason,'Chain out of sync');assert.ok(badge(p.facts,'6.0s apart · limit 5s'));
  // docs/183 C-01. Until doc 184 a publication gap over five seconds or a reconnect wiped the
  // polls ('One chain only'). The two REST receipts are dated evidence and now stay. Premiums
  // frozen on either side of the break are not compared: the change is read at the proxy weight.
  run(cfg,0,91);
  const whole=JSON.parse(JSON.stringify(read(make(96,cfg)).position));
  run(cfg,0,91);
  const gapped=read(make(97,cfg));
  assert.equal(gapped.position.value,whole.value);assert.equal(gapped.position.facts.record.oi_marks,'paired');
  assert.equal(gapped.flow.reason,'Building queue history');assert.equal(gapped.sellers.value,null);
  run(cfg,0,90);
  p=read(make(90,{...cfg,reconnects:1})).position;
  assert.equal(p.reason,'Balanced change');assert.equal(p.facts.record.oi_marks,'break');
  assert.equal(badge(p.facts,'Feed break between these polls').tone,'need');
  assert.deepEqual([p.facts.record.oi_confirmed,p.facts.record.oi_half,p.facts.record.oi_set_aside],[0,4,0]);
  // A new day or expiry still wipes them.
  flow.reset();
  assert.equal(read(make(91,cfg)).position.reason,'One chain only');
});

// ---- Idea 6 · hypothetical seller templates, chronology and the covering words ----
// Short legs of `rr` turn dearer from the second given per strike offset (in the order hit).
function sellCase(dir,onset,extra={}){
  const rr=dir>0?'CE':'PE',leg=n=>(K+dir*n)+rr,start={};
  for(const [n,i] of Object.entries(onset))start[leg(+n)]=i;
  const oi={};
  for(const n of [-100,-50,0,50,100])oi[leg(n)]=-500;
  // Polls at +20s and +50s: the older one is no earlier than the 15s checkpoint where the
  // first two strikes were seen stressed, so their OI fall is dated after it.
  return {rr,leg,cfg:{polls:[-70,20,50],oi,fut:i=>K+(i>=10?20*dir:0),
    px:(name,i)=>start[name]!=null&&i>=start[name]?{bid:103,iv:16.5}:null,...extra}};
}
const inOrder={'-100':10,'-50':10,0:25,50:25,100:40};
const sellers=(cfg,side,skip)=>{run(cfg,-70,60,skip);return read(make(60,cfg),side).sellers;};
const comparable=f=>{const x=plain(f.record);x.sell_fut_move=Math.abs(x.sell_fut_move);delete x.sell_side;
  x.sell_cover_leg=x.sell_cover_leg&&Math.abs(+x.sell_cover_leg.slice(0,-2)-K);return x;};
for(const dir of [1,-1]){
  const {rr,leg,cfg}=sellCase(dir,inOrder),word=rr==='CE'?'calls':'puts';
  test(rr+' coherent chronology and every check at one contract allows the covering statement',()=>{
    const f=sellers(cfg,rr).facts;
    assert.equal(f.record.sell_checks,7);assert.equal(f.record.sell_order,1);assert.equal(f.record.sell_possible_covering,1);
    assert.equal(badge(f,'Covering consistent with the evidence at '+leg(-100)+' · 7 of 7').tone,'plus');
    assert.equal(f.record.sell_cover_leg,leg(-100));assert.equal(f.record.sell_oi_timing,'after');
    assert.deepEqual([f.record.sell_oi_from,f.record.sell_oi_to],[T+20,T+50]);
    assert.equal(badge(f,'OI fell 10:00:20–10:00:50 · after the stress was seen').tone,'quiet');
    assert.ok(badge(f,'Chain stress across strikes: 5 '+word+' dearer · in order'));
    assert.equal(row(f,leg(-100),1)[9],'4/4');assert.equal(row(f,leg(0),1)[9],'3/4');
    assert.ok(row(f,leg(0),1)[7].endsWith('may predate the stress'));
    assert.deepEqual(plain(f.tables[2].rows.map(r=>r[2])),Array(7).fill('Yes'));
    assert.ok(!/forced|lifted/i.test(JSON.stringify(f)));
    assert.ok(badge(f,'templates, not positions'));
    const single=row(f,rr==='CE'?'Short call':'Short put'),safe=row(f,rr==='CE'?'Short put':'Short call');
    assert.equal(single[2],'Stressed');assert.equal(single[3],'None seen');assert.equal(single[4],'Yes');
    assert.notEqual(safe[2],'Stressed');
    assert.equal(row(f,'Delta-hedged straddle')[2],'Stressed');
    assert.equal(row(f,leg(0),1)[5],'30s ago');assert.equal(row(f,leg(100),1)[5],'15s ago');
    assert.equal(row(f,leg(-100),1)[5],'45s ago');assert.equal(row(f,leg(0),1)[2],'Yes');
    assert.equal(row(f,leg(0),1)[4],'-500');
    // The opposite reading sees the same evidence against it. Nothing names a seller.
    const other=sellers(cfg,rr==='CE'?'PE':'CE').facts;
    assert.equal(badge(other,'Covering consistent with the evidence at '+leg(-100)).tone,'minus');
    assert.deepEqual(other.tables,f.tables);
    assert.ok(!/trapped|fear|panic/i.test(JSON.stringify(f)));
    assert.ok(JSON.stringify(f).length<8000);
  });
  test(rr+' incoherent or unseen chronology withholds the words',()=>{
    let f=sellers(sellCase(dir,{'-100':40,'-50':25,0:25,50:10,100:10}).cfg,rr).facts;
    assert.equal(f.record.sell_order,0);assert.equal(f.record.sell_possible_covering,0);
    assert.ok(badge(f,'Covering not shown · '+leg(50)+' has 6 of 7 checks'));assert.ok(badge(f,'out of order'));
    assert.ok(badge(f,'Against: no stress in strike order'));
    assert.equal(row(f,rr==='CE'?'Short call':'Short put')[4],'No');
    // A nearer strike that never turned dearer while farther ones did.
    f=sellers(sellCase(dir,{0:25,50:25,100:40}).cfg,rr).facts;
    assert.equal(f.record.sell_order,0);assert.equal(f.record.sell_possible_covering,0);
    // A missing checkpoint leaves the order unknown. It is never filled forward.
    f=sellers(cfg,rr,i=>i>=14&&i<=16).facts;
    assert.equal(f.record.sell_order,null);assert.equal(f.record.sell_possible_covering,0);
    assert.ok(badge(f,'order not known'));assert.ok(badge(f,'Not known: stress in strike order'));
    assert.equal(row(f,leg(0),1)[5],'Stressed · start not seen');
  });
  test(rr+' contradicting legs, missing OI and a small move',()=>{
    const {cfg:up}=sellCase(dir,inOrder);up.oi[leg(0)]=700;
    let f=sellers(up,rr).facts;
    assert.equal(f.record.sell_possible_covering,0);
    assert.ok(row(f,rr==='CE'?'Short call':'Short put')[3].includes(leg(0)+' OI up'));
    assert.ok(badge(f,'Against: '+leg(0)+' OI up'));
    assert.ok(badge(f,'Covering not shown · opposing evidence at another strike'));
    // The newer poll arrived before this minute. Its change is not this minute's evidence.
    f=sellers({...cfg,polls:[-70,-10]},rr).facts;
    assert.equal(f.record.sell_poll_in_window,0);assert.equal(f.record.sell_checks,6);
    assert.ok(badge(f,'Not known: OI down after its stress was seen'));assert.equal(row(f,leg(0),1)[4],null);
    assert.equal(row(f,leg(0),1)[7],null);
    // docs/183 H-05. The fixture 183 cites: polls at -70s and +30s against a 0..60s window.
    // Until doc 184 this read 'Possible forced covering · 7 of 7'. The fall may predate the stress.
    f=sellers({...cfg,polls:[-70,30]},rr).facts;
    assert.equal(f.record.sell_possible_covering,0);assert.equal(f.record.sell_checks,6);assert.equal(f.record.sell_checks_any,7);
    assert.equal(f.record.sell_oi_timing,'ambiguous');assert.deepEqual([f.record.sell_oi_from,f.record.sell_oi_to],[T-70,T+30]);
    assert.equal(badge(f,'OI fell 09:58:50–10:00:30 · may predate the stress').tone,'need');
    assert.equal(row(f,'OI down after its stress was seen',2)[2],'Not known · timing ambiguous');
    f=sellers({...cfg,fut:()=>K},rr).facts;
    assert.equal(f.record.sell_side,'none');assert.ok(badge(f,'under 5, no squeeze test'));
    assert.ok(!badge(f,'covering'));
    assert.ok(row(f,rr==='CE'?'Short call':'Short put')[3].includes('dearer without a futures move'));
  });
  test(rr+' no look-ahead in the seller story',()=>{
    run(cfg,-70,60);
    const now=plain(read(make(60,cfg),rr).sellers);
    run(cfg,-70,60);
    const pending=flow.prepare(make(60,cfg));
    const wild={...cfg,px:()=>({bid:400,iv:60}),fut:()=>K-40};
    for(let i=61;i<=66;i++)flow.prepare(make(i,wild));
    assert.deepEqual(plain(pending(rr,{qty:130}).sellers),now);
  });
}
test('calls and puts mirror in the seller story',()=>{
  const a=sellers(sellCase(1,inOrder).cfg,'CE'),b=sellers(sellCase(-1,inOrder).cfg,'PE');
  assert.deepEqual(comparable(a.facts),comparable(b.facts));
  assert.equal(a.value,b.value);assert.equal(a.quality,b.quality);
  assert.deepEqual(a.facts.badges.map(x=>x.tone),b.facts.badges.map(x=>x.tone));
});
test('wing IV direction needs both smile rules to agree',()=>{
  // A curved earlier smile, unchanged IV at every strike, futures +25. Only
  // the "smile travels with the futures" rule sees a wing change.
  const curved={polls:[-70,30],fut:i=>K+(i>=10?25:0),
    px:name=>({iv:15+((+name.slice(0,-2)-K)/50)**2})};
  const r=sellers(curved,'CE');
  assert.equal(r.value,0);assert.equal(r.quality,1);
  assert.ok(Math.abs(r.facts.record.sell_value_moving)>20);assert.equal(r.facts.record.sell_value_fixed,0);
  assert.equal(badge(r.facts,'Wing IV direction withheld').tone,'need');
  // A flat earlier smile gives both rules the same answer, as before.
  const flat={polls:[-70,30],fut:i=>K+(i>=10?25:0),px:(name,i)=>i>=30&&+name.slice(0,-2)>K?{iv:17}:null};
  const same=sellers(flat,'CE');
  assert.ok(same.value>0);
  assert.equal(same.facts.record.sell_value_moving,same.facts.record.sell_value_fixed);
  assert.equal(sellers(flat,'PE').value,-same.value);
});
test('no history and missing futures say so',()=>{
  flow.reset();
  let r=read(make(0,{polls:[-70,30]})).sellers;
  assert.equal(r.value,null);assert.ok(badge(r.facts,'Need 60s of matched quotes'));
  run({polls:[-70,30]},-70,60);
  const s=make(60,{polls:[-70,30]});s.fut_bid=null;
  r=read(s).sellers;
  assert.equal(r.value,null);assert.ok(badge(r.facts,'No futures midpoint'));
  assert.equal(r.facts.record.sell_possible_covering,0);
});

// ---- Research · field OI rows, cost context, ranking reason ----
function research(change,last=61,mutate=()=>{}){
  const hist=R.create();
  let out;
  for(let i=0;i<=last;i++){
    const s=make(i,{fut:x=>K+(x>=30?10:0)}),t=s.published_s,moved=i>=30;
    const oi={},terms={};
    for(const [k,[d,bid]] of Object.entries(change)){
      oi[k]=[10000+(moved?d:0),t-1];
      if(bid!=null)terms[k]=moved?[bid,bid+.2,t-1]:[100,100.2,t-1];
    }
    const context={oiClock:'field',oi:{[day]:oi},terms:{[day]:terms},depth:{}};
    mutate(context,i,t);
    const current={at:t,side:'CE',strike:K,qty:130,coverage:0,score:null,net:0,
      rows:[15,20,30,12,15,8].map((budget,n)=>({budget,value:null,quality:0,facts:n===3?{badges:[],tables:[],record:{oi_polls:1}}:undefined}))};
    out=hist.sample(s,{current,candidates:new Map()},{day,made:t,anchors:{day,made:t,expiry:day,generation:0,context}});
  }
  return out;
}
test('research gives each field OI change one class and keeps distress as a subset',()=>{
  const d=research({'25000|CE':[-500,101],'25050|CE':[400,98],'25000|PE':[-300,98],'25050|PE':[200,102],'25100|CE':[100,null],'25100|PE':[0,100]});
  const by=k=>d.writers.find(r=>r.k===k);
  assert.equal(new Set(d.writers.map(r=>r.k)).size,d.writers.length);assert.equal(d.writers.length,5);
  assert.equal(by('25000|CE').cls,'Short covering');assert.equal(by('25050|CE').cls,'Short build-up');
  assert.equal(by('25000|PE').cls,'Long unwinding');assert.equal(by('25050|PE').cls,'Long build-up');
  assert.equal(by('25100|CE').cls,'OI up · no matched quote');
  assert.deepEqual([by('25000|CE').checks,by('25000|CE').of,by('25000|CE').cover],[3,4,'plausible']);
  assert.equal(by('25000|PE').cover,'conflict');
  assert.deepEqual(plain(d.distress.map(r=>r.k)),['25000|CE']);assert.equal(d.distress[0],by('25000|CE'));
  assert.ok(d.writers.every(r=>r.scored===false)&&d.oiBasis.includes('scored once'));
  assert.equal(d.oiFacts.record.oi_polls,1);assert.equal(d.sellerFacts,null);
  // The seller templates are labelled and tied to the move already seen.
  assert.equal(d.stress.moved,10);assert.equal(d.stress.shifts[d.stress.column],50);
  assert.ok(d.stress.exposed.includes('Short call')&&!d.stress.exposed.includes('Short put'));
  assert.ok(d.stress.basis.includes('no seller position is observed'));
  // The ranking is blank, with its reason, and the cost context still stands.
  assert.equal(d.rows.filter(r=>r.rank).length,0);
  assert.equal(d.rank.reason,'No contract passes every test');assert.ok(d.rank.why[0][1]>0);
  assert.equal(d.cost.length,8);
  for(const c of d.cost){
    assert.equal(c.why,null);assert.equal(c.qty,65);assert.ok(c.nowPct<0);
    assert.deepEqual(plain(c.needs.map(x=>x[0])),[10,20,30]);
    assert.ok(c.needs[0][1]>0&&c.needs[0][1]<=c.needs[1][1]&&c.needs[1][1]<=c.needs[2][1]);
    assert.ok(c.needs[0][2]>=c.needs[0][1]);
  }
  assert.ok(d.costBasis.includes('not a full-size sweep'));
});
test('research rejects a future, unchanged-receipt or misaligned observation',()=>{
  const change={'25000|CE':[-500,101]};
  // An OI receipt after its envelope was made is never used.
  assert.equal(research(change,61,(c,i,t)=>{if(i===61)c.oi[day]['25000|CE'][1]=t+1;}).writers.length,0);
  // A quote received more than two seconds from the OI receipt leaves the class open.
  const loose=research(change,61,(c,i,t)=>{if(i===61){c.oi[day]['25000|CE'][1]=t-4;c.terms[day]['25000|CE'][2]=t-.5;}});
  assert.equal(loose.writers[0].cls,'OI down · no matched quote');assert.equal(loose.distress.length,0);
  // Without a minute of history there is nothing to compare, and no move to project.
  const early=research(change,40);
  assert.equal(early.writers.length,0);assert.equal(early.stress.moved,null);assert.equal(early.stress.column,null);
  assert.deepEqual(plain(early.stress.exposed),[]);
});
console.log('PASS '+cases+' constructed open-interest, seller-template and research cases');
