'use strict';
// 25 Dec: the forecaster's file names its day `day`; two readers asked for `date` and never got it.
//   node tests/lab_day_25dec.cjs
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const ROOT=path.join(__dirname,'..'),read=f=>fs.readFileSync(path.join(ROOT,f),'utf8').replace(/\r\n/g,'\n'),app=read('apex/static/app.js');
let n=0;const test=(name,fn)=>{n++;try{fn();}catch(e){console.error('FAIL',name,'\n',e.message);process.exitCode=1;}};

test('the forecaster writes `day` in its live message and `date` only when it has stopped',()=>{
  const live=/out = dict\(v=VERSION, ok=True, t=t, ([\s\S]*?)\n {8}#/.exec(read('apex/forecast_lab/core.py'));
  assert.ok(live,'the live message was not found');assert.match(live[1],/\bday=/);assert.doesNotMatch(live[1],/\bdate=/);
  assert.match(read('apex/forecast_lab/live.py'),/return dict\(ok=False, why=why, t=t, [^\n]*date=/);
});

test('after a reload the five-minute line comes back from the forecaster\'s record of the same day',()=>{
  const i=app.indexOf('const FUT_KEY'),j=app.indexOf('const pnlBuf'),hms=app.match(/^const hms = .*$/m)[0];
  assert.ok(i>0&&j>i);
  const page=lab=>new Function('LAB','sessionStorage',hms+'\nconst futBuf=[];'+app.slice(i,j)+'\nreturn {futBuf,refillFut};')
    ({p:lab,stale:false},{getItem:()=>null,setItem(){}});
  const now=11*3600,s={now:'2026-12-24 11:00:00',mode:'live'},hist=[...Array(40)].map((_,k)=>[-15*(39-k),25000+k]);
  const fresh=page({ok:true,day:'2026-12-24',now:'10:59:58',hist});
  fresh.refillFut(s,now);
  assert.equal(fresh.futBuf.length,20);assert.equal(fresh.futBuf.at(-1)[0],now-2);assert.ok(fresh.futBuf.every(([t])=>now-t<=300));
  const old=page({ok:true,day:'2026-12-23',now:'10:59:58',hist});old.refillFut(s,now);
  assert.equal(old.futBuf.length,0);
});
if(!process.exitCode)console.log('PASS',n,'cases (lab_day_25dec)');
