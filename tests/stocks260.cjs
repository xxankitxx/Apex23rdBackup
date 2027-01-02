'use strict';
// Generated publications only. Pass a frozen source tree as the first argument
// for exact output comparisons and before/after lookup counts.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),ref=path.resolve(process.argv[2]||root);
function load(folder){
  const w={},hits={series:0,changeSince:0,endpoint:0};
  let src=fs.readFileSync(path.join(folder,'apex/static/insight-stocks.js'),'utf8');
  for(const name of Object.keys(hits)){
    const header=new RegExp('function '+name+'\\([^)]*\\)\\s*\\{');
    assert.match(src,header);
    src=src.replace(header,'$&hits.'+name+'++;');
  }
  new Function('window','hits',src)(w,hits);
  return {w,hits};
}
const before=load(ref),after=load(root),day='2027-01-05';
let exact=0,briefCount=0,cold;
function reset(){
  for(const {w} of [before,after])w.ApexStocks.reset();
}
function read(sec,opts={}){
  const t=1800000000+sec;
  const eq=Array.from({length:50},(_,i)=>({
    sym:'S'+i,id:i,wn:2,age_s:0,group:'G'+i%5,wtag:i%2?'estimate':'exact',
    ltp:100+i+sec/100,chg:(i%5-1)*.125
  }));
  const stocks=eq.map((q,i)=>[q.sym,q.wn,q.group,t,opts.hole===i?null:100+i-sec/1000]);
  if(opts.stale!=null)eq[opts.stale].age_s=11;
  if(opts.flip)stocks.reverse();
  const packet={day,made:t,stream:'generated',status:'Streaming',asof:day,weights_source:'dated_csv',resolved:50,stocks};
  const s={mode:'live',now:day,published_s:t,reconnects:0,eq,spot:25000,spot_range:{age:0},pos:{rr:'CE'}};
  for(const {w} of [before,after])w.niftyBreadth=opts.primary?[]:[packet];
  const batch={},other={};
  let result;
  for(const brief of opts.reverse?[true,false]:[false,true]){
    batch.brief=other.brief=brief;
    for(const side of opts.reverse?['PE','CE']:['CE','PE']){
      const a=before.w.ApexStocks(s,side,other),b=after.w.ApexStocks(s,side,batch);
      const note=[sec,brief,side].join(' ');
      assert.deepStrictEqual(b,a,note);
      assert.equal(JSON.stringify(b),JSON.stringify(a),note+' field order');
      assert.deepStrictEqual(b.facts?.tradeVotes,a.facts?.tradeVotes,note+' page votes');
      exact++;
      if(brief)briefCount++;
      if(!brief && side==='CE')result=b;
    }
  }
  return result;
}
const first=read(0);
cold={before:{...before.hits},after:{...after.hits}};
assert.deepStrictEqual(cold.after,{series:0,changeSince:0,endpoint:0});
assert.equal(first.value,null);
assert.match(first.items.join('\n'),/Since close \+12\.5 bp/);
assert.match(first.items.join('\n'),/Support \(bp\).*S4/);
const one=read(60,{reverse:true});
assert.equal(one.facts.record.matched_1m,50);
assert.equal(one.facts.record.src_candle,50);
assert.equal(after.hits.endpoint,50,'no extra cash search when independent history covers every reachable window');
assert.equal(after.hits.changeSince,0);

// A separate summary can still have history behind a gap in the scored path.
for(const span of [60,300,900]){
  for(const offset of [-.25,0,10,10.25]){
    reset();
    read(.5);
    const b=read(.5+span+offset,{reverse:true});
    const summary=b.items.find(x=>x.startsWith('1m '));
    assert.equal(summary.split(' · ').includes(span/60+'m unavailable'),offset<0||offset>10);
    assert.equal(b.facts.record.matched_1m,span===60&&offset>=0&&offset<=10?50:0);
  }
}
reset();
read(0);
read(840);
const gap=read(900);
assert.equal(gap.facts.record.w_4m,0);
assert.equal(gap.facts.record.w_10m,0);
assert.match(gap.items.join('\n'),/5m unavailable · 15m -/);

// A populated window with a hole for one symbol still allows a longer cash path.
reset();
read(0);
read(600,{hole:4});
read(840);
const full=read(900,{reverse:true});
assert.equal(full.facts.record.full_15m,50);
assert.equal(full.facts.record.src_primary,1);
assert.ok(full.facts.tradeVotes);
// Tied weights use roster order on the card. The same roster can lose a
// different name, and a new order must invalidate the previous top ten.
assert.deepStrictEqual(read(960,{hole:8,stale:8}).gone,['S8']);
assert.deepStrictEqual(read(1020,{hole:9,stale:9}).gone,['S8','S9']);
assert.deepStrictEqual(read(1080,{hole:42,stale:42,flip:true}).gone,['S42']);
reset();
assert.match(read(0,{primary:true}).items.join('\n'),/Estimated weights · S1, S3/);
read(60,{primary:true});
console.log(JSON.stringify({exact,brief:briefCount,cold}));
