'use strict';
// Only generated publications and an in-memory browser ledger. Optional
// first argument points at a frozen, pre-edit copy of apex/static.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),ref=process.argv[2]&&path.resolve(process.argv[2]);
const source=(dir,file)=>fs.readFileSync(path.join(dir,'apex/static',file+'.js'),'utf8');
function reader(dir){
  const w={evidenceObserver:true,ApexLevels:{cross:()=>null}};
  new Function('window',source(root,'insight-flows'))(w);
  const count={means:0,checks:0};
  let src=source(dir,'insight-research');
  for(const [fn,key] of [['total(a,i)','means'],['pauseCauses(s,a)','checks']]){
    const line='function '+fn+'{';
    assert.equal(src.split(line).length,2);
    src=src.replace(line,line+'count.'+key+'++;');
  }
  new Function('window','count',src)(w,count);
  let history=w.ApexResearch.create(),last;
  return {count,run(i,s,packet,f){
    const restore=i===405?JSON.parse(JSON.stringify(last)):null;
    if(restore)history=w.ApexResearch.create();
    w.observerInputs={state:s};
    if(s.pos)w.ApexResearch.pauseCauses(s,f.current);
    return last=history.sample(s,f,packet,restore);
  }};
}
const after=reader(root),before=ref&&reader(ref);
let held=0,peaks=0,comparisons=0,pauses=0,writerRows=0;
const samples=460;
for(let i=0;i<samples;i++){
  const {s,packet}=input(i/4);
  enrich(s,packet,150,i,4);
  const t=s.published_s,c=packet.anchors.context;
  c.oiClock='field';
  c.oi={[s.w0]:Object.fromEntries(Object.keys(c.depth).map((k,j)=>[k,[1e5+(j%2?-i:i),t-.1]]))};
  const active=i>=13&&i<322||i>=350&&i<440;
  const h=s.heroes[i>=350?1:0],entered=t-(i-(i>=350?350:13))/4;
  if(active){
    held++;
    s.pos={strike:h.strike,rr:h.rr,key:h.key,id:h.id,qty:975,entry:99,t_in:entered,
      trigger_t:entered-.25,fill_entry:100,buy_fee:41.75,fill_in:'sweep',true_fill:true};
    if(i%17===0)s.pos.true_fill=false;
    if(i%23===0)delete s.pos.buy_fee;
    if(i%29===0)s.pos.fill_in='ltp';
    if(i%31===0)h.bqty=65;
    if(i%37===0)delete c.depth[h.strike+'|'+h.rr];
  }
  if(i===333||i===418)s.health.lag_s=7;
  const reading=h=>({at:t,strike:h.strike,side:h.rr,qty:975,net:21,coverage:95,
    essential:true,pending:false,score:15,grade:'Well supported',
    rows:[15,20,30,12,15,8].map(budget=>({quality:1,budget,value:10,points:1,
      reactions:{FUT:{resistance:{distance:100},support:{distance:100}}}}))});
  const f={current:reading(h),reviews:[{held:active,entry:{factors:[1,2]}}],
    candidates:new Map(s.heroes.slice(0,10).map(q=>[q.key,reading(q)]))};
  const out=after.run(i,s,packet,f);
  if(out.peak)peaks++;
  if(out.comparison)comparisons++;
  if(out.paused)pauses++;
  writerRows+=out.writersSeen||0;
  if(before){
    const expected=before.run(i,s,packet,f);
    assert.deepStrictEqual(out,expected,'sample '+i);
    assert.equal(JSON.stringify(out),JSON.stringify(expected),'ordered sample '+i);
  }
}
assert.ok(peaks&&comparisons&&writerRows&&pauses===2);
if(before){
  assert.equal(before.count.checks-after.count.checks,held);
  assert.ok(before.count.means>after.count.means);
}
function ledger(dir,deny){
  const src=source(dir,'insights'),start=src.indexOf('const recordKey='),end=src.indexOf('  // The six-row score in the fold');
  assert.ok(start>0&&end>start);
  const trades=Object.fromEntries(Array.from({length:500},(_,i)=>['r'+i,
    {d:'2027-01-04',v:i%3?2:1,w:i%2,b:['take','cheaper','away'][i%3],m:i%2?100:-50}]));
  let saved=JSON.stringify({v:1,trades}),scans=0;
  const store={getItem:()=>saved,setItem:(key,value)=>{if(deny)throw Error('private');saved=value;}};
  const frame={},obj=Object.create(Object);
  obj.values=rows=>{scans++;return Object.values(rows);};
  const render=new Function('model','callCfg','localStorage','frame','Object',
    src.slice(start,end)+';return recordLine;')({callRecord:x=>x,CALL:{version:2}},{version:2},store,frame,obj);
  const lines=[];
  for(let i=0;i<80;i++){
    const trade={id:'entry',won:i>=34,b:'take',money:i>=34?120:-13};
    frame.reviews=i<10?{rows:[],missing:[trade]}:i<20?{rows:[],late:[trade]}:{rows:[trade]};
    lines.push(render({mode:'live',now:(i<65?'2027-01-05':'2027-01-06')+' 10:00:00'}));
  }
  assert.equal(new Set(lines).size,5);
  return {lines,saved,scans};
}
const scans=[];
for(const deny of [false,true]){
  const next=ledger(root,deny),old=ref&&ledger(ref,deny);
  if(old){
    assert.deepStrictEqual(next.lines,old.lines);
    assert.equal(next.saved,old.saved);
    assert.ok(next.scans<old.scans);
  }
  scans.push({deny,before:old?.scans,after:next.scans});
}
console.log(JSON.stringify({samples,held,peaks,comparisons,pauses,writerRows,before:before?.count,after:after.count,scans}));
