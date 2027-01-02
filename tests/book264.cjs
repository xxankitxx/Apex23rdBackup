'use strict';
// Generated inputs only. When supplied, the reference directory contributes
// the shared dependencies and the old versions of the three observer modules.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {input,settings}=require('./premium232.cjs'),{day}=require('./observer187.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function rig(dir){
  const w={evidenceObserver:true};
  for(const file of ['insight-levels','insight-flows','insight-research','premium-lab','sr-paper','sr-level-books']){
    const base=file.startsWith('insight-')?reference:dir;
    new Function('window',fs.readFileSync(path.join(base,'apex/static',file+'.js'),'utf8'))(w);
  }
  const lab=w.ApexPremiumLab.create(settings);
  const books=[...w.ApexPremiumLab.modes.map(m=>w.ApexSRPaper.createResearch(settings,lab.strategy(m))),
    ...['raw','weighted'].map(ranking=>w.ApexSRPaper.create({...settings,ranking})),
    ...Object.keys(w.ApexSRLevelBooks.MODES).map(mode=>w.ApexSRLevelBooks.create({...settings,mode}))];
  assert.equal(books.length,8);
  for(const b of [lab,...books])b.reset(day);
  return ({s,packet},end)=>{
    w.observerInputs={state:s};w.niftyBreadth=[packet];
    lab.advance(s,null,end);
    for(const b of books)b.observe(s,null,end);
    const out=[lab,...books].map(b=>[b.snapshot(),b.events()]);
    for(const b of [lab,...books])b.logged();
    return out;
  };
}
let n=0,sold=0;
for(const width of [8,150]){
  const a=rig(reference),b=rig(root);
  for(let i=0;i<=380;i+=2){
    const frame=input(i,{price:i<182?100:i<184?101:i<186?102:126});
    const {s}=frame;
    for(let k=1;k<width;k++)s.heroes.push({...s.heroes[0],id:2+k,strike:25000+50*k});
    if(i===190){s.reconnects=null;delete s.blackout.gaps_today;}
    if(i===192)s.voice.books.push({state:'close to a signal'});
    if(i===194)s.conductor.buys_until='14:46';
    const before=a(frame,i===380),after=b(frame,i===380);
    assert.deepEqual(after,before);
    assert.equal(JSON.stringify(after),JSON.stringify(before));
    if(i===184)assert.equal(after[1][0].pos.qty,975);
    if(i===188)assert.equal(after[1][0].closed,1);
    sold+=after[1][1].filter(x=>x.kind==='sold').length;
    n++;
  }
}
assert.equal(sold,2);
console.log({reference:!!process.argv[2],publications:n,accountChecks:n*8,sold});
