'use strict';
// docs/183 H-04, H-05, H-06 (flows part) and C-01 (flows part), answered in docs/184.
// Constructed publications only. No account, recording, service or network.
// Each block starts with the 183 counterexample. The comment gives what the code
// of 23 Dec (docs/182) returned for it, measured before the change.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),vm=require('node:vm');
let envelope=null;
const window={ApexLevels:{cross:()=>null,source:()=>({a:envelope,b:null,route:'independent'})}};
for(const name of ['flows','research']){
  const filename=path.resolve(__dirname,'../apex/static/insight-'+name+'.js');
  vm.runInNewContext(fs.readFileSync(filename,'utf8'),{window},{filename});
}
const flow=window.ApexFlows;
let day='2026-12-22',T=Date.parse(day+'T10:00:00+05:30')/1000;
const K=25300,SIDE=1000000;
const plain=x=>JSON.parse(JSON.stringify(x));
const near=(a,b,eps=1e-9)=>assert.ok(Number.isFinite(a)&&Math.abs(a-b)<=eps,a+' is not near '+b);
const base=k=>k===K-500?47620:47619;      // 21 strikes, 1,000,000 a side as in the 183 table
// cfg.px(leg,i) -> {bid,ask,iv}; cfg.row(leg,i) -> extra hero fields; cfg.oi -> {leg: change per later poll};
// cfg.polls -> receipt seconds; cfg.fut(i) -> futures bid; cfg.futBook(i) -> fut_book; cfg.spot(i).
function make(i,cfg={}){
  const t=T+i,polls=cfg.polls||[0,90];
  const at=Math.max(...polls.filter(p=>p<=i)),index=polls.indexOf(at);
  const heroes=[-100,-50,0,50,100].flatMap(n=>['CE','PE'].map(rr=>{
    const strike=K+n,q=cfg.px?.(strike+rr,i)||{},bid=q.bid??100,ask=q.ask??bid+.2;
    return {rr,strike,id:2*strike+Number(rr==='CE'),ttq:1000+Math.floor(i+200),age_s:.2,depth_age_s:.2,
      bid,depth_bid:bid,ask,depth_bqty:200,bqty:200,aqty:200,sb:1000,ss:1000,sbo:4,sso:5,imb_q:0,imb_o:0,
      iv:q.iv??15,vega:2,delta:rr==='CE'?.5:-.5,gamma:.001,theta:-.01,...(cfg.row?.(strike+rr,i)||{})};
  }));
  const fut=cfg.fut?.(i)??K,chain=[];
  for(let k=K-500;k<=K+500;k+=50){
    const pair=[k,base(k)+index*(cfg.oi?.[k+'CE']||0),base(k)+index*(cfg.oi?.[k+'PE']||0)];
    chain.push(cfg.chainRow?.(pair,i)??pair);
  }
  return {now:day+' 10:00:00',mode:'live',feed:'LIVE',published_s:t,atm:K,spot:cfg.spot?.(i)??K,w0:cfg.w0||day,w1:'2026-12-29',heroes,
    reconnects:cfg.reconnects?.(i)??0,health:{lag_s:.1},blackout:{on:!!cfg.blackout?.(i),gaps_today:cfg.gaps?.(i)??0},
    fut_age:.1,fut_bid:fut,fut_ask:fut+1,fut_depth_age_s:.2,fut_book:cfg.futBook?.(i),
    fut_ltp:fut+.5,fut_trade_age_s:.5,greek_age_s:.3,lot_size:65,slice_limit:1755,book:{capital:14000},
    chain_stamp_s:T+at,pressure:{chain_age:i-at,pair_skew_s:2},chain_expiry:cfg.w0||day,chain};
}
function run(cfg,from,to,skip=()=>false){
  envelope=null;flow.reset();
  for(let i=from;i<to;i++)if(!skip(i))flow.prepare(make(i,cfg));
}
const read=(s,side='CE')=>flow(s,side,{qty:130});
const row=(facts,label,table=0)=>facts.tables[table].rows.find(r=>String(r[0]).startsWith(label));
const badge=(facts,text)=>facts.badges.find(b=>b.text.includes(text));
const other=rr=>rr==='CE'?'PE':'CE';
// The score from the two counted amounts, exactly as the second table's note states it.
const score=(ce,pe,rr)=>{
  const a=ce/SIDE,b=pe/SIDE,g=Math.abs(a)+Math.abs(b);
  return g?(rr==='CE'?1:-1)*100*Math.tanh(10*g)*(b-a)/g:0;
};
function bounded(f,limit=8000){
  assert.ok(f.badges.length<=10&&f.badges.every(b=>b.text.length<=72&&['plus','minus','need','quiet'].includes(b.tone)),JSON.stringify(f.badges));
  assert.ok(f.tables.length<=6&&f.tables.every(t=>t.head.length<=12&&t.rows.length<=60&&t.rows.every(r=>r.length<=t.head.length)));
  assert.ok(Object.keys(f.record).length<=40,String(Object.keys(f.record).length));
  for(const v of Object.values(f.record))assert.ok(v===null||['number','string','boolean'].includes(typeof v));
  assert.ok(JSON.stringify(f).length<limit,String(JSON.stringify(f).length));
}
// Every identity the OI drill-down promises, checked on one reading.
function reconciles(p,rr){
  const f=p.facts,[detail,recon]=f.tables,sum={CE:0,PE:0},raw={CE:0,PE:0};
  for(const r of detail.rows){
    const right=/(CE|PE)( · held)?$/.exec(r[0])[1];
    sum[right]+=r[9]??0;raw[right]+=Number(r[1]);
  }
  for(const line of recon.rows){
    const [name,start,gross,offset,net,weighted,residual,counted,pct]=line;
    assert.equal(start,SIDE);
    near(gross-2*offset,Math.abs(net));near(weighted-residual,counted);near(pct,100*counted/start);
    near(sum[name],counted,1e-6);assert.equal(raw[name],net);
    assert.ok(Math.abs(counted)<=Math.abs(net)+1e-9&&counted*net>=0);
    if(!net)assert.equal(counted,0);
    const x=name.toLowerCase();
    near(f.record['oi_counted_'+x],counted);near(f.record['oi_residual_'+x],residual);
    near(f.record['oi_weighted_'+x],weighted);assert.equal(f.record['oi_offset_'+x],offset);
    assert.equal(f.record['oi_d'+x[0]],net);
  }
  near(p.value,score(recon.rows[0][7],recon.rows[1][7],rr),1e-9);
  near(f.record.oi_value,p.value,.006);
  assert.equal(f.record.oi_changed,f.record.oi_confirmed+f.record.oi_half+f.record.oi_set_aside);
  bounded(f,6500);
}
let cases=0;
function test(label,fn){
  try{fn();cases++;}catch(e){console.error('FAIL '+label);throw e;}
}

