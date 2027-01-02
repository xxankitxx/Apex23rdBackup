'use strict';
// Synthetic only. Optional argument is a copy of Doc 239's apex/static.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function load(root){
  const w={evidenceObserver:true},counts={};
  for(const name of ['flows','research','model']){
    let code=fs.readFileSync(path.join(root,'insight-'+name+'.js'),'utf8');
    if(name==='research')for(const fn of ['required','heldBasis','minutesLeft','heldQuote']){
      const re=new RegExp('function '+fn+'\\([^)]*\\)\\{');
      assert.ok(re.test(code));
      counts[fn]=0;
      code=code.replace(re,'$&counts.'+fn+'++;');
    }
    if(name==='model')code=code.replace('function callMark(s,a) {','window.mark=callMark;function callMark(s,a) {');
    new Function('window','counts',code)(w,counts);
  }
  w.ApexLevels={cross:()=>null,source:s=>({a:s.source,b:null,route:'independent'})};
  return {counts,calc:w.ApexResearch.create(),w};
}
const current=load(path.join(__dirname,'../apex/static')),old=process.argv[2]&&load(path.resolve(process.argv[2]));
const expiry='2027-01-05',base=Date.parse('2026-12-30T10:00:00+05:30')/1000;
function input(i){
  const t=base+i,kind=i%10,rr=i%20<10?'CE':'PE',strike=25000,key='NIFTY|OPT|'+expiry+'|25000|'+rr;
  const pos={id:2,rr,strike,key,qty:975,t_in:t-3,trigger_t:t-4,entry:100,src:'apex_edge'};
  if(kind===2||kind===3||kind===4)Object.assign(pos,{true_fill:true,fill_entry:100.9,buy_fee:kind===3?null:86.15,fill_in:kind===4?'ltp':'sweep'});
  const bid=101+(i%5)*.25,q=kind===1?65:2000;
  const h={id:2,rr,strike,bid,ask:bid+.25,bqty:q,aqty:2000,age_s:.1,depth_age_s:.1,depth_bid:bid,depth_bqty:q,
    delta:rr==='CE'?.55:-.55,gamma:.001,theta:-.2,iv:kind===5?1:16,vega:4};
  const d={stamp:t-.1,received:t-.1,bids:[[bid,q,8],[bid-1,2000,4]],asks:[[bid+.25,2000,3]],volume:10000+i*100};
  const s={pos,mode:'live',now:new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' '),
    published_s:t,w0:expiry,atm:strike,lot_size:65,slice_limit:1755,health:{lag_s:.1},feed:'LIVE',phase:'CTS',
    heroes:[h],fut_ltp:25000,fut_age:.1,fut_trade_age_s:.1,greek_age_s:kind===6?10:.2,
    source:{expiry,made:t-.05,context:{depth:{['25000|'+rr]:d}}}};
  if(kind===7)s.heroes.push({...h});
  if(kind===8)pos.mark_stale=true;
  if(kind===9)s.fo_close='09:55';
  const a={at:t,side:rr,strike,qty:975,essential:true,net:12,coverage:95,score:10,grade:'Mixed',
    rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10}))};
  return [s,{current:a,reviews:[]}];
}
const counts=[];
for(let i=0;i<100;i++){
  const args=input(i);
  for(const x of [old,current])if(x)for(const k in x.counts)x.counts[k]=0;
  const a=current.calc.sample(...args);
  if(old)assert.deepEqual(a,old.calc.sample(...args),'differing sample '+i);
  if(i%10<2){
    const candidate=a.rows[0].needs,cost=a.cost[0].needs;
    assert.ok(candidate&&cost);
    assert.notEqual(candidate[0],cost[0]);
    if(i%10===0)assert.deepEqual(candidate,cost);
    else assert.notDeepEqual(candidate,cost);
    // At most one solve per budget and cost ladder. Since 2 Jan the observer solves them without this function.
    assert.ok(current.counts.required<=(i%10===0?6:12));
    assert.equal(current.counts.heldQuote,1);
    assert.equal(current.counts.heldBasis,1);
    assert.equal(current.counts.minutesLeft,1);
    if(i<2)counts.push({sweep:!!i,before:old&&{...old.counts},after:{...current.counts}});
  }
}
// Round-trip the eleven signed readings on both sides of a held call.
for(let i=0;i<1200;i++){
  const [s,f]=input(i);
  s.pos.win_chance={p_show:(i%1000)/10};
  f.current.net=(i-600)/6;
  if(i%3===0)s.pos=null;
  const mark=current.w.mark(s,f.current);
  assert.ok(mark);
  const total=current.w.ApexEvidence.callTotal(s,f.current,null);
  assert.equal(mark.total,total.total==null?null:Number(total.total.toFixed(1)));
  if(old)assert.deepEqual(mark,old.w.mark(s,f.current));
}
console.log('PASS 100 held samples, 1200 call marks',JSON.stringify(counts));
