'use strict';
// Generated stock publications. With no frozen source argument the control
// reads each direction independently, so paired scale reuse is still tested.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),ref=process.argv[2];
const work=()=>({scales:0,back:0,pointWrites:0});
function load(folder,observer){
  const w={evidenceObserver:observer},counts={warm:work(),held:work(),paired:work()};
  let src=fs.readFileSync(path.join(folder,'apex/static/insight-stocks.js'),'utf8');
  const scale=/function usual\([^)]*\) \{/,back='while(top>0 && a[top].pub>until)top--;';
  assert.equal(src.split(scale).length,2);
  assert.equal(src.split(back).length,2);
  src=src.replace(scale,'$&counts.phase.scales++;')
    .replace(back,back.replace('top--;','{counts.phase.back++;top--;}'))
    .replace('points.set(x.sym,x);','{counts.phase.pointWrites++;$&}');
  new Function('window','counts',src)(w,counts);
  function start(raw,phase,independent){
    const {s,packet}=JSON.parse(raw),batch={};
    w.niftyBreadth=packet?[packet]:[];
    w.observerInputs=observer?{state:s,shareStockTables:true}:undefined;
    counts.phase=counts[phase];
    return (side,brief)=>{
      batch.brief=brief;
      const a=w.ApexStocks(s,side,independent?{brief}:batch);
      return [a,a.facts?.tradeVotes];
    };
  }
  return {counts,start,cut:w.ApexStocks.interrupt};
}
const day='2027-01-05';
function input(t,i,held){
  const eq=Array.from({length:50},(_,j)=>({sym:'S'+j,id:j,wn:2,age_s:j%3/10,
    group:[' it ','fmcg',null,'banking',''][j%5],ltp:100+j+(i*j%7)/20,chg:(j%3-1)*.1,wtag:'exact'}));
  const stocks=eq.map((q,j)=>[q.sym,q.wn,q.group,t-j%4/10,q.ltp+(j%3-1)*.05]);
  const packet={day,stream:'first',status:'Streaming',made:t,asof:day,weights_source:'dated_csv',resolved:50,stocks};
  const s={mode:'live',now:day,published_s:t,reconnects:0,eq,spot:25000,spot_range:{age:0},
    fut_ltp:25000+i%11,fut_age:0,fut_trade_age_s:0,pos:held?{rr:'PE'}:null};
  return {s,packet};
}
const results=[];
for(const observer of [false,true]){
  const before=load(ref||root,observer),after=load(root,observer);
  let reads=0,mutations=0,briefs=0,votes=0,full=0,bytes=0;
  function check(row,i,phase){
    const raw=JSON.stringify(row),a=before.start(raw,phase,!ref),b=after.start(raw,phase,false);
    for(const side of row.s.pos?['PE']:i%2?['PE','CE']:['CE','PE']){
      const brief=phase==='paired'&&(i%6===0||i%6===2&&side==='CE');
      const prior=a(side,brief),next=b(side,brief),note=[observer,i,side].join(' ');
      assert.deepStrictEqual(next,prior,note);
      const encoded=Buffer.from(JSON.stringify(next));
      assert.ok(encoded.equals(Buffer.from(JSON.stringify(prior))),note+' ordered bytes');
      bytes+=encoded.length;reads++;
      const [answer,trade]=next;
      if(brief)briefs++;
      if(answer.facts?.record.full_15m===50)full++;
      if(trade)votes+=trade.length;
      if(!observer){
        // Mutate only the new result. The next side and future publications
        // must match the untouched control including hidden page votes.
        for(const x of answer.attribution||[]){x.pro=-99;x.net=999;mutations++;}
        for(const table of answer.facts?.tables||[])for(const r of table.rows)r[0]='edited';
        if(trade?.length)trade[0][2]=999;
      }
    }
  }
  const start=1800000000;
  // Roll the minute history, seeding the three lookbacks at fractional times.
  for(let i=0;i<=40;i++){
    check(input(start+i*60,i,false),i,'warm');
    if([25,35,39].includes(i))for(const offset of [5.2,10.2,15.2,20.2])
      check(input(start+i*60+offset,i+2,false),i,'warm');
  }
  for(let i=0;i<100;i++){
    const held=i>=20&&i<45,row=input(start+2401+i/5,100+i,held);
    const {s,packet:p}=row;
    if(i%8===3)p.stocks[2][4]=null;
    if(i%9===4){p.stocks[4][4]=null;s.eq[4].age_s=11;}
    if(i%10===2)p.stocks.reverse();
    if(i===47||i===61){before.cut();after.cut();}
    if(i>=52)p.stream='second';
    if(i>=62)s.reconnects=1;
    if(i===73)p.stocks[5]=null;
    if(i===76){p.stocks[2][1]-=.25;p.stocks[5][1]+=.25;}
    if(i===92)s.published_s-=100;
    check(row,i,held?'held':'paired');
  }
  assert.ok(briefs&&full);
  assert.equal(votes>0,!observer);
  assert.equal(mutations>0,!observer);
  const select=x=>({held:x.counts.held,paired:x.counts.paired});
  const old=select(before),now=select(after);
  assert.ok(now.paired.scales>0&&now.paired.scales<old.paired.scales);
  assert.equal(now.held.scales,old.held.scales);
  for(const phase of ['held','paired']){
    assert.equal(now[phase].pointWrites,0);
    if(ref){
      assert.ok(old[phase].pointWrites>0);
      assert.ok(now[phase].back<old[phase].back);
    }
  }
  results.push({observer,reads,briefs,full,votes,mutations,bytes,old,now});
}
console.log(JSON.stringify(results));
