'use strict';
// Idea 2 · the fifty Nifty stocks. Constructed publications only: no feed, no
// timer, no stored market sample. The dated roster file supplies names,
// weights and sectors exactly as the separate stock process publishes them.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const w={};
new Function('window',fs.readFileSync(path.join(__dirname,'../apex/static/insight-stocks.js'),'utf8'))(w);
const ROSTER=fs.readFileSync(path.join(__dirname,'../apex/rules/nifty50_20261125.csv'),'utf8').trim().split(/\r?\n/).slice(1)
  .map(l=>l.split(',')).map(([sym,,wt,group])=>[sym,Number(wt),group]);
assert.equal(ROSTER.length,50);
assert.ok(Math.abs(ROSTER.reduce((n,r)=>n+r[1],0)-100)<1e-9);
const BY=ROSTER.slice().sort((a,b)=>b[1]-a[1] || (a[0]<b[0]?-1:1));   // heaviest first
const W=Object.fromEntries(ROSTER.map(r=>[r[0],r[1]]));
const day='2026-12-22', T0=100020;                                   // a whole clock minute
const near=(a,b,e=1e-9)=>assert.ok(Math.abs(a-b)<=e,a+' differs from '+b);

// One publication. `px(sym,sec,i)` gives the candle close or null.
function pub(sec,o={}) {
  const t=T0+sec, lag=o.lag||0, px=o.px||(()=>100), age=o.age||(()=>lag+.5);
  const rows=o.roster||ROSTER;
  w.niftyBreadth=o.packets||[{day,made:t-lag,stream:o.stream||'g1',status:'Streaming',asof:'2026-11-25',
    verified:'2026-12-21',resolved:o.resolved??50,
    stocks:rows.map(([sym,wt,g],i)=>{
      const p=px(sym,sec,i);
      return p==null ? [sym,wt,g,null,null] : [sym,wt,g,t-age(sym,sec,i),p];
    })}];
  const s={now:day+' 10:01:00',feed:'LIVE',mode:o.mode||'live',published_s:t,reconnects:o.reconnects??1,
    blackout:{on:!!o.blackout,gaps_today:o.gaps??0},eq:o.eq||[],atm:o.atm??25000};
  if(o.fut!=null)Object.assign(s,{fut_ltp:o.fut,fut_age:.1,fut_trade_age_s:.1});
  if(o.side==='both')return [w.ApexStocks(s,'CE'),w.ApexStocks(s,'PE')];
  return w.ApexStocks(s,o.side||'CE');
}
// Every five seconds from `from` up to but not including `to`.
function walk(from,to,o) { for(let sec=from;sec<to;sec+=5)pub(sec,o); }
const table=(r,title)=>r.facts.tables.find(x=>x.title.startsWith(title));
const row=(r,title,name)=>table(r,title).rows.find(x=>x[0]===name);
const badge=(r,re)=>r.facts.badges.find(b=>re.test(b.text));
let passed=0;
function check(name,fn) {
  w.ApexStocks.reset();w.niftyBreadth=[];
  try{fn();console.log('ok',name);passed++;}
  catch(e){console.error('FAIL',name,'\n',e.stack||e.message);process.exitCode=1;}
}

