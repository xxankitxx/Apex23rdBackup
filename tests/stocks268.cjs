'use strict';
// Generated publications only. Supply a frozen Doc267 root to compare the
// full public and observer answers, their ordered bytes and operation counts.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),ref=process.argv[2];
const counts=()=>({symbols:0,orders:0,gapScales:0,ranges:0});
function load(dir,observer){
  const w={evidenceObserver:observer},work={warm:counts(),held:counts(),sold:counts(),edge:counts()};
  let src=fs.readFileSync(path.join(dir,'apex/static/insight-stocks.js'),'utf8');
  // Count actual symbol normalizations, minute-order calculations, gap
  // scale reductions and formatted endpoint pairs in a private copy.
  const symbols=/(?:e\.)?sym\.trim\(\)\.toUpperCase\(\)/g;
  assert.equal(src.match(symbols).length,2);
  src=src.replace(symbols,'(work.current.symbols++,$&)');
  for(const [name,tag] of [['orders','const out={first:0,firstN:0'],
    ['gapScales',/\b(?:history|out)\.usual=Math\.max\(\.005/],
    ['ranges','const a=Number(apart[i][0].toFixed(1))']]){
    assert.equal(src.split(tag).length,2,name);
    src=src.replace(tag,'work.current.'+name+'++;$&');
  }
  new Function('window','work',src)(w,work);
  function read(raw,phase,i){
    work.current=work[phase];
    const {s,packets}=JSON.parse(raw),batch={brief:phase==='sold'&&i%6===2};
    w.niftyBreadth=packets;
    w.observerInputs=observer?{state:s,shareStockTables:true}:undefined;
    const sides=s.pos?[s.pos.rr]:i%2?['CE','PE']:['PE','CE'];
    const answers=sides.map(side=>{
      const a=w.ApexStocks(s,side,batch);
      return [a,a.facts?.tradeVotes];
    });
    if(!observer&&answers.length===2){
      const [x,y]=answers.map(([a])=>a.facts?.tables);
      if(x&&y)for(const [j,table] of x.entries()){
        assert.notEqual(table,y[j]);
        assert.notEqual(table.rows,y[j].rows);
        if(table.rows.length)assert.notEqual(table.rows[0],y[j].rows[0]);
      }
    }
    return answers;
  }
  return {read,work,cut:w.ApexStocks.interrupt,reset:w.ApexStocks.reset};
}
const day='2027-01-05',start=1800000000;
function publication(sec,phase,i){
  const t=start+sec;
  const eq=Array.from({length:50},(_,j)=>({
    sym:'N'+j,id:j,wn:2,group:'G'+j%7,wtag:'exact',age_s:j%4/10,
    chg:(j%3-1)/3,ltp:120+j+((i+j)%11)/10
  }));
  const stocks=eq.map((e,j)=>[e.sym,e.wn,e.group,t-j%5/4,e.ltp+.05]);
  const packet={day,stream:'one',made:t,status:'Streaming',asof:day,weights_source:'dated_csv',
    resolved:50,stocks,stats:{stale:1},cash_health:{N3:[0,0,0,'stale']}};
  const trade={rr:'PE',t_in:start+2401};
  const s={mode:'live',now:day,published_s:t,reconnects:0,eq,spot:25500,spot_range:{age:0},
    fut_ltp:25500+i%8,fut_age:0,fut_trade_age_s:0,pos:phase==='held'?trade:null,
    trades:phase==='sold'?[{...trade,t_out:start+2411}]:[]};
  return {s,packets:[packet]};
}
const results=[];
for(const observer of [false,true]){
  const next=load(root,observer),old=ref&&load(ref,observer);
  let reads=0,bytes=0,held=0,sold=0,edge=0;
  function check(row,phase,i){
    const raw=JSON.stringify(row),answer=next.read(raw,phase,i);
    const encoded=Buffer.from(JSON.stringify(answer));
    if(old){
      const prior=old.read(raw,phase,i),note=[observer,phase,i].join(' ');
      assert.deepStrictEqual(answer,prior,note);
      assert.ok(encoded.equals(Buffer.from(JSON.stringify(prior))),note+' ordered bytes');
    }
    bytes+=encoded.length;reads+=answer.length;
    const [a,votes]=answer[0];
    if(phase==='held'){
      assert.equal(a.facts.record.full_15m,50);
      assert.equal(votes?.length,observer?undefined:50);
      held++;
    }else if(phase==='sold'){
      assert.equal(answer.length,2);sold++;
    }else if(phase==='edge')edge++;
    return a;
  }
  // Fill and rotate all 38 retained marks. A single held read then gives
  // way to both sides of the same publication after the sale.
  for(let i=0;i<=40;i++){
    check(publication(60*i,'warm',i),'warm',i);
    if([25,35,39].includes(i))for(const offset of [8,16])
      check(publication(60*i+offset,'warm',i),'warm',i);
  }
  for(let i=0;i<80;i++){
    const phase=i<40?'held':'sold',row=publication(2401+i/4,phase,i);
    if(i%5===2)row.packets[0].stocks[i%50][4]=null;
    check(row,phase,i);
  }
  for(const phase of ['held','sold']){
    const work=next.work[phase];
    assert.equal(work.symbols,40*50);
    assert.equal(work.orders,0);
    assert.equal(work.gapScales,0);
    assert.equal(work.ranges,3*(phase==='held'?40:2*34));
    if(old)for(const k of Object.keys(work))assert.ok(work[k]<old.work[phase][k],phase+' '+k);
  }
  // New minute, reordered ties, interrupted streams, malformed rosters,
  // ambiguous primary identifiers, stale quotes and strict weight limits.
  for(let i=0;i<24;i++){
    const row=publication(2460+i*10,'edge',i),{s,packets:[packet]}=row;
    const {stocks}=packet;
    switch(i){
      case 1:stocks.reverse();break;
      case 2:packet.stream='two';break;
      case 3:next.cut();old?.cut();break;
      case 4:row.packets=[];break;
      case 5:stocks[1][0]=stocks[0][0];s.eq[6].id=5;break;
      case 6:stocks[0][0]=' n0 ';s.eq.push({...s.eq[0],ltp:101});break;
      case 7:stocks[0][1]+=0.00001;break;
      case 8:stocks[0][1]+=0.0000001;break;
      case 9:stocks[0][1]+=.01;break;
      case 10:s.eq=[];for(const x of stocks)x[4]=null;break;
      case 11:s.blackout={on:true};break;
      case 12:packet.made++;break;
      case 13:stocks[3][3]-=11;s.eq[3].age_s=11;break;
      case 14:next.reset();old?.reset();break;
      case 15:stocks.pop();s.eq.push({...s.eq[0],sym:'EXTRA',id:51});break;
      case 16:packet.asof='2027-02-30';s.eq[5].id=null;break;
      case 17:stocks[1][1]+=.2;stocks[9][1]-=.2;break;
      case 18:stocks[0][2]='  it ';break;
      case 19:s.published_s-=300;break;
    }
    const a=check(row,'edge',i);
    if(i===7||i===15)assert.match(a.reason,/exceeds 50 stocks or 100% weight/);
    if(i===8)assert.equal(a.facts.record.listed,50);
    if(i===10)assert.equal(a.facts.record.fresh,0);
  }
  const phases=x=>x&&({held:x.work.held,sold:x.work.sold});
  results.push({observer,reads,bytes,held,sold,edge,before:phases(old),after:phases(next)});
}
console.log(JSON.stringify(results));
