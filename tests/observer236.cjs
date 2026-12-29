'use strict';
// Standalone generated fixtures. Never import the running app or read market files.
const assert = require('node:assert/strict');
const {encoder, overlap} = require('../apex/session_evidence.cjs');
{
  const t={peak:11,from:10,until:20,gcMs:0};
  const event=(startTime,duration)=>({startTime,duration});
  overlap(t,[event(1,3),event(9,3),event(10,1),event(11,3),event(16,1)]);
  assert.equal(t.gcMs,5);
  overlap(t,[event(16,1),event(19,9),event(23,1)]);
  assert.equal(t.gcMs,6);
  const idle={peak:0,from:0,until:20,gcMs:0};
  overlap(idle,[event(1,2)]);
  assert.equal(idle.gcMs,0);
  console.log('PASS observed GC time is clipped, distinct and limited to a measured peak');
}
{
  const enc=encoder();
  const head=Object.create({inherited:23});
  Object.defineProperty(head,'__proto__',{value:{ok:true},enumerable:true});
  head.constructor={};head['₹\\\"']=false;head.missing=undefined;
  head.first=null;head.zero=0;
  const facts={tick:1},row={facts};
  head.held={rows:[row,row]};
  const same=x=>assert.equal(enc(x).toString(),JSON.stringify(x));
  same(head);
  const bad={held:head.held,bad:1n};
  assert.throws(()=>enc(bad),TypeError);
  facts.tick=2;
  same(head);
  for(let i=0;i<300;i++) head['name'+i]=i;
  same(head);same({held:head.held});
  console.log('PASS cached keys, own fields, failed encoding, changed facts and bounded schema');
}