check('calls and puts mirror; points, lists and the record reconcile',()=>{
  // Sparse publications: no earlier minutes exist, so the plain 0.10% scale applies.
  const px=(sym,sec,i)=>{
    const up=i%3!==0;                       // two thirds rise, one third falls
    const k=sec>=900?3:sec>=840?2:sec>=600?1:0;
    return 100*(1+(up?1:-1)*[0,.001,.0015,.002][k]);
  };
  for(const sec of [0,600,840])pub(sec,{px});
  const [ce,pe]=pub(900,{px,side:'both'});
  assert.equal(ce.scope,'50/50 scored');assert.equal(pe.scope,'50/50 scored');
  near(ce.value,-pe.value);near(ce.quality,1);near(pe.quality,1);
  assert.notEqual(ce.value,0);
  for(const r of [ce,pe]) {
    const pts=r.attribution.reduce((n,x)=>n+x.net,0);
    near(pts,.20*r.quality*r.value);
    near(r.facts.record.pts,pts,6e-4);
    assert.equal(r.facts.record.mapped,50);assert.equal(r.facts.record.fresh,50);
    assert.equal(r.facts.record.matched_1m,50);assert.equal(r.facts.record.scored,50);
    assert.equal(r.facts.record.full_15m,50);
    near(r.facts.record.w_1m,100,1e-6);near(r.facts.record.w_4m,100,1e-6);near(r.facts.record.w_10m,100,1e-6);
    assert.equal(r.facts.record.unseen,0);assert.equal(r.facts.record.can_flip,0);
    assert.equal(r.facts.record.src_candle,50);assert.equal(r.facts.record.src_primary,0);
  }
  // What is for the call is against the put, name by name and to the same size.
  const c=table(ce,'Heavyweights').rows, p=table(pe,'Heavyweights').rows;
  assert.equal(c.length,12);
  c.forEach((x,i)=>{
    assert.equal(x[0],BY[i][0]);assert.equal(x[0],p[i][0]);
    assert.equal(x[2],p[i][2]);                                  // the stock's own move is the same fact
    near(x[5],-p[i][6],1e-9);near(x[6],-p[i][5],1e-9);
  });
  assert.equal(ce.facts.record.side,'CE');assert.equal(pe.facts.record.side,'PE');
  assert.match(badge(ce,/scored/).text,/^50\/50 scored · 100% weight$/);
  // The reading does not depend on which strike is being held.
  w.ApexStocks.reset();
  for(const sec of [0,600,840])pub(sec,{px,atm:23000});
  assert.deepEqual(JSON.parse(JSON.stringify(pub(900,{px,atm:23000}))),JSON.parse(JSON.stringify(ce)));
});

check('a candle reconnect keeps valid pairs; the reading equals an unbroken stream',()=>{
  const px=(sym,sec,i)=>100+sec/500+(i%2?sec/900:0);
  for(const sec of [0,600,840])pub(sec,{px});
  const whole=pub(900,{px});
  w.ApexStocks.reset();
  pub(0,{px,stream:'9-1'});pub(600,{px,stream:'9-1'});pub(840,{px,stream:'9-2'});
  const [ce,pe]=pub(900,{px,stream:'9-3',side:'both'});
  assert.equal(ce.scope,'50/50 scored');
  near(ce.value,whole.value);near(ce.quality,1);near(pe.value,-ce.value);near(pe.quality,1);
  assert.equal(ce.attribution.filter(x=>x.windows===3).length,50);
  // Two changes of connection inside each name's fifteen minutes.
  assert.equal(ce.facts.record.bridged,100);
  assert.ok(badge(ce,/kept across a candle reconnect/));
  assert.match(ce.items.join('|'),/span a new connection/);
  assert.equal(whole.facts.record.bridged,0);
});

