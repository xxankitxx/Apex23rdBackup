'use strict';
// docs/195 section 5.2: a lasting place for the held option among the eight option charts, inside the same 15 points, behind the switch
// HELD_KEEPS_PLACE (off = as before).   node tests/held_place_195.cjs     (SRC = another static folder · OLD = the folder before the change)
const fs=require('node:fs'),path=require('node:path'),A=require('node:assert/strict');
const dir=process.env.SRC||path.join(__dirname,'../apex/static'), old=process.env.OLD, pair=fs.readFileSync(path.join(__dirname,'held_pair_195.cjs'),'utf8');
const {load,go,walk,T,POS}=new Function('require','__dirname','process',pair.slice(0,pair.indexOf("// 25500 PUT comes down"))+pair.slice(pair.indexOf('// a long random walk'),pair.indexOf("test('the picture charts"))+
  ';return {load,go,walk,T,POS};')(require,__dirname,process);
let bad=0,n=0;const test=(s,f)=>{n++;try{f();console.log('ok  ',s);}catch(e){bad++;console.log('FAIL',s,'·',String(e.message).split('\n').slice(0,6).join(' | '));}};
const ON={HELD_KEEPS_PLACE:true}, P=[104,104,102,100.1,100,100.1,101.5,104], close=(a,b)=>A.ok(Math.abs(a-b)<.02,a+' '+b);
const scored=r=>+/^(\d)\/8/.exec(r.scope)[1], points=r=>.15*(r.value??0)*(r.quality||0);
// only the held put is tested: it held at 100. The market then stands `atm`; all eight charts trade.
function held(w,atm,sec=9){
  const all=(a,x)=>{const px={};for(const n of [0,1,2,-1]){px[(a-50*n)+'|CE']=77;px[(a+50*n)+'|PE']=77;}return {...px,...x};};
  P.forEach((p,i)=>go(w,T+i,{px:{'25500|PE':p}}));let r;for(let i=8;i<8+sec;i++)r=go(w,T+i,{atm,px:all(atm,{'25500|PE':104})});return r;
}
test('off: a put three strikes in the money is shown and not counted, as before',()=>{
  const r=held(load(dir),25350);A.equal(scored(r),8);A.equal(r.quality,0);A.equal(r.reactions['25500|PE'].support.level,100);A.equal(r.reactions['25300|PE'].price,77);
});
test('on: it is one of the eight, in the place of the put farthest from it; still eight, still the same share',()=>{
  const r=held(load(dir,ON),25350),inside=held(load(dir),25500);A.equal(scored(r),8);A.equal(r.reactions['25300|PE'],undefined);A.ok(r.reactions['25350|PE']&&r.reactions['25400|PE']&&r.reactions['25450|PE']);
  A.ok(r.quality>0);close(r.quality,inside.quality);close(points(r),points(inside));A.ok(points(r)<=.375);A.equal(r.facts.tables.at(-1).rows.some(x=>/unscored/.test(x[0])),false);
});
test('on: two strikes out of the money it takes the place of the put deepest in the money',()=>{
  const r=held(load(dir,ON),25600);A.equal(scored(r),8);A.equal(r.reactions['25700|PE'],undefined);A.ok(r.quality>0);
});
test('on: a held option of the group, another expiry or no trade changes nothing',()=>{
  const same=x=>{const a=[],b=[];for(const [w,o] of [[load(dir),a],[load(dir,ON),b]]){P.forEach((p,i)=>o.push(go(w,T+i,{px:{'25500|PE':p,'25350|PE':60},...x})));for(let i=8;i<30;i++)o.push(go(w,T+i,{px:{'25500|PE':104+i%4,'25350|PE':60},...x}));}A.deepEqual(a,b);};
  same({});same({atm:25350,pos:null});same({atm:25350,pos:{...POS,expiry:'2027-01-05'}});
});
test('on, over a long walk: never more than eight, never above the 40 parts of the options, and the held chart counts once',()=>{
  let moved=0;walk(load(dir,ON),2400,(r,i,atm,pos)=>{if(!r.reactions)return;A.ok(scored(r)<=8);A.ok(r.quality<=1);
    const k=pos&&pos.strike+'|'+pos.rr,g=pos&&(pos.rr==='CE'?atm-pos.strike:pos.strike-atm)/50,charts=Object.keys(r.reactions).filter(x=>x!=='FUT');A.ok(charts.length<=8,charts.join());
    if(pos&&(g>2||g<-1)&&r.reactions[k]){moved++;A.ok(!/unscored/.test(JSON.stringify(r.facts.tables)));}});A.ok(moved>200,'seconds outside '+moved);
});
test('the switch stands in the list, off, and an untouched list names nothing as turned',()=>{
  const w={ApexSwitches:{}};new Function('window',fs.readFileSync(path.join(dir,'insight-model.js'),'utf8'))(w);A.equal(w.ApexSwitches.HELD_KEEPS_PLACE,false);A.deepEqual(w.ApexEvidence.turned(),[]);
});
if(old)test('OLD: with the switch off every result over the walk is the one of before',()=>{
  const a=[],b=[];walk(load(old),2400,r=>a.push(r));walk(load(dir),2400,r=>b.push(r));a.forEach((r,i)=>{const {facts,...rest}=b[i],{pair:_,...f}=facts||{};A.deepEqual({...rest,...(facts?{facts:f}:{})},r,'second '+i);});
});
console.log(n-bad+' of '+n+' passed');process.exit(bad?1:0);
