'use strict';
// Synthetic publications only. Run node --expose-gc tests/held239.cjs [Doc238 directory]
// to inspect the reachability of decoded trades while the observer is still alive.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
const assert=require('node:assert/strict'),latest=require('./observer187.cjs'),{base,day}=latest;
const prior=process.argv[2]&&require(path.resolve(process.argv[2],'tests/observer187.cjs'));
const {input}=require('./premium232.cjs');
const fill={id:2,src:'apex_edge',key:'NIFTY|OPT|'+day+'|25000|CE',rr:'CE',strike:25000,
  expiry:day,qty:975,entry:100.25,t_in:base+.8,trigger_t:base+.5};
const sale={...fill,t_out:base+11.2,exit_trigger_t:base+11.1,exit:109,pnl_rs:8531.25,reason:'test exit'};

// Count calls inside otherwise unchanged functions. Weak references must refer
// to the decoded trade objects, never to the test inputs passed to rig.send.
function instrument(api){
  const read=fs.readFileSync,compile=Module.prototype._compile;
  const probe=global.__held239={calls:0,matches:0,reviews:0,paragraphs:0,refs:[]};
  function watch(text,entry,code){
    assert.ok(text.includes(entry),'update probe for '+entry);
    return text.replace(entry,entry+code);
  }
  Module.prototype._compile=function(src,file,...args){
    if(path.basename(file)==='insight-model.js'){
      src=watch(src,'function callTotal(s,a,x) {','global.__held239.calls++;');
      src=watch(src,'function describe(a) {','global.__held239.paragraphs++;');
      src=watch(src,'function matchesFill(s,p) {','global.__held239.matches++;');
    }
    return compile.call(this,src,file,...args);
  };
  fs.readFileSync=function(file,...args){
    const src=read.call(this,file,...args);
    if(typeof src!=='string'||typeof file!=='string'||path.basename(file)!=='session_evidence.cjs')return src;
    return watch(src,'function note(s,f,x,sequence,received,recovery){',
      'if(s.pos){global.__held239.reviews+=f.reviews.length;for(const t of s.trades)global.__held239.refs.push(new WeakRef(t));}');
  };
  try{return {r:api.rig(),probe};}
  finally{Module.prototype._compile=compile;fs.readFileSync=read;}
}

async function inspect(api,n,delayed){
  const {r,probe}=instrument(api),snapshots=[];
  const closed=Array.from({length:n},(_,i)=>({...sale,trigger_t:base-33-i*3,t_in:base-32-i*3,
    t_out:base-31-i*3,exit_trigger_t:base-31.1-i*3}));
  let seq=0;
  function send(t,pos,trades,age=.1){
    const {s,packet}=input(t,{price:100+t,age});
    Object.assign(s,{champion:'conductor',pos,trades});
    r.pipe.emit('line','anchors\t'+JSON.stringify(packet));
    r.send(seq+=2,t,s);
    assert.equal(r.read().health.failures,0);
    snapshots.push(r.stored.get(r.snap));
    return s;
  }
  try{
    send(0,null,[]);send(.5,null,[]);
    probe.calls=probe.matches=probe.paragraphs=0;
    let state;
    for(let i=0;i<41;i++)state=send(1+i*.25,fill,closed,delayed&&i===40?20:.1);
    const {reviews,calls,matches,paragraphs,refs}=probe;
    assert.equal(refs.length,41*n);
    assert.ok(calls>0&&matches>0);
    // The public UI journal must still show the open trade and all 25 predecessors.
    const all=global.window.ApexEvidence.create().review(state);
    assert.equal(all.length,n+1);
    assert.equal(all[0].held,true);
    assert.deepEqual(all.map(v=>v.trade),[fill,...closed]);
    let retained=null;
    if(global.gc&&refs.length){
      await new Promise(done=>setImmediate(done));
      global.gc();
      retained=refs.filter(w=>w.deref()!==undefined).length;
      if(api===latest)assert.equal(retained,0,'held evidence pinned closed trades');
    }
    if(delayed)send(11.25,null,closed);
    send(delayed?12.25:11.25,null,[sale,...closed]);
    send(13.25,null,[sale,...closed]);
    const vectors=r.rows().flatMap(row=>row.vectors??[]);
    for(const stage of ['signal','fill','sale'])assert.ok(vectors.some(v=>v.stage===stage),'missing '+stage);
    if(!delayed){
      assert.equal(vectors.find(v=>v.stage==='fill').quote.bid,101);
      assert.equal(vectors.find(v=>v.stage==='sale').quote.bid,111);
    }
    return {stats:{reviews,calls,matches,paragraphs,retained},snapshots,
      log:r.logs.replace(/"scoreBuild":"[0-9a-f]{24}"/g,'"scoreBuild":"checked separately"')};
  }finally{r.stop();delete global.__held239;}
}
(async()=>{
  for(const [n,delayed] of [[0,false],[25,false],[25,true]]){
    const {stats,snapshots,log}=await inspect(latest,n,delayed);
    assert.equal(stats.reviews,41,'one review per held state');
    let before;
    if(prior){
      const old=await inspect(prior,n,delayed);
      assert.ok(old.log===log,'journal drift');
      assert.equal(old.snapshots.length,snapshots.length);
      snapshots.forEach((s,i)=>assert.ok(s===old.snapshots[i],'snapshot drift at '+i));
      before=old.stats;
      assert.equal(before.reviews,41*(n+1));
      assert.ok(stats.calls<before.calls,'repeated held calls');
      assert.ok(stats.paragraphs<before.paragraphs,'discarded held paragraphs');
      if(n)assert.ok(stats.matches<before.matches,'repeated history validation');
    }
    console.log('PASS',JSON.stringify({closed:n,delayed,snapshots:snapshots.length,before,after:stats}));
  }
})().catch(e=>{console.error(e);process.exitCode=1;});
