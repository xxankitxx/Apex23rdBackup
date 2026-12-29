'use strict';
// docs/194 (25 Dec): the day's record says why the scores were paused and keeps, for every stage of a trade, the whole
// set of readings with their times and what was missing. Constructed publications only.   node tests/evidence194.cjs
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const js=fs.readFileSync(path.join(__dirname,'observer187.cjs'),'utf8');
const {rig,pos,closed,base,day}=new Function('require','__dirname',js.slice(0,js.indexOf('let passed=0'))+';return {rig,pos,closed,base,day}')(require,__dirname);
let passed=0,failed=0;const realNow=Date.now;
function test(name,fn){
  try{fn();passed++;console.log('PASS',name);}
  catch(e){failed++;console.error('FAIL',name,e.message.slice(0,600));}
  finally{Date.now=realNow;}
}
const LIVE=n=>path.join('generated',n+'_42006.json');
const heroes=[{rr:'CE',strike:25000,key:pos.key,bid:100,ask:100.5,age_s:.2,depth_age_s:.3},{rr:'PE',strike:25000,bid:90,ask:90.5,age_s:.2}];
const forecast={ok:true,t:base-1,rows:[{strike:25000,side:'CE',tag:'exe',up:.4,down:.3}]};
const voice={t:base,now:{side:'CE',score:2},hold:null};
const flat={heroes,forecast,voice},held={...flat,pos};
const card={ok:true,held:true,ready:true,made:base+5,trade:{key:pos.key,name:pos.key,side:'CE',rr:'CE',t_in:pos.t_in,strike:25000,book:'test',open:true},desks:[{readings:[{verdict:'fewer'}]}]};
const vectors=r=>r.rows().flatMap(x=>x.vectors||[]);
const only=(r,stage)=>{const v=vectors(r).filter(x=>x.stage===stage);assert.equal(v.length,1,stage+' written '+v.length+' times');return v[0];};
function start(){const r=rig();r.stored.set(LIVE('side_watch'),JSON.stringify({ok:true,day,made:base-60,t:'09:59',calls:'clear',puts:'away'}));return r;}