// ================= H-04 · open interest =================
// dir +1 puts the changes on calls, -1 mirrors them on puts.
for(const dir of [1,-1]){
  const rr=dir>0?'CE':'PE',leg=n=>(K+dir*n)+rr,x=rr.toLowerCase();
  const writing=name=>(n,i)=>i>=90&&n===name?{bid:98,iv:14}:null;      // premium and residual IV down
  const buying=name=>(n,i)=>i>=90&&n===name?{bid:102,iv:16}:null;      // premium and residual IV up
  const position=(cfg,side=rr)=>{run(cfg,0,90);return read(make(90,cfg),side).position;};
  test(rr+' 183 table: +10,000 at weight 1 and −10,000 at weight ½ no longer make a direction',()=>{
    // 23 Dec code: value −4.995837 for the call reading, quality 1, −0.599500 points of 12,
    // while the item said "These changes cancel in the net score".
    const cfg={oi:{[leg(0)]:10000,[leg(50)]:-10000},px:writing(leg(0))};
    const p=position(cfg),f=p.facts;
    assert.equal(row(f,leg(0))[8],'×1 confirmed');assert.equal(row(f,leg(50))[8],'×½ proxy');
    assert.equal(p.value,0);assert.equal(p.quality,1);assert.equal(p.reason,'Balanced change');
    assert.deepEqual([f.record['oi_d'+x[0]],f.record['oi_offset_'+x],f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],
      [0,10000,5000,0,5000]);
    // What the weighted sum alone used to score, reproduced from the record.
    near(100*Math.tanh(10*f.record['oi_weighted_'+x]/SIDE),4.995837,1e-6);
    near(12*100*Math.tanh(10*f.record['oi_weighted_'+x]/SIDE)/100,.5995,1e-4);
    assert.equal(badge(f,rr+' residual +5000 from unequal confirmation · not scored').tone,'need');
    assert.ok(p.items.some(t=>t.includes('exists only because offsetting strikes are confirmed unequally')));
    assert.ok(!p.items.some(t=>t.includes('These changes cancel in the net score')));
    assert.ok(p.items.some(t=>t.startsWith('Offsetting changes')&&t.includes('zero when the raw net is zero')));
    assert.deepEqual([row(f,leg(0))[9],row(f,leg(50))[9]],[0,0]);
    reconciles(p,rr);
    const q=position(cfg,other(rr));
    assert.equal(q.value,0);assert.deepEqual(plain(q.facts.tables),plain(f.tables));
  });
  test(rr+' unchanged chain',()=>{
    const p=position({}),f=p.facts;
    assert.equal(p.value,0);assert.equal(p.quality,1);assert.equal(p.reason,'Balanced change');
    assert.equal(badge(f,'No OI change at the matched strikes').tone,'quiet');
    assert.deepEqual([f.record.oi_changed,f.record.oi_confirmed,f.record.oi_half,f.record.oi_set_aside,f.record.oi_small],[0,0,0,0,0]);
    assert.ok(f.tables[0].rows.filter(r=>!String(r[0]).startsWith('Other')).every(r=>r[6]==='No OI change'&&r[8]===null&&r[9]===null));
    assert.equal(f.record.oi_corrob_pct,null);
    reconciles(p,rr);
  });
  test(rr+' matched migration with equal weights cancels, with no residual',()=>{
    const p=position({oi:{[leg(300)]:10000,[leg(350)]:-10000}}),f=p.facts;
    assert.equal(p.value,0);
    assert.deepEqual([f.record['oi_offset_'+x],f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[10000,0,0,0]);
    assert.ok(!badge(f,'residual'));assert.equal(f.record.oi_proxy_value,0);
    reconciles(p,rr);
  });
  test(rr+' unequal weights with a raw net: counted is the smaller, zero when they disagree',()=>{
    // +10,000 confirmed writing, −4,000 unknown. Raw net +6,000, after weights +8,000. Counted +6,000.
    let p=position({oi:{[leg(0)]:10000,[leg(300)]:-4000},px:writing(leg(0))}),f=p.facts;
    assert.deepEqual([f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[8000,6000,2000]);
    near(p.value,-100*Math.tanh(.06));assert.equal(p.reason,'Opposing OI change');
    near(row(f,leg(0))[9],7500);near(row(f,'Other 16 strikes · '+rr)[9],-1500);
    reconciles(p,rr);
    near(position({oi:{[leg(0)]:10000,[leg(300)]:-4000},px:writing(leg(0))},other(rr)).value,100*Math.tanh(.06));
    // +10,000 unknown, −4,000 confirmed covering. Raw net +6,000, after weights +1,000. Counted +1,000.
    p=position({oi:{[leg(300)]:10000,[leg(0)]:-4000},px:buying(leg(0))});f=p.facts;
    assert.equal(row(f,leg(0))[6],'Short covering');assert.equal(row(f,leg(0))[8],'×1 confirmed');
    assert.deepEqual([f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[1000,1000,0]);
    near(p.value,-100*Math.tanh(.01));assert.ok(!badge(f,'residual'));
    reconciles(p,rr);
    // +10,000 contradicted (premium and IV up: not writing), −2,000 unknown. Raw net +8,000,
    // after weights −1,000. They point opposite ways. Nothing counts. Never flipped.
    p=position({oi:{[leg(0)]:10000,[leg(300)]:-2000},px:buying(leg(0))});f=p.facts;
    assert.equal(row(f,leg(0))[8],'×0 set aside');
    assert.ok(!f.badges.some(b=>b.text.includes('all proxy')));
    const rejected=position({oi:{[leg(0)]:10000},px:buying(leg(0))}).facts;
    assert.ok(rejected.badges.some(b=>b.text.includes('all set aside')));
    assert.deepEqual([f.record['oi_d'+x[0]],f.record['oi_weighted_'+x],f.record['oi_counted_'+x],f.record['oi_residual_'+x]],[8000,-1000,0,-1000]);
    assert.equal(p.value,0);assert.ok(badge(f,rr+' residual -1000 from unequal confirmation'));
    reconciles(p,rr);
  });
  test(rr+' all proxy: full strike coverage says none of it is corroborated',()=>{
    const oi={};for(let k=K-500;k<=K+500;k+=50)oi[k+rr]=1000;
    const p=position({oi}),f=p.facts;
    // Quality is chain availability and freshness only. It is deliberately left as it was.
    assert.equal(p.quality,1);assert.equal(p.scope,'21/21 strikes');
    near(p.value,-100*Math.tanh(.105));near(f.record.oi_proxy_value,-100*Math.tanh(.21),.006);
    assert.equal(badge(f,'Corroborated 0 of 21 changed legs · 0% of changed OI · all proxy').tone,'need');
    assert.deepEqual([f.record.oi_changed,f.record.oi_confirmed,f.record.oi_half,f.record.oi_corrob_pct,f.record.oi_proxy_pct,f.record.oi_aside_pct],
      [21,0,21,0,100,0]);
    reconciles(p,rr);
    // Two of the 21 changes carry their own premium and IV evidence: 2 legs, 2,000 of 21,000.
    const some=position({oi,px:(n,i)=>i>=90&&(n===leg(0)||n===leg(50))?{bid:98,iv:14}:null}),g=some.facts;
    assert.equal(some.quality,1);
    assert.equal(badge(g,'Corroborated 2 of 21 changed legs · 10% of changed OI').tone,'quiet');
    assert.deepEqual([g.record.oi_confirmed,g.record.oi_half,g.record.oi_corrob_pct,g.record.oi_proxy_pct],[2,19,9.5,90.5]);
    near(some.value,-100*Math.tanh(10*(2000+.5*19000)/SIDE));
    reconciles(some,rr);
  });
  test(rr+' a change under 0.1% is counted at half, labelled, and never classed',()=>{
    // 23 Dec code: such a change entered the sum at half weight but no counter, under "No OI change".
    // 0.1% of 47,619 is 47.619. 47 is under it, 48 is not. Both carry confirming premium evidence.
    for(const [d,small] of [[47,true],[48,false],[-47,true],[-48,false]]){
      const cfg={oi:{[leg(0)]:d},px:d>0?writing(leg(0)):buying(leg(0))};
      const p=position(cfg),f=p.facts,line=row(f,leg(0));
      assert.equal(line[1],(d>0?'+':'')+d);
      if(small){
        assert.equal(line[6],(d>0?'OI up':'OI down')+' · under 0.1% · too small to class');
        assert.equal(line[8],'×½ proxy');assert.equal(line[9],d/2);assert.equal(line[7],null);
        assert.deepEqual([f.record.oi_confirmed,f.record.oi_half,f.record.oi_set_aside,f.record.oi_small,f.record.oi_changed],[0,1,0,1,1]);
        near(p.value,-dir*(rr==='CE'?1:-1)*100*Math.tanh(10*Math.abs(d)/2/SIDE)*Math.sign(d));
        assert.ok(!badge(f,'covering signs'));
      }else{
        assert.equal(line[6],d>0?'Short build-up':'Short covering');
        assert.equal(line[8],'×1 confirmed');assert.equal(line[9],d);
        assert.deepEqual([f.record.oi_confirmed,f.record.oi_half,f.record.oi_small,f.record.oi_changed],[1,0,0,1]);
      }
      assert.ok(!f.tables[0].rows.some(r=>r[6]==='No OI change'&&Number(r[1])));
      reconciles(p,rr);
    }
    // A small change at a strike with no premium is counted and labelled the same way.
    const k=K+dir*300,cfg={oi:{[k+rr]:23}};
    run(cfg,0,90);
    const s=make(90,cfg);
    s.pos={id:2*k+Number(rr==='CE'),rr,strike:k,key:'NIFTY|OPT|'+day+'|'+k+'|'+rr,qty:130,t_in:s.published_s-1,trigger_t:s.published_s-1.5,entry:90};
    const f=read(s,rr).position.facts,line=row(f,k+rr+' · held');
    assert.equal(line[6],'OI up · under 0.1% · too small to class');assert.equal(line[9],11.5);
    assert.deepEqual([f.record.oi_half,f.record.oi_small],[1,1]);
  });
  test(rr+' missing centre, repeated poll and shifted centre',()=>{
    // The centre strike unreadable in the newer poll: no reading, never a partial one.
    let cfg={oi:{[leg(100)]:5000},chainRow:(pair,i)=>i>=90&&pair[0]===K?[K,0,pair[2]]:null};
    let p=position(cfg);
    assert.equal(p.value,null);assert.equal(p.reason,'Too few matched strikes');
    assert.ok(badge(p.facts,'Too few strikes in both polls around '+K));
    // The same receipt published again with different numbers and a moved spot changes nothing.
    cfg={oi:{[leg(100)]:5000}};
    run(cfg,0,90);
    const first=plain(read(make(90,cfg),rr).position);
    for(let i=91;i<=95;i++)flow.prepare(make(i,{...cfg,spot:()=>K+120,chainRow:pair=>[pair[0],pair[1]+777,pair[2]-333]}));
    const again=plain(read(make(96,{...cfg,spot:()=>K+120,chainRow:pair=>[pair[0],1,1]}),rr).position);
    assert.equal(again.value,first.value);assert.deepEqual(again.facts.tables,first.facts.tables);
    assert.equal(again.scope,'21/21 strikes');assert.equal(again.facts.record.oi_age_s,6);
    // A newer poll received with the spot two strikes away is centred there, at receipt.
    cfg={oi:{[(K-500)+rr]:9000,[leg(100)]:5000},spot:i=>i>=90?K+100:K};
    p=position(cfg);
    assert.equal(p.scope,'19/21 strikes');near(p.quality,19/21);
    assert.equal(p.facts.record['oi_d'+x[0]],5000);       // the 9,000 at K−500 is outside the frozen band
    assert.ok(p.items[0].includes('matched around '+(K+100)));
    const recon=p.facts.tables[1].rows.find(r=>r[0]===rr);
    assert.equal(recon[1],19*47619);near(recon[7],2500);
  });
}
test('table, counters and value reconcile on 300 random chains, calls and puts mirrored',()=>{
  let seed=184;
  const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  let residuals=0,flips=0;
  for(let n=0;n<300;n++){
    const oi={},quotes={};
    for(let k=K-500;k<=K+500;k+=50)for(const rr of ['CE','PE'])
      if(random()<.6)oi[k+rr]=Math.round((random()-.5)*(random()<.2?60:20000));
    for(const h of [-100,-50,0,50,100])for(const rr of ['CE','PE'])
      if(random()<.7)quotes[(K+h)+rr]={bid:100+Math.round((random()-.5)*8),iv:15+Math.round((random()-.5)*4)};
    const cfg={oi,px:(name,i)=>i>=90?quotes[name]:null,fut:i=>K+(i>=90?Math.round((random()-.5)*30):0)};
    run(cfg,0,90);
    const s=make(90,cfg),ce=read(s,'CE').position,pe=read(s,'PE').position;
    reconciles(ce,'CE');reconciles(pe,'PE');
    near(ce.value+pe.value,0);assert.equal(ce.quality,pe.quality);
    assert.deepEqual(plain(ce.facts.tables),plain(pe.facts.tables));
    for(const x of ['ce','pe']){
      const r=ce.facts.record;
      if(Math.abs(r['oi_residual_'+x])>1e-9)residuals++;
      if(r['oi_d'+x[0]]*r['oi_weighted_'+x]<0)flips++;
    }
  }
  // The generator really exercised the limit and the opposite-sign case.
  assert.ok(residuals>20&&flips>5,residuals+' '+flips);
});
test('OI rows and badges mirror between calls and puts',()=>{
  const build=dir=>{
    const rr=dir>0?'CE':'PE',leg=n=>(K+dir*n)+rr;
    const cfg={oi:{[leg(0)]:10000,[leg(50)]:-10000,[leg(-300)]:700},px:(n,i)=>i>=90&&n===leg(0)?{bid:98,iv:14}:null};
    run(cfg,0,90);
    return read(make(90,cfg),rr).position;
  };
  const a=build(1),b=build(-1);
  assert.equal(a.value,b.value);assert.equal(a.quality,b.quality);
  assert.deepEqual(a.facts.badges.map(x=>x.tone),b.facts.badges.map(x=>x.tone));
  assert.deepEqual(plain(a.facts.tables[1].rows[0].slice(1)),plain(b.facts.tables[1].rows[1].slice(1)));
});

// ================= H-05 · seven covering checks =================
// Short legs of `rr` in the order the futures move reaches them: offsets -100, -50, 0, 50.
function split(dir,polls=[-70,20,50]){
  const rr=dir>0?'CE':'PE',leg=n=>(K+dir*n)+rr;
  const dearer={bid:100.1,ask:101};                       // ask up beyond the spreads, bid not through the old ask
  const quotes={[leg(-100)]:dearer,[leg(-50)]:{bid:103,ask:103.2},[leg(0)]:{...dearer,iv:16.5},[leg(50)]:dearer};
  const start={[leg(-100)]:10,[leg(-50)]:50,[leg(0)]:50,[leg(50)]:50};
  return {rr,leg,cfg:{polls,oi:{[leg(50)]:-500},fut:i=>K+(i>=10?20*dir:0),
    px:(n,i)=>start[n]!=null&&i>=start[n]?quotes[n]:null}};
}
function coherent(dir,extra={}){
  const rr=dir>0?'CE':'PE',leg=n=>(K+dir*n)+rr,start={[leg(-100)]:10,[leg(-50)]:10,[leg(0)]:25,[leg(50)]:25,[leg(100)]:40},oi={};
  for(const n of [-100,-50,0,50,100])oi[leg(n)]=-500;
  return {rr,leg,cfg:{polls:[-70,20,50],oi,fut:i=>K+(i>=10?20*dir:0),
    px:(n,i)=>start[n]!=null&&i>=start[n]?{bid:103,iv:16.5}:null,...extra}};
}
const sellers=(cfg,side,skip)=>{run(cfg,-70,60,skip);return read(make(60,cfg),side).sellers;};
for(const dir of [1,-1]){
  const word=dir>0?'calls':'puts';
  test((dir>0?'CE':'PE')+' 183 split evidence: seven checks from four strikes are not a covering statement',()=>{
    // 23 Dec code: "Possible forced covering in calls · 7 of 7 checks" for this fixture.
    // One strike is quoted through its old ask, another has IV up, a third has OI down, a fourth persisted.
    const {rr,leg,cfg}=split(dir),r=sellers(cfg,rr),f=r.facts;
    assert.equal(f.record.sell_checks_any,7);                 // the earlier any-strike rule still passes
    assert.equal(f.record.sell_possible_covering,0);assert.equal(f.record.sell_split,1);
    assert.equal(f.record.sell_checks,4);assert.equal(f.record.sell_cover_leg,leg(-100));
    assert.equal(badge(f,'Evidence split across strikes · no one contract has it all').tone,'need');
    assert.ok(badge(f,'Covering not shown · '+leg(-100)+' has 4 of 7 checks'));
    assert.ok(badge(f,'Chain stress across strikes: 4 '+word+' dearer · in order'));
    assert.ok(!f.badges.some(b=>b.text.startsWith('Covering consistent')));
    // Each check names the strike that shows it. No strike shows more than one of the last four.
    const seen=f.tables[2].rows.map(x=>x[1]);
    assert.deepEqual(plain(seen.slice(3)),[leg(-50),leg(0),'None',leg(-100)]);
    assert.deepEqual(plain([-100,-50,0,50].map(n=>row(f,leg(n),1)[9])),['1/4','1/4','1/4','0/4']);
    assert.equal(row(f,leg(50),1)[4],'-500');assert.ok(row(f,leg(50),1)[7].endsWith('may predate the stress'));
    bounded(f);
  });
  test((dir>0?'CE':'PE')+' coherent event at one contract, both ends of the OI interval shown',()=>{
    const {rr,leg,cfg}=coherent(dir),r=sellers(cfg,rr),f=r.facts;
    assert.equal(f.record.sell_possible_covering,1);assert.equal(f.record.sell_checks,7);assert.equal(f.record.sell_split,0);
    assert.equal(f.record.sell_cover_leg,leg(-100));assert.equal(f.record.sell_oi_timing,'after');
    assert.deepEqual([f.record.sell_oi_from,f.record.sell_oi_to],[T+20,T+50]);
    assert.equal(badge(f,'Covering consistent with the evidence at '+leg(-100)+' · 7 of 7').tone,'plus');
    assert.equal(row(f,leg(-100),1)[7],'10:00:20–10:00:50 · after stress seen');
    assert.equal(row(f,leg(-100),1)[9],'4/4');
    assert.equal(f.tables[2].head[2],'At '+leg(-100));
    assert.deepEqual(plain(f.tables[2].rows.map(x=>x[2])),Array(7).fill('Yes'));
    // The wording the review asked for.
    const text=JSON.stringify(f);
    assert.ok(!/forced|lifted|trapped|fear|panic/i.test(text));
    assert.deepEqual(plain(f.tables[1].head.slice(2,3).concat(f.tables[1].head[6])),['Quote through earlier ask','At last two 15s checkpoints']);
    assert.ok(f.tables[1].note.includes('quote move, not a trade')&&f.tables[1].note.includes('Movement between them is unseen'));
    assert.ok(f.tables[2].note.includes('futures midpoint')&&f.tables[2].note.includes('no independent spot confirmation'));
    assert.ok(badge(f,'Futures mid '));
    assert.equal(row(f,leg(-100),1)[8],60);                    // traded quantity in the window, beside the quote move
    // The story earns nothing. Remove every poll and stressed quote detail: same value and quality.
    const bare=sellers({...cfg,polls:[-70],oi:{}},rr);
    assert.equal(bare.value,r.value);assert.equal(bare.quality,r.quality);
    assert.equal(bare.facts.record.sell_possible_covering,0);
    // The opposite reading sees the same statement against it.
    const against=sellers(cfg,other(rr)).facts;
    assert.equal(badge(against,'Covering consistent with the evidence at '+leg(-100)).tone,'minus');
    assert.deepEqual(plain(against.tables),plain(f.tables));
    bounded(f);
  });
  test((dir>0?'CE':'PE')+' earlier OI decline, missing onset, opposing strike and no poll are rejected',()=>{
    // 183's cited fixture: polls at −70s and +30s against the 0..60s window.
    // 23 Dec code: 7 of 7 and the covering words. Part or all of the fall may predate the stress.
    let {rr,leg,cfg}=coherent(dir,{polls:[-70,30]}),f=sellers(cfg,rr).facts;
    assert.equal(f.record.sell_possible_covering,0);assert.equal(f.record.sell_checks,6);
    assert.equal(f.record.sell_checks_any,7);assert.equal(f.record.sell_split,0);
    assert.equal(f.record.sell_oi_timing,'ambiguous');
    assert.equal(badge(f,'OI fell 09:58:50–10:00:30 · may predate the stress').tone,'need');
    assert.ok(badge(f,'Not known: OI down after its stress was seen'));
    assert.equal(row(f,'OI down after its stress was seen',2)[2],'Not known · timing ambiguous');
    assert.equal(row(f,'OI down after its stress was seen',2)[1],'None');
    // Live polls are never closer than 90s (config.CHAIN_POLL_S), so this is the normal live case. Said on the page.
    assert.ok(f.tables[1].note.includes('These two polls are 100s apart, longer than this 60s window, so the fall cannot be dated inside it.'));
    assert.ok(!sellers(coherent(dir).cfg,rr).facts.tables[1].note.includes('cannot be dated inside it'));
    // The older poll sits between the first sighting of two strikes: only the earlier strike qualifies.
    ({rr,leg,cfg}=coherent(dir));
    f=sellers(cfg,rr).facts;
    assert.equal(row(f,leg(0),1)[7],'10:00:20–10:00:50 · may predate the stress');
    assert.equal(row(f,'OI down after its stress was seen',2)[1],[leg(-100),leg(-50)].join(', '));
    // Missing onset: the checkpoint where the stress began was not received. Never assumed.
    f=sellers(cfg,rr,i=>i>=14&&i<=16).facts;
    assert.equal(f.record.sell_possible_covering,0);assert.equal(f.record.sell_order,null);
    assert.equal(f.record.sell_oi_timing,'ambiguous');
    assert.equal(row(f,leg(-100),1)[5],'Stressed · start not seen');
    assert.ok(row(f,leg(-100),1)[7].endsWith('may predate the stress'));
    assert.ok(badge(f,'Not known: stress in strike order, OI down after its stress was seen'));
    // One contract has all seven, another stressed strike on the same side shows OI rising.
    ({rr,leg,cfg}=coherent(dir));cfg.oi[leg(50)]=900;
    f=sellers(cfg,rr).facts;
    assert.equal(f.record.sell_checks,7);assert.equal(f.record.sell_possible_covering,0);assert.equal(f.record.sell_opposed,1);
    assert.ok(badge(f,'Covering not shown · opposing evidence at another strike'));
    assert.ok(badge(f,'Against: '+leg(50)+' OI up'));
    // No poll inside the window: nothing is dated, nothing is claimed.
    ({rr,leg,cfg}=coherent(dir,{polls:[-70,-10]}));
    f=sellers(cfg,rr).facts;
    assert.deepEqual([f.record.sell_oi_from,f.record.sell_oi_to,f.record.sell_oi_timing,f.record.sell_possible_covering],[null,null,null,0]);
    assert.equal(row(f,leg(-100),1)[7],null);
  });
  test((dir>0?'CE':'PE')+' no look-ahead: a prepared seller story ignores later polls and quotes',()=>{
    const {rr,cfg}=coherent(dir);
    run(cfg,-70,60);
    const now=plain(read(make(60,cfg),rr).sellers);
    run(cfg,-70,60);
    const pending=flow.prepare(make(60,cfg));
    const wild={...cfg,polls:[-70,20,50,62],px:()=>({bid:400,iv:60}),fut:()=>K-40*dir};
    for(let i=61;i<=66;i++)flow.prepare(make(i,wild));
    assert.deepEqual(plain(pending(rr,{qty:130}).sellers),now);
  });
}
test('calls and puts mirror in both seller statements',()=>{
  const norm=f=>{const x=plain(f.record);x.sell_fut_move=Math.abs(x.sell_fut_move);delete x.sell_side;
    x.sell_cover_leg=x.sell_cover_leg&&Math.abs(+x.sell_cover_leg.slice(0,-2)-K);return x;};
  for(const build of [coherent,split]){
    const a=sellers(build(1).cfg,'CE'),b=sellers(build(-1).cfg,'PE');
    assert.deepEqual(norm(a.facts),norm(b.facts));
    assert.equal(a.value,b.value);assert.equal(a.quality,b.quality);
    assert.deepEqual(a.facts.badges.map(x=>x.tone),b.facts.badges.map(x=>x.tone));
  }
});

// ================= H-06 · which rule the queue response came through =================
const lift=(i,d=.5)=>i>=10?{imb_q:d,imb_o:d,bid:100+d,depth_bid:100+d,ask:100.2+d}:null;
const futBook=d=>i=>({ttq:5000+10*Math.floor(i),imb_q:i>=10?.5*d:0,imb_o:i>=10?.5*d:0,sbo:5,sso:5,
  bid_cls:'HOLDING',ask_cls:'HOLDING',bid_ord_cls:'HOLDING',ask_ord_cls:'HOLDING'});
for(const rr of ['CE','PE']){
  const d=rr==='CE'?1:-1,own=K+rr;
  const queue=cfg=>{run(cfg,0,10);return read(make(10,cfg),rr).flow;};
  test(rr+' the futures leg is scored on the old rule and is labelled unverified',()=>{
    // 23 Dec code: the futures row read "unverified" with a response of 58.0 and no note that the
    // feed never carries a signed rate for the futures. fut_book has classes only.
    const cfg={futBook:futBook(d),fut:i=>K+(i>=10?d:0)};
    const f=queue(cfg),table=f.facts.tables.find(t=>/Queue change classes/.test(t.title));
    const unit=100*Math.tanh(1)*Math.tanh(1);
    near(f.value,.25*unit);near(f.quality,1);
    assert.equal(table.rows.at(-1)[0],'Futures');assert.equal(table.rows.at(-1)[1],'unverified (old rule)');
    near(table.rows.at(-1)[8],d*unit);
    assert.deepEqual([f.facts.record.fut_class,f.facts.record.resp_signed_pct,f.facts.record.resp_unverified_pct],['unverified',0,100]);
    assert.equal(badge(f.facts,'Response through: signed-rate legs 0% · unverified (old rule) 100%').tone,'need');
    assert.ok(f.items.some(t=>t.startsWith('Futures · unverified (old rule).')&&t.includes('no signed rate')));
    assert.ok(table.note.includes('always so for the futures')&&table.note.includes('may include prints from before this window'));
    bounded(f.facts,6000);
  });
  test(rr+' shares: a signed-rate option leg beside the unverified futures leg',()=>{
    const cfg={futBook:futBook(d),fut:i=>K+(i>=10?d:0),
      px:(n,i)=>n===own&&i>=10?{bid:100.5,ask:100.7}:null,
      row:(n,i)=>n===own&&i>=10?{imb_q:.5,imb_o:.5,agg_b:120,agg_s:40}:null};
    const f=queue(cfg),a=100*Math.tanh(1)*Math.tanh(.5/.2),b=100*Math.tanh(1)*Math.tanh(1);
    assert.equal(f.facts.record.own_class,'aggression');
    near(f.value,.40*a+.25*b);
    const plainShare=Math.round(100*.25*b/(.40*a+.25*b));
    assert.deepEqual([f.facts.record.resp_signed_pct,f.facts.record.resp_unverified_pct],[100-plainShare,plainShare]);
    assert.ok(badge(f.facts,'Response through: signed-rate legs '+(100-plainShare)+'% · unverified (old rule) '+plainShare+'%'));
    // Without the futures book the whole response is through the signed-rate leg.
    const alone=queue({...cfg,futBook:undefined});
    assert.deepEqual([alone.facts.record.resp_signed_pct,alone.facts.record.resp_unverified_pct,alone.facts.record.fut_class],[100,0,'unknown']);
    assert.equal(badge(alone.facts,'Response through').tone,'quiet');
    // An option row without signed rates is the old rule too, and says so.
    const old=queue({...cfg,futBook:undefined,row:(n,i)=>n===own&&i>=10?{imb_q:.5,imb_o:.5}:null});
    assert.equal(old.facts.record.own_class,'unverified');assert.equal(old.value,alone.value);
    assert.ok(badge(old.facts,'10s queue: unverified (old rule) · signed prints not published'));
    assert.equal(old.facts.record.resp_unverified_pct,100);
    assert.equal(old.facts.tables.find(t=>/Queue change classes/.test(t.title)).rows[0][1],'unverified (old rule)');
  });
  test(rr+' an averaged signed rate is never presented as this window’s volume',()=>{
    // 10 units traded in the window. A buy rate of 500/s cannot have come from them:
    // 10 × ln2/10 = 0.69/s at most. The score is unchanged. The page says how much must be older.
    const stale={px:(n,i)=>n===own&&i>=10?{bid:100.5,ask:100.7}:null,
      row:(n,i)=>n===own&&i>=10?{imb_q:.5,imb_o:.5,agg_b:500,agg_s:20}:null};
    let f=queue(stale);
    assert.equal(f.facts.record.own_class,'aggression');assert.equal(f.facts.record.own_volume,10);
    near(f.value,.40*100*Math.tanh(1)*Math.tanh(2.5)/.75);
    const floor=Math.floor(100*(1-(10*Math.LN2/10+1)/520));
    assert.equal(floor,99);assert.equal(f.facts.record.rate_older_min_pct,99);
    assert.equal(badge(f.facts,'Averaged rate, may include older prints · at least 99% older').tone,'need');
    assert.ok(f.items.some(t=>t.includes('averaged with a ten-second half-life, may include older prints')));
    // Heavy trading in the window: the older share has no floor, and no ceiling can be given.
    const busy={...stale,row:(n,i)=>n===own&&i>=10?{imb_q:.5,imb_o:.5,agg_b:500,agg_s:20,ttq:1200+9000}:null};
    f=queue(busy);
    assert.equal(f.facts.record.own_class,'aggression');assert.equal(f.facts.record.rate_older_min_pct,0);
    assert.ok(badge(f.facts,'Averaged rate, may include older prints · older share not bounded'));
    // No signed rate published: nothing is said about an averaged rate.
    f=queue({px:stale.px,row:(n,i)=>n===own&&i>=10?{imb_q:.5,imb_o:.5}:null});
    assert.equal(f.facts.record.rate_older_min_pct,null);assert.ok(!badge(f.facts,'Averaged rate'));
    bounded(f.facts,6000);
  });
}

// ================= C-01 · interruption against reset =================
const oiUp={oi:{[K+'PE']:5000},px:(n,i)=>i>=90&&n===K+'PE'?{bid:98,iv:14}:null,polls:[0,90,180,270]};
for(const rr of ['CE','PE']){
  const feed=(from,to,cfg=oiUp)=>{for(let i=from;i<to;i++)flow.prepare(make(i,cfg));};
  test(rr+' interrupt() as the shared model calls it: what goes, what stays, and for how long',()=>{
    run(oiUp,0,100);
    const before=plain(read(make(100,oiUp),rr));
    assert.ok(before.flow.value!==null&&before.sellers.value!==null&&before.position.value!==0);
    assert.equal(before.position.facts.record.oi_confirmed,1);
    window.ApexFlows.interrupt();
    // First publication after the break. Queue and wing IV have no baseline. OI is numeric at once:
    // both polls and both frozen premiums were taken before the break, in one unbroken stretch.
    let r=read(make(101,oiUp),rr);
    assert.equal(r.flow.value,null);assert.equal(r.flow.reason,'Building queue history');assert.equal(r.flow.flowProof?.baseline??null,null);
    assert.equal(r.sellers.value,null);assert.equal(r.sellers.reason,'Need matched wings');
    assert.equal(r.position.value,before.position.value);assert.equal(r.position.facts.record.oi_marks,'paired');
    assert.deepEqual(plain(r.position.facts.tables),before.position.facts.tables);
    assert.equal(r.position.facts.record.oi_age_s,11);
    // Queue: numeric again 10 seconds after the first accepted publication, not before.
    feed(102,110);
    assert.equal(read(make(110,oiUp),rr).flow.value,null);
    r=read(make(111,oiUp),rr);
    assert.equal(r.flow.value,0);near(r.flow.quality,.75);assert.equal(r.flow.flowProof.baseline,T+101);
    // Sellers: numeric again 60 seconds after it, not before.
    feed(112,160);
    assert.equal(read(make(160,oiUp),rr).sellers.value,null);
    r=read(make(161,oiUp),rr);
    assert.equal(r.sellers.value,0);assert.equal(r.sellers.quality,1);
    // The next poll (180s) was received after the break, the one before it (90s) before the break.
    // OI is compared. The premiums on either side of the break are not.
    feed(162,180);
    r=read(make(180,oiUp),rr);
    assert.equal(r.position.facts.record.oi_marks,'break');
    assert.equal(badge(r.position.facts,'Feed break between these polls · premium not matched across it').tone,'need');
    assert.deepEqual([r.position.facts.record.oi_confirmed,r.position.facts.record.oi_half],[0,1]);
    near(r.position.value,(rr==='CE'?1:-1)*100*Math.tanh(10*2500/(SIDE+5000)));   // half of +5,000 on 1,005,000 puts
    assert.ok(r.position.facts.tables[0].note.includes('interrupted between the polls'));
    // Both later polls lie after the break: premiums pair again.
    feed(181,270);
    r=read(make(270,oiUp),rr);
    assert.equal(r.position.facts.record.oi_marks,'paired');
  });
  test(rr+' a 10-second queue response is never bridged, however the break is signalled',()=>{
    const moved={...oiUp,px:(n,i)=>n===K+rr&&i>=100?{bid:100.5,ask:100.7}:oiUp.px(n,i),
      row:(n,i)=>n===K+rr&&i>=100?{imb_q:.5,imb_o:.5}:null};
    run(moved,0,100);
    assert.ok(read(make(100,moved),rr).flow.value>0);            // unbroken: the move scores
    for(const signal of [{reconnects:()=>1},{gaps:()=>1}]){
      run(moved,0,100);
      const r=read(make(100,{...moved,...signal}),rr);
      assert.equal(r.flow.value,null);assert.equal(r.sellers.value,null);assert.ok(r.position.quality>0);
    }
    run(moved,0,95);                                            // 5.5 seconds of silence
    let r=flow(make(100.5,moved),rr,{qty:130});
    assert.equal(r.flow.value,null);assert.equal(r.sellers.value,null);assert.ok(r.position.quality>0);
    run(moved,0,99);                                            // a blackout publication, then a clean one
    r=read(make(99,{...moved,blackout:()=>true}),rr);
    assert.deepEqual([r.flow.value,r.position.value,r.sellers.value],[null,null,null]);
    assert.equal(r.position.reason,'Fresh market snapshot unavailable');
    r=read(make(100,moved),rr);
    assert.equal(r.flow.value,null);assert.equal(r.sellers.value,null);assert.ok(r.position.quality>0);
    for(const mutate of [s=>s.feed='RECONNECTING',s=>s.health={lag_s:6},s=>s.conductor={inputs:{paused:true}},s=>s.pos={unresolved:true}]){
      run(moved,0,99);
      const bad=make(99,moved);mutate(bad);
      assert.equal(read(bad,rr).position.value,null);
      r=read(make(100,moved),rr);
      assert.equal(r.flow.value,null);assert.equal(r.sellers.value,null);assert.ok(r.position.quality>0,String(mutate));
    }
  });
  test(rr+' reset(), a new day, a new expiry, a mode switch or a backwards clock still wipe everything',()=>{
    run(oiUp,0,100);
    window.ApexFlows.reset();
    let r=read(make(100,oiUp),rr);
    assert.deepEqual([r.flow.value,r.position.value,r.sellers.value],[null,null,null]);assert.equal(r.position.reason,'One chain only');
    for(const mutate of [s=>s.now='2026-12-21 10:00:00',s=>s.mode='replay',s=>s.published_s-=30,
        s=>{s.w0=s.chain_expiry='2026-12-29';}]){
      run(oiUp,0,100);
      const s=make(100,oiUp);mutate(s);
      r=read(s,rr);
      assert.deepEqual([r.flow.value,r.position.value,r.sellers.value],[null,null,null],String(mutate));
      // No earlier poll comes back on the next clean publication either.
      assert.equal(read(make(101,oiUp),rr).position.reason,'One chain only',String(mutate));
    }
    // An expiry already past is unreadable, and nothing held survives it.
    run(oiUp,0,100);
    const spent=make(100,oiUp);spent.w0=spent.chain_expiry='2026-12-15';
    assert.equal(read(spent,rr).position.reason,'Fresh market snapshot unavailable');
    assert.equal(read(make(101,oiUp),rr).position.reason,'One chain only');
  });
  test(rr+' a kept poll is still subject to its own age and identity rules',()=>{
    // Silent for 50 seconds: the 90s receipt is 60s old and still inside its 135s limit.
    run(oiUp,0,100);
    window.ApexFlows.interrupt();
    let r=read(make(150,oiUp),rr);
    assert.ok(r.position.quality>0);assert.equal(r.position.facts.record.oi_age_s,60);
    // Silent until the receipt is 140s old: unavailable, and the polls are dropped for good.
    run({...oiUp,polls:[0,90]},0,100);
    window.ApexFlows.interrupt();
    r=read(make(230,{...oiUp,polls:[0,90]}),rr);
    assert.equal(r.position.reason,'Chain unavailable');
    // A poll that arrived during the silence and was first seen 20s late carries no premium.
    run(oiUp,0,100);
    window.ApexFlows.interrupt();
    r=read(make(200,oiUp),rr);
    assert.equal(r.position.facts.record.oi_marks,'late');assert.ok(badge(r.position.facts,'No premium matched to these polls'));
    // A receipt stamped earlier than the latest one seen is rejected after a break as before it.
    run(oiUp,0,100);
    window.ApexFlows.interrupt();
    const back=make(101,oiUp);back.chain_stamp_s-=50;back.pressure.chain_age+=50;
    assert.equal(read(back,rr).position.value,null);
  });
}
test('tracked price levels are dropped by an interruption',()=>{
  const ladder=(t,bids)=>({received:t,stamp:t,volume:500,bids,asks:[[101,200,2]]});
  const wall=[[100,200,2],[99.5,3000,9],[99,100,1]],gone=[[100,200,2],[99.5,100,1],[99,100,1]];
  const held=i=>{
    const s=make(i,{});
    s.pos={id:2*K+1,rr:'CE',strike:K,key:'NIFTY|OPT|'+day+'|'+K+'|CE',qty:130,t_in:s.published_s-1,trigger_t:s.published_s-1.5,entry:90};
    return s;
  };
  const carry=(s,bids)=>{envelope={day,made:s.published_s,expiry:day,generation:0,context:{depth:{[K+'|CE']:ladder(s.published_s-.1,bids)},terms:{}}};};
  const events=broken=>{
    run({},0,10);
    const a=held(10);carry(a,wall);read(a);
    if(broken)window.ApexFlows.interrupt();
    const b=held(11);carry(b,gone);
    return read(b).flow.facts.record.level_events;
  };
  assert.equal(events(false),1);     // the wall leaving is one tracked event in an unbroken stream
  assert.equal(events(true),0);      // across a break it is never compared
  envelope=null;
});
day='2026-12-29';T=Date.parse(day+'T10:00:00+05:30')/1000;
for(const rr of ['CE','PE']){
  test(rr+' D229 no proxy votes or quality for unsupported OI changes',()=>{
    const key=K+rr, far=(K+500)+rr;
    const position=cfg=>{run(cfg,0,90);return read(make(90,cfg),rr).position;};
    const unknown=position({oi:{[far]:10000}});
    assert.equal(unknown.facts.record.oi_half,0);
    assert.equal(unknown.facts.record.oi_set_aside,1);
    assert.equal(unknown.quality,0);assert.equal(unknown.value,null);
    const mixed=position({oi:{[far]:30000,[key]:10000},px:(leg,i)=>i>=90&&leg===key?{bid:98,iv:14}:null});
    assert.equal(mixed.facts.record.oi_confirmed,1);
    assert.equal(mixed.facts.record.oi_set_aside,1);
    near(mixed.quality,.25);
    reconciles(mixed,rr);
  });
}
console.log('PASS '+cases+' doc 184 cases: OI netting and reconciliation, one-contract covering, queue rule shares, interruption (ideas184_flows)');