check('a reconnect never splices two price sources, and interleaved streams are refused',()=>{
  const [a,b,c]=[BY[0][0],BY[1][0],BY[2][0]];
  const quote=(sym,id,ltp)=>({id,sym,ltp,age_s:.4,wn:W[sym],wtag:'exact'});
  // a: candle now, only a primary quote a minute ago. b: the reverse. c: both at both ends.
  pub(0,{stream:'9-1',px:sym=>sym===a?null:100,eq:[quote(a,1,100),quote(c,3,100)]});
  const r=pub(60,{stream:'9-2',px:sym=>sym===b?null:101,eq:[quote(b,2,200),quote(c,3,555)]});
  assert.equal(r.scope,'48/50 scored');
  assert.equal(row(r,'Price source',a)[3],'fresh, no 1m pair');
  assert.equal(row(r,'Price source',b)[3],'fresh, no 1m pair');
  assert.equal(row(r,'Price source',c)[4],'candle');
  near(row(r,'Heavyweights',c)[2],1);                      // 100 → 101 from candles, never 100 → 555
  near(r.quality,.60*(100-W[a]-W[b])/100);
  assert.equal(r.facts.record.bridged,48);
  // A generation that returns after a later one means two writers at once.
  w.ApexStocks.reset();
  pub(0,{stream:'9-1'});pub(.4,{stream:'9-2',px:()=>102});
  assert.equal(pub(60.5,{stream:'9-1',px:()=>101}).value,null);
  // The same holds inside one unbroken stream: candle and primary never pair.
  w.ApexStocks.reset();
  pub(0,{px:sym=>sym===a?null:100,eq:[quote(a,1,100)]});
  const same=pub(60,{px:()=>101});
  assert.equal(same.scope,'49/50 scored');
  assert.equal(row(same,'Price source',a)[3],'fresh, no 1m pair');
  // Walking back, a stream may not reappear behind a later one either.
  w.ApexStocks.reset();
  pub(0,{stream:'B'});pub(600,{stream:'A'});pub(840,{stream:'B'});
  const mixed=pub(900,{stream:'C',px:()=>100.05});
  assert.equal(mixed.attribution.filter(x=>x.windows===1).length,50);
  near(mixed.quality,.60);
  // With the dated roster but no candle, the primary quote pairs only inside
  // one connection of the main feed.
  for(const [reconnects,scope] of [[1,'1/50 scored'],[2,'1/50 fresh']]) {
    w.ApexStocks.reset();
    pub(0,{px:()=>null,eq:[quote(a,1,100)]});
    const r=pub(60,{px:()=>null,eq:[quote(a,1,101)],reconnects});
    assert.equal(r.scope,scope);
    if(reconnects===1){assert.equal(row(r,'Price source',a)[4],'primary');assert.equal(r.facts.record.src_primary,1);}
  }
  // A primary quote does not cross a new connection of the main feed.
  w.ApexStocks.reset();
  const empty={packets:[]};
  pub(0,{...empty,eq:[quote(a,1,100)]});
  assert.equal(pub(60,{...empty,eq:[quote(a,1,101)]}).scope,'1/50 scored');
  w.ApexStocks.reset();
  pub(0,{...empty,eq:[quote(a,1,100)]});
  assert.equal(pub(60,{...empty,eq:[quote(a,1,101)],reconnects:2}).value,null);
  w.ApexStocks.reset();
  pub(0,{...empty,eq:[quote(a,1,100)]});
  assert.equal(pub(60,{...empty,eq:[quote(a,1,101)],gaps:1}).value,null);
});

check('candles outlive a main-feed blackout and reconnect; nothing is read during one',()=>{
  pub(0,{px:()=>100});
  const dark=pub(30,{px:()=>250,blackout:true,gaps:1});
  assert.equal(dark.value,null);assert.equal(dark.facts,undefined);
  const r=pub(60,{px:()=>100.2,reconnects:2,gaps:1});
  assert.equal(r.scope,'50/50 scored');near(r.value,100);near(r.quality,.60);
  // The blackout publication was not stored: it cannot serve as an endpoint.
  assert.equal(pub(90,{px:()=>100.2,reconnects:2,gaps:1}).value,null);
  // A primary quote never pairs across a blackout, even if no counter moved.
  w.ApexStocks.reset();
  const quote=ltp=>[{id:1,sym:BY[0][0],ltp,age_s:.4,wn:BY[0][1],wtag:'exact'}];
  pub(0,{packets:[],eq:quote(100)});
  pub(30,{packets:[],eq:quote(100),blackout:true});
  assert.equal(pub(60,{packets:[],eq:quote(101)}).value,null);
});

check('stale names are excluded by their own stamp; the limit is ten seconds and shown',()=>{
  const [x,y,z]=[BY[0][0],BY[1][0],BY[2][0]];
  pub(0,{age:sym=>sym===x?9.9:sym===z?10.1:.5});
  const r=pub(60,{px:()=>100.1,age:sym=>sym===x?9.9:sym===y?10.1:.5});
  assert.equal(r.scope,'48/50 scored');
  assert.equal(row(r,'Price source',x)[3],'scored 1/3');
  near(row(r,'Price source',x)[5],9.9);
  assert.equal(row(r,'Price source',y)[3],'stale or missing');
  assert.equal(row(r,'Price source',y)[4],null);
  assert.equal(row(r,'Price source',z)[3],'fresh, no 1m pair');
  assert.equal(r.facts.record.fresh,49);assert.equal(r.facts.record.matched_1m,48);
  assert.equal(r.facts.record.limit_s,10);near(r.facts.record.oldest_s,9.9);
  assert.match(badge(r,/Oldest price/).text,/^Oldest price 9\.9s · limit 10s$/);
  assert.match(badge(r,/mapped/).text,/^50 mapped · 49 fresh · 48 matched 1m · 0 full 15m$/);
  // A late file is a status, not a verdict: each candle is judged by its own second.
  w.ApexStocks.reset();
  pub(0);
  const late=pub(60,{px:()=>100.1,lag:6});
  assert.equal(late.scope,'50/50 scored');assert.match(late.observer,/Candle feed stale/);
  near(late.facts.record.oldest_s,6.5);
  w.ApexStocks.reset();
  pub(0);
  const old=pub(60,{px:()=>100.1,lag:9.6});
  assert.equal(old.value,null);assert.equal(old.facts.record.fresh,0);
});