test('a paused row names its cause; 24 Dec: 7,143 rows had none',()=>{
  const r=start();let seq=0;
  r.send(seq+=2,0,flat);
  r.send(seq+=2,1,{...flat,health:{lag_s:-6.2}});
  r.send(seq+=2,2,{...flat,health:{lag_s:-6.3}});
  r.send(seq+=2,3,{...flat,feed:'DOWN',health:{lag_s:9}});
  r.send(seq+=2,4,flat);
  const x=r.rows();r.stop();
  assert.equal(x[0].halted,false);assert.equal(x[0].pause,undefined);
  assert.equal(x[1].halted,true);assert.equal(x[1].guard,undefined);
  assert.equal(x[1].pause,'Feed delay outside range');
  assert.deepEqual(x[1].input.causes,['Feed delay outside range']);assert.equal(x[1].input.delay,-6.2);
  assert.deepEqual([x[1].input.broke.why,x[1].input.broke.cause],['paused','Feed delay outside range']);
  assert.equal(x[2].pause,'Feed delay outside range');assert.equal(x[2].input,undefined,'nothing changed: the ages are not repeated');
  assert.equal(x[3].pause,'Feed interrupted');
  assert.deepEqual(x[3].input.causes,['Feed interrupted','Feed delay outside range'],'the hidden second cause is kept');
  assert.equal(x[4].pause,undefined);assert.ok(x[4].input,'the recovery is a change too');
});
test('what broke the stream is in words: a silence, a reconnect',()=>{
  const r=start();
  r.send(2,0,flat);r.send(4,1,flat);r.send(6,9,flat);r.send(8,10,{...flat,reconnects:1});
  const x=r.rows();r.stop();
  assert.deepEqual([x[2].input.broke.why,x[2].input.broke.cause],['gap','nothing arrived for 8 s']);
  assert.deepEqual([x[3].input.broke.why,x[3].input.broke.cause],['stream','0 reconnects, 0 gaps became 1 reconnects, 0 gaps']);
});
test('every stage is kept with its readings, their times and the reason for each blank',()=>{
  const r=start();let seq=0;
  for(const t of [1,1.5,2,2.5])r.send(seq+=2,t,flat);
  r.send(seq+=2,3.05,flat);                                                // after the signal at 3.0, before the fill at 3.1
  r.send(seq+=2,3.2,held);r.send(seq+=2,4.2,held);
  r.stored.set(LIVE('trade_card'),JSON.stringify(card));
  r.send(seq+=2,5.2,held);r.send(seq+=2,6.2,held);r.send(seq+=2,6.9,held);
  r.send(seq+=2,7.3,{...flat,trades:[closed]});r.send(seq+=2,8.3,{...flat,trades:[closed]});
  const b=only(r,'before'),s=only(r,'signal'),f=only(r,'fill'),z=only(r,'sale'),late=only(r,'late');
  r.stop();
  assert.deepEqual([b.at-base,s.at-base,f.at-base,z.at-base].map(v=>+v.toFixed(2)),[2.5,3.05,3.2,6.9]);
  assert.deepEqual([b.holding,s.holding,f.holding,z.holding],[false,false,true,true]);
  assert.deepEqual([b.call.of,f.call.of,f.call.version],[6,9,5]);
  assert.ok(b.delivered<=pos.trigger_t);assert.equal(b.event,pos.trigger_t);
  assert.equal(b.readings.forecast.v,.4);assert.equal(b.readings.forecast.age,3.5);assert.deepEqual(b.readings.forecast.from.rows,[[25000,'exe',.4,.3]]);
  assert.equal(b.readings.sidewatch.v,1);assert.equal(b.readings.sidewatch.at,base-60);
  assert.equal(b.readings.lab.v,null);assert.equal(b.readings.lab.why,'no file');
  assert.equal(f.readings.desks.v,null);assert.equal(f.readings.desks.why,'no file');
  assert.equal(b.six.rows.length,6);assert.ok(b.six.rows.every(x=>x[3]!==null||x[4]),'an empty row says why');
  assert.equal(b.quote.bid,100);assert.equal(b.ages.chain,null);
  // the trade card came 2 s later: a record of its own, and the hole at the fill stays a hole
  assert.equal(late.reading,'desks');assert.equal(late.after,2.1);assert.equal(late.v,.333);
  assert.equal(z.reason,null);assert.equal(z.event,closed.t_out);
});
test('nothing seen before the signal: missing, and no later reading in its place',()=>{
  const r=start();
  r.send(2,3.6,held);r.send(4,4.6,held);
  const b=only(r,'before'),s=only(r,'signal'),f=only(r,'fill');r.stop();
  for(const x of [b,s]){assert.equal(x.missing,true);assert.equal(x.readings,undefined);assert.equal(x.call,undefined);assert.match(x.why,/started after the signal/);}
  assert.ok(f.readings);
});
test('paused at the signal, or the reading delivered only after it: not passed off as "before"',()=>{
  const r=start();
  r.send(2,1.5,flat);r.send(4,2.6,{...flat,health:{lag_s:-7}});r.send(6,3.2,held);
  const b=only(r,'before');r.stop();
  assert.equal(b.missing,true);assert.equal(b.why,'scores were paused: Feed delay outside range');
  const q=start();
  q.send(2,1.5,flat);q.send(4,2.9,flat,3.4);q.send(6,3.5,held);
  const c=only(q,'before');q.stop();
  assert.equal(+(c.at-base).toFixed(2),1.5,'2.9 was delivered at 3.4, after the signal');
});
test('a first reading more than 2 s after the fill is "first", and the fill says it was missed',()=>{
  const r=start();
  r.send(2,2.5,flat);r.send(4,3.2,{...held,health:{lag_s:-9}});r.send(6,6.3,held);
  const f=only(r,'fill'),x=only(r,'first');r.stop();
  assert.equal(f.missing,true);assert.match(f.why,/3\.2 s after the fill/);assert.ok(x.readings);assert.equal(x.age,3.2);
});
test('a failed append keeps the stage for the next row; it is written once',()=>{
  const r=start();
  r.send(2,2.5,flat);
  const good=Object.getOwnPropertyDescriptor(r,'logs');let fail=true,text=r.logs;
  Object.defineProperty(r,'logs',{configurable:true,get:()=>text,set:v=>{if(fail)throw Error('disk');text=v;}});
  r.send(4,3.2,held);assert.equal(vectors(r).length,0);
  fail=false;r.send(6,4.2,held);r.send(8,5.2,held);
  assert.ok(only(r,'before').readings);assert.ok(only(r,'fill').readings);assert.equal(only(r,'fill').at,base+3.2);
  void good;r.stop();
});
test('the recorder cannot stop the row, the snapshot or the page data',()=>{
  const r=start();r.send(2,0,flat);
  const E=global.window.ApexEvidence,was=E.callTotal;E.callTotal=()=>{throw Error('broken');};
  r.send(4,1,flat);r.send(6,3.2,held);
  E.callTotal=was;
  assert.equal(r.rows().length,3);assert.equal(r.read().at,base+3.2);assert.equal(r.read().health.failures,0);
  assert.equal(r.read().vectors,undefined);
  r.stop();
});
test('every publication carries the call it was made of',()=>{
  const r=start();r.send(2,0,flat);r.send(4,3.2,held);const x=r.rows();r.stop();
  assert.equal(x[0].call[0],5);assert.equal(x[0].call[3],6);assert.equal(x[1].call[3],9);assert.equal(x[1].call.length,4+11);assert.equal(x[0].call.length,4+6);
});
test('every row names the version and the switches that made it, paused rows too; a turned switch is written, and the vectors repeat both',()=>{
  const r=start();r.send(2,0,flat);r.send(4,1,{...flat,feed:'DOWN'});
  const sw=[...global.window.ApexEvidence.turned()];
  r.send(6,3.2,held);const x=r.rows(),f=only(r,'fill'),snap=r.read();r.stop();
  for(const row of x)assert.deepEqual(row.rules,{v:5,sw});
  assert.deepEqual([f.call.version,f.call.sw],[5,sw]);
  assert.equal(f.call.total,snap.journal.stages[0][1].fill.call.total,'the vector and the stage carry one total');
  // run on a copy of the page with the switches turned, `sw` names all of them (B1 ran it both ways)
});
console.log({passed,failed});process.exitCode=failed?1:0;
