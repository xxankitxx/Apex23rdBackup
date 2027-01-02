'use strict';
// Generated publications only. Pass a frozen source root to compare the
// two score modules with identical dependencies. With no argument use
// full validation and the model's independent raw scan as the control.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {input}=require('./premium232.cjs'),{enrich}=require('./rich258.cjs');
const root=path.resolve(__dirname,'..'),reference=process.argv[2]||root;
function build(control){
  const w={evidenceObserver:true},work={indexVisits:0,rawVisits:0,keys:0,heldFormats:0};
  for(const name of ['levels','stocks','flows','model','research']){
    const dir=control||!['flows','model'].includes(name)?reference:root;
    let src=fs.readFileSync(path.join(dir,'apex/static/insight-'+name+'.js'),'utf8');
    if(name==='flows'){
      const start=src.indexOf('function indexedRows('),end=src.indexOf('function heroRows(');
      assert.ok(start>0 && end>start);
      const count=src.slice(start,end).replaceAll('for(let i=0;i<list.length;i++){','$&work.indexVisits++;');
      src=src.slice(0,start)+count+src.slice(end);
      src=src.replace('const sign = (x, d = 1) =>', '$& {if(d===0&&window.observerInputs?.state.pos)work.heldFormats++;return')
        .replace('x.toFixed(d);','x.toFixed(d);};');
      if(control&&!process.argv[2])src=src.replace('if(observing && heroIndex){','if(false){');
    }
    if(name==='model'){
      src=src.replace('for(const row of s.heroes){','$&work.rawVisits++;')
        .replace('const contract = (s, side, k) =>','$& (work.keys++,')
        .replace('${s.w0}|${k}|${side}`;','${s.w0}|${k}|${side}`);');
    }
    new Function('window','work',src)(w,work);
  }
  if(control&&!process.argv[2]){
    const prepare=w.ApexFlows.prepare;
    w.ApexFlows.prepare=s=>{
      const evaluate=prepare(s);
      delete w.observerInputs.uniqueHeroes;
      return evaluate;
    };
  }
  const calc=w.ApexEvidence.create();
  function read(raw,i,hz){
    const {s,packet}=JSON.parse(raw);
    w.niftyBreadth=[packet];
    const frame=w.observerInputs={state:s,deferHeldText:!!s.pos&&i%hz!==0};
    const f=calc.next(s,i%2?'CE':'PE',i===62?s.heroes.at(-1).strike:null,2*i+2,'generated',!s.pos&&i%hz!==0);
    return {...f,candidates:[...f.candidates??[]],journal:calc.journal(),
      heroes:[...frame.heroes??[]],active:frame.heroActive?[...frame.heroActive]:null};
  }
  return {work,read};
}
const old=build(true),next=build(false);
let held=0,exact=0,candidates=0;
for(const hz of [2,4,5]){
  let pos=null,closed=null;
  for(let i=0;i<80;i++){
    const {s,packet}=input(i/hz,{price:100+Math.sin(i/6)});
    enrich(s,packet,i<32||(i>=56&&i<70)?8:150,i,hz);
    const first=s.heroes[0],last=s.heroes.at(-1),t=s.published_s;
    if(i===12){
      const {id,rr,key,expiry,strike}=first;
      pos={id,rr,key,expiry,strike,qty:975,entry:100.25,src:'apex_edge',t_in:t,trigger_t:t-1};
    }
    if(i===56){
      closed={...pos,t_out:t,exit_trigger_t:t-1,exit:101.25,pnl_rs:975};
      pos=null;
    }
    Object.assign(s,{champion:'conductor',pos,trades:closed?[closed]:[]});
    switch(i){
      case 4:case 18:case 36:case 73:last.id=first.id;break;
      case 5:case 19:case 37:case 74:last.key=first.key;break;
      case 6:case 20:case 38:case 75:Object.assign(last,first);break;
      case 7:case 21:case 39:case 76:s.heroes.reverse();break;
      case 9:case 23:case 40:case 62:s.atm+=250;break;
      case 25:s.pos={...pos,mark_stale:true};break;
      case 57:delete first.key;delete first.expiry;delete first.id;break;
      case 58:first.key=null;last.rr='XX';break;
      case 59:last.id=-0;first.id=0;break;
      case 60:s.heroes[2]=null;break;
      case 61:first.age_s=10;break;
      case 65:last.id=first.id;break;
      case 66:last.key=first.key;break;
      case 67:Object.assign(last,first);break;
      case 68:s.heroes.reverse();break;
      case 69:s.reconnects++;break;
    }
    const raw=JSON.stringify({s,packet}),a=old.read(raw,i,hz),b=next.read(raw,i,hz);
    assert.deepStrictEqual(b,a,'score '+hz+' Hz '+i);
    assert.equal(JSON.stringify(b),JSON.stringify(a),'ordered output '+hz+' Hz '+i);
    exact++;if(pos)held++;
    candidates+=a.candidates.length;
  }
}
for(const field of ['rawVisits','keys',...(process.argv[2]?['indexVisits','heldFormats']:[])]){
  assert.ok(next.work[field]>0&&next.work[field]<old.work[field],field);
}
console.log(JSON.stringify({exact,held,candidates,frozen:!!process.argv[2],before:old.work,after:next.work}));