check('each stock is measured against its own earlier minutes, with a floor',()=>{
  const [a,b,c]=[BY[0][0],BY[1][0],BY[2][0]], T=1500;
  const swing={[a]:.0005,[b]:.002};
  const base=(sym,sec)=>100*(1+(Math.floor(sec/60)%2 ? swing[sym]||0 : 0));
  const px=(sym,sec)=>sec>=T ? ([a,b,c].includes(sym) ? base(sym,T-60)*1.001 : base(sym,T-60)) : base(sym,sec);
  walk(0,T,{px});
  const [ce,pe]=pub(T,{px,side:'both'});
  // Independent reference: root mean square of the last twenty one-minute returns ended by T−60.
  const usual=sym=>{
    let sum=0;
    for(let k=5;k<=24;k++){const r=100*(base(sym,60*k)/base(sym,60*(k-1))-1);sum+=r*r;}
    return Math.sqrt(sum/20);
  };
  const ua=usual(a), ub=usual(b);
  near(ua,.05,1e-4);near(ub,.2,1e-3);
  const A=row(ce,'Heavyweights',a), B=row(ce,'Heavyweights',b), C=row(ce,'Heavyweights',c);
  near(A[2],.1,1e-9);near(B[2],.1,1e-9);near(C[2],.1,1e-9);       // the same 0.10% move
  near(A[3],ua,6e-4);near(B[3],ub,6e-4);assert.equal(C[3],0);
  near(A[4],.1/ua,6e-3);near(B[4],.1/ub,6e-3);near(C[4],4,1e-9);  // floor: usual never under 0.025%
  // Full vote at twice the usual move: a full vote for A and C, a quarter for B.
  const net=sym=>ce.attribution.find(x=>x.sym===sym).net;
  near(net(a),.20*.60*W[a]*Math.min(1,.1/(2*ua)));
  near(net(b),.20*.60*W[b]*(.1/(2*ub)));
  near(net(c),.20*.60*W[c]);
  assert.ok(net(b)/W[b]<.3*net(a)/W[a]);
  near(ce.value,-pe.value);near(ce.quality,1);
  assert.equal(ce.facts.record.own_scale,50);assert.equal(ce.facts.record.plain_scale,0);
  near(row(pe,'Heavyweights',b)[6],-net(b),6e-4);                 // against the put
  // The usual move is never built from a candle on one side and a primary quote on the other.
  w.ApexStocks.reset();
  const flip=sec=>sec<720 && Math.floor(sec/60)%2===1;            // odd early minutes: primary only, at twice the price
  for(let sec=0;sec<=840;sec+=5) {
    var last=pub(sec,{px:sym=>sym===a && flip(sec) ? null : 100,
      eq:flip(sec) ? [{id:1,sym:a,ltp:200,age_s:.4,wn:W[a],wtag:'exact'}] : []});
  }
  assert.equal(last.scope,'50/50 scored');
  assert.equal(row(last,'Heavyweights',a)[3],null);               // too few same-source minutes: plain scale
  assert.equal(last.facts.record.own_scale,49);assert.equal(last.facts.record.plain_scale,1);
});

