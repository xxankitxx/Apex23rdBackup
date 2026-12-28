// Test of 18_on_level.patch (goes on top of agent 8's 08_card.patch). node t18_on_level.mjs [before]   "before" = agent 8's file without my lines: the new checks must fail there.
import fs from 'node:fs'; import assert from 'node:assert/strict'; import {load,pub,OPEN} from '../08_work/rig.mjs';
const B8='D:/ApexOptions/research/ui30/doc195/08_work/fix_card/', MINE='D:/ApexOptions/research/ui30/doc195/18_work/fix/', use=process.argv[2]==='before'?B8:MINE;
let bad=0; const test=(n,f)=>{try{f();console.log('ok  ',n);}catch(e){bad++;console.log('FAIL',n,'|',String(e.message).split('\n')[0]);}};
const world=(dir,rep=true)=>{ const w=load(rep); w.ApexSwitches={...w.ApexSwitches,LEVEL_HISTORY_REPAIR:rep}; new Function('window',fs.readFileSync(dir+'insight-levels.js','utf8'))(w); return w; };
const rowOf=(w,s,side)=>w.ApexEvidence.assess({structure:w.ApexLevels(s,side,{}).structure},false,true).rows[4];
const EVEN=x=>x+' · futures · on it now · hold or break: even odds';
const walk=()=>{ const w=world(use); let t=OPEN+60; return {go:(px,side)=>{const r=rowOf(w,pub(w,t,px),side);t++;return r.face;},w,at:()=>t,skip:n=>{t+=n;}}; };
test('a put, price comes down onto 25,400: as long as the test runs the row says "even odds"',()=>{ const k=walk(); for(const p of [25420,25414,25408])assert.equal(k.go(p,'PE'),'▼ 25,400 · futures · not tested yet'); assert.equal(k.go(25402,'PE'),EVEN('▼ 25,400')); assert.equal(k.go(25401,'PE'),EVEN('▼ 25,400')); });
test('a call, price comes up onto 25,500: the same, looking up',()=>{ const k=walk(); for(const p of [25480,25488,25492])k.go(p,'CE'); assert.equal(k.go(25498,'CE'),EVEN('▲ 25,500')); });
test('a point past the level is still the same test: the row does not jump to the next level and back',()=>{ const k=walk(); for(const p of [25480,25488,25492,25498])k.go(p,'CE'); for(const p of [25501,25499,25502])assert.equal(k.go(p,'CE'),EVEN('▲ 25,500')); });
test('turned back: the record is stated again',()=>{ const k=walk(); for(const p of [25420,25410,25402,25401,25406])k.go(p,'PE'); assert.equal(k.go(25412,'PE'),'▼ 25,400 · futures · held 1 of 1 · tested just now'); });
test('went through: the next level takes the row',()=>{ const k=walk(); for(const p of [25420,25410,25402,25398,25392,25388])k.go(p,'PE'); const f=k.go(25385,'PE'); assert.ok(f.startsWith('▼ ')&&!f.includes('25,400')&&!f.includes('even'),f); });
test('stands on it for more than 90 seconds: the test is over, no more "even odds"',()=>{ const k=walk(); for(const p of [25420,25410])k.go(p,'PE'); let f; for(let i=0;i<100;i++)f=k.go(25401,'PE'); assert.doesNotMatch(f,/even odds/); assert.match(f,/held 0 of 1/); });
test('the other side being tested does not take the row: a call at support still sees the level ahead',()=>{ const k=walk(); for(const p of [25420,25410])k.go(p,'CE'); const f=k.go(25402,'CE'); assert.ok(f.startsWith('▲ '),f); assert.doesNotMatch(f,/even/); });
test('no fresh price for 15 seconds: its age comes first',()=>{ const k=walk(); for(const p of [25420,25410,25402])k.go(p,'PE'); let f; for(let i=0;i<20;i++)f=k.go(null,'PE'); assert.match(f,/price \d+ s old/); assert.doesNotMatch(f,/even/); });
test('at most twelve words, no percent, no points',()=>{ const f=EVEN('▲ 25,450'); assert.ok(f.split(/\s+/).filter(q=>q!=='·').length<=12); assert.doesNotMatch(f,/%|pts|\/100/); });
let count=0,even=0;
for(const rep of [false,true]) test('score unchanged second by second, repair '+(rep?'on':'off')+': everything but the words is the same',()=>{
  const A=world(B8,rep), M=world(use,rep); let seed=1812, p=25412, T=OPEN+30; const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  for(let i=0;i<4000;i++){ p+=Math.round((u()-.5)*50)/10; for(const side of ['CE','PE']){ const {face:f0,...a}=rowOf(A,pub(A,T,p),side), {face:f1,...b}=rowOf(M,pub(M,T,p),side); if(f1.includes('even odds'))even++; else assert.equal(f1,f0); if(i%50)assert.deepEqual([b.value,b.quality,b.points,b.reason,b.detail],[a.value,a.quality,a.points,a.reason,a.detail]); else assert.deepEqual(b,a); if(a.quality)count++; } T++; } });
console.log('scored rows compared:',count,'| rows that said even odds:',even); process.exitCode=bad?1:0; console.log(bad?bad+' failed':'all passed');