check('no look-ahead: later prices and later minutes change nothing already judged',()=>{
  // 1 · A later publication in the same second as an endpoint is not that endpoint.
  for(const sec of [0,600,840]){pub(sec+.1,{px:()=>100+sec/1000});pub(sec+.8,{px:()=>500});}
  const r=pub(900.3,{px:()=>100.9});
  w.ApexStocks.reset();
  for(const sec of [0,600,840])pub(sec+.1,{px:()=>100+sec/1000});
  const clean=pub(900.3,{px:()=>100.9});
  near(r.value,clean.value);near(r.quality,clean.quality);
  assert.deepEqual(r.attribution,clean.attribution);
  // 2 · The usual move for an interval uses only minutes that ended before it began.
  const T=2400, a=BY[0][0];
  const run=(wild,early)=>{
    w.ApexStocks.reset();
    const px=(sym,sec)=>{
      if(sym!==a)return 100;
      const m=Math.floor(sec/60);
      if(sec>=T-60)return 100.3;                               // flat through the last minute
      if(sec>=T-300)return m===Math.floor((T-300)/60)||sec>=T-120 ? 100.3 : 100.3*(1+(m%2?wild:-wild));
      if(sec>=T-900)return 100.1+(sec-(T-900))/3000;           // a slow rise into the earlier interval
      return 100*(1+(m%2?early:0));
    };
    walk(0,T,{px});
    return pub(T,{px});
  };
  const calm=run(0,.0004), wild=run(.004,.0004), other=run(0,.004);
  const net=r=>r.attribution.find(x=>x.sym===a).net;
  assert.ok(net(calm)>0);
  near(net(wild),net(calm),1e-12);       // turmoil inside the judged interval cannot rescale it
  assert.ok(net(other)<net(calm)*.5);    // an earlier, wilder history does
  assert.notEqual(row(wild,'Heavyweights',a)[3],row(calm,'Heavyweights',a)[3]); // but it is in the last minute's usual
  // 3 · A clock that runs backwards discards everything.
  w.ApexStocks.reset();
  pub(100);pub(160,{px:()=>101});
  assert.equal(pub(60,{px:()=>99}).value,null);
  assert.equal(pub(120,{px:()=>101}).scope,'50/50 scored');
});

check('missing weight: sector table, uncertainty arithmetic and honest quality',()=>{
  const seen=new Set(BY.slice(0,10).map(r=>r[0]));        // only the ten heaviest have prices
  const px=sym=>seen.has(sym)?100:null;
  pub(0,{px});
  const up=sym=>seen.has(sym)?100.2:null;
  const [ce,pe]=pub(60,{px:up,side:'both'});
  const wt=BY.slice(0,10).reduce((n,r)=>n+r[1],0);
  near(ce.value,100);near(ce.quality,.60*wt/100);
  const f=ce.facts.record, covered=.60*wt, pts=.20*covered;
  near(f.covered,covered,6e-3);near(f.unseen,100-covered,6e-3);
  near(f.pts,pts,6e-4);near(f.pts_worst,pts-.20*(100-covered),6e-4);near(f.pts_best,pts+.20*(100-covered),6e-4);
  assert.equal(f.can_flip,covered<100-covered?1:0);assert.equal(f.can_flip,1);
  assert.ok(f.pts_worst<0 && f.pts>0);
  assert.match(badge(ce,/Unseen weight/).text,/sign could flip$/);
  near(pe.facts.record.pts,-pts,6e-4);near(pe.facts.record.pts_worst,-pts-.20*(100-covered),6e-4);
  const worst=table(ce,'If the unseen weight').rows;
  near(worst[0][1],pts,6e-4);near(worst[1][1],pts-.20*(100-covered),6e-4);near(worst[1][2],covered-(100-covered),6e-3);
  // Sector rows: index weight sums to 100 and missing reconciles with scored.
  const rows=table(ce,'Missing weight by sector').rows;
  near(rows.reduce((n,x)=>n+x[1],0),100,.05);
  near(rows.reduce((n,x)=>n+x[2],0),wt,.05);
  near(rows.reduce((n,x)=>n+x[3],0),100-wt,.05);
  for(const x of rows){near(x[1],x[2]+x[3],.011);near(x[4],x[1],1e-9);near(x[5],x[1],1e-9);}
  assert.equal(rows.reduce((n,x)=>n+x[6],0),40);
  for(let i=1;i<rows.length;i++)assert.ok(rows[i-1][3]>=rows[i][3]);
  const sectorOf=g=>ROSTER.filter(r=>r[2]===g.toLowerCase()&&!seen.has(r[0])).reduce((n,r)=>n+r[1],0);
  near(rows[0][3],sectorOf(rows[0][0]),.006);
  assert.equal(badge(ce,/^Missing:/).text,`Missing: ${rows[0][0]} ${Number(rows[0][3].toFixed(1))}%`);
  assert.equal(f.miss_sector,rows[0][0]);
  assert.equal(badge(ce,/scored/).tone,'need');
  // One small name alone can never look like conviction.
  w.ApexStocks.reset();
  const tiny=BY[49][0], only=sym=>sym===tiny?100:null;
  pub(0,{px:only});
  const t=pub(60,{px:sym=>sym===tiny?101:null});
  near(t.value,100);near(t.quality,.60*W[tiny]/100);assert.ok(t.quality<.01);
  assert.equal(t.facts.record.can_flip,1);
  assert.match(badge(t,/scored/).text,/^1\/50 scored/);
});

check('basket against the future, same minute: stronger, weaker, in step; never called a lead (docs/183 H-07)',()=>{
  const run=(stock,future,T=600)=>{
    w.ApexStocks.reset();
    const calm=sec=>100*(1+(Math.floor(sec/60)%2 ? .0002 : 0));
    const px=(sym,sec)=>sec>=T ? calm(T-60)*(1+stock/100) : calm(sec);
    const fut=sec=>sec>=T ? 25000*(1+future/100) : 25000;
    for(let sec=0;sec<T;sec+=5)pub(sec,{px,fut:fut(sec)});
    return pub(T,{px,fut:fut(T),side:'both'});
  };
  // Earlier minutes: stocks swing 2 bp against a flat future, so the usual gap is 2 bp.
  let [ce,pe]=run(.10,.02);
  const REL='Relative performance (same minute)';
  let top=row(ce,REL,'Top 10 by weight'), all=row(ce,REL,'All listed names');
  near(top[2],10,1e-6);near(top[3],2,1e-6);near(top[4],8,1e-6);near(top[5],2,.01);near(top[6],4,.02);
  // docs/184: was 'Leads (up)'. A larger return in one minute is not a time order.
  assert.equal(top[7],9);assert.equal(top[8],'Stronger than future');assert.equal(all[8],'Stronger than future');
  near(top[1],BY.slice(0,10).reduce((n,r)=>n+r[1],0),.006);near(all[1],100,1e-6);
  // The stored field keeps its old word; the named one says what was measured.
  assert.equal(ce.facts.record.lead,'Leads');assert.equal(ce.facts.record.rel_1m,'Stronger than future');
  near(ce.facts.record.gap_bp,8,1e-6);
  // docs/184: was 'Leads future · top 10 +8 bp ahead', green for the call and red for the put.
  for(const r of [ce,pe]) {
    const b=badge(r,/^Same minute/);
    assert.equal(b.text,'Same minute · top 10 +8 bp vs future · not a lead');assert.equal(b.tone,'quiet');
    // The only "lead" left on the page is the badge saying this is not one.
    assert.doesNotMatch((JSON.stringify(r.facts.badges)+r.detail+r.items.join('|')).replaceAll('not a lead',''),/lead|lags/i);
  }
  assert.deepEqual(table(pe,REL).rows,table(ce,REL).rows);   // a market fact, the same for both sides
  assert.match(table(ce,REL).note,/does not show which moved first/);
  near(ce.value,-pe.value);
  [ce,pe]=run(.01,.10);
  assert.equal(row(ce,REL,'Top 10 by weight')[8],'Weaker than future');            // was 'Lags (up)'
  assert.equal(ce.facts.record.lead,'Lags');assert.equal(ce.facts.record.rel_1m,'Weaker than future');
  assert.equal(badge(ce,/^Same minute/).text,'Same minute · top 10 −9 bp vs future · not a lead');
  assert.equal(badge(ce,/^Same minute/).tone,'quiet');assert.equal(badge(pe,/^Same minute/).tone,'quiet');
  [ce,pe]=run(-.10,-.02);
  // Was 'Leads (down)': the basket fell 10 bp, the future 2. Its return was the lower one.
  assert.equal(row(ce,REL,'Top 10 by weight')[8],'Weaker than future');
  assert.equal(ce.facts.record.lead,'Leads');assert.equal(ce.facts.record.rel_1m,'Weaker than future');
  assert.equal(badge(pe,/^Same minute/).text,'Same minute · top 10 −8 bp vs future · not a lead');
  [ce]=run(.10,.09);
  assert.equal(row(ce,REL,'Top 10 by weight')[8],'In step');
  assert.equal(badge(ce,/^Same minute/).text,'Same minute · top 10 in step with future · gap +1 bp');
  [ce]=run(.10,.02,180);
  top=row(ce,REL,'Top 10 by weight');
  assert.equal(top[8],'Needs 5 earlier minutes');assert.equal(top[6],null);near(top[4],8,1e-6);
  assert.equal(ce.facts.record.lead_ratio,null);assert.equal(ce.facts.record.rel_1m,'Needs 5 earlier minutes');
  assert.equal(badge(ce,/^Same-minute comparison/).text,'Same-minute comparison: needs 5 earlier minutes');
  // The comparison is shown only. With no future the score is unchanged.
  const scored=ce.value;
  w.ApexStocks.reset();
  const px=(sym,sec)=>sec>=180 ? 100.1 : 100*(1+(Math.floor(sec/60)%2 ? .0002 : 0));
  for(let sec=0;sec<180;sec+=5)pub(sec,{px});
  const bare=pub(180,{px});
  near(bare.value,scored);
  assert.equal(row(bare,REL,'Top 10 by weight')[8],'Future not fresh at both ends');
});

check('more than 50 names or more than 100% weight is still rejected',()=>{
  const quote=(sym,id,wn)=>({id,sym,ltp:100,age_s:.4,wn,wtag:'exact'});
  const many=Array.from({length:51},(_,i)=>quote('X'+i,i+1,1));
  let r=pub(0,{packets:[],eq:many});
  assert.equal(r.value,null);assert.match(r.reason,/exceeds 50 stocks or 100% weight/);assert.equal(r.facts,undefined);
  r=pub(1,{packets:[],eq:[quote('A',1,60),quote('B',2,40.01)]});
  assert.match(r.reason,/exceeds 50 stocks or 100% weight/);
  // A roster of 51, or one that does not sum to 100, is refused whole.
  for(const roster of [[...ROSTER,['EXTRA',.5,'other']],ROSTER.map((x,i)=>i?x:[x[0],x[1]+1,x[2]]),ROSTER.slice(1)]) {
    w.ApexStocks.reset();
    pub(0,{roster});
    const bad=pub(60,{roster,px:()=>101});
    assert.equal(bad.value,null);assert.equal(bad.facts.record.fresh,0);
  }
  w.ApexStocks.reset();
  assert.equal(w.ApexStocks({published_s:T0,mode:'live',now:day+' 10:00:00',eq:[]},'XX').value,null);
});

check('facts stay small, bounded and serialisable in every state',()=>{
  const sizes=[];
  const bounded=r=>{
    const f=r.facts;
    assert.ok(f && Array.isArray(f.badges) && Array.isArray(f.tables));
    assert.ok(f.badges.length<=10);
    for(const b of f.badges){assert.ok(b.text.length<=72,b.text);assert.ok(['plus','minus','need','quiet'].includes(b.tone));}
    assert.ok(f.tables.length<=6);
    for(const t of f.tables) {
      assert.ok(t.head.length<=12 && t.rows.length<=60);
      for(const x of t.rows)assert.equal(x.length,t.head.length);
    }
    const keys=Object.keys(f.record);
    assert.ok(keys.length<=40,String(keys.length));
    for(const k of keys)assert.ok(f.record[k]===null || ['number','string'].includes(typeof f.record[k]),k);
    const text=JSON.stringify(f);
    assert.deepEqual(JSON.parse(text),f);
    sizes.push(text.length);
  };
  bounded(pub(0));                                           // waiting for a first pair
  assert.equal(w.ApexStocks.length>=2,true);
  const px=(sym,sec,i)=>100+(i%2?1:-1)*sec/700;
  for(const sec of [5,600,840])pub(sec,{px,fut:25000});
  for(const r of pub(900,{px,fut:25010,side:'both'}))bounded(r);
  bounded(pub(960,{px:()=>null}));                            // nothing fresh
  assert.ok(Math.max(...sizes)<9000,String(Math.max(...sizes)));
});

console.log(passed===11 && !process.exitCode ? 'PASS 11 constructed stock cases' : 'FAILED '+(11-passed)+' of 11 stock cases');
if(passed!==11)process.exitCode=1;
