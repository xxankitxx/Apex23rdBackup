// Test of 08_card.patch on the copies in fix_card/. The card lines are taken from the page's own text and run as they stand. node t5_card.mjs
import fs from 'node:fs'; import assert from 'node:assert/strict'; import {load,pub,OPEN} from './rig.mjs';
const NOW='D:/ApexOptions/apex/static/', FIX='D:/ApexOptions/research/ui30/doc195/08_work/fix_card/', read=p=>fs.readFileSync(p,'utf8');
let bad=0; const test=(n,f)=>{try{f();console.log('ok  ',n);}catch(e){bad++;console.log('FAIL',n,'|',String(e.message).split('\n')[0]);}};
// one card, drawn by the loop of insights.js itself (from "cards.forEach" to its end)
export function drawer(dir){ const s=read(dir+'insights.js'), a=s.indexOf('    cards.forEach((c,i)=>{'), b=s.indexOf('\n    });\n',a)+9; assert(a>0&&b>a);
  return (r,model)=>{ const n={}, el=k=>n[k]??={textContent:'',className:''}, c={open:false,querySelector:q=>q==='.ins-fig'?null:el(q)};
    new Function('cards','a','text','sig','tone','number','awaiting','figure','set','detail',s.slice(a,b))([c],{rows:[r]},(t,x)=>{t.textContent=x;},model.sig,v=>v>0?'plus':v<0?'minus':'quiet',
      x=>Number.isFinite(x)?Number(x.toFixed(1)):'—',()=>'waiting text',()=>'',()=>{},()=>{});
    return {b:n.b.textContent,tone:n.b.className,small:n.small.textContent}; }; }
const old=drawer(NOW), neu=drawer(FIX);
const world=(dir,rep=true)=>{ const w=load(rep); w.ApexSwitches={...w.ApexSwitches,LEVEL_HISTORY_REPAIR:rep}; new Function('window',read(dir+'insight-levels.js'))(w); return w; };
const rowOf=(w,s,side)=>w.ApexEvidence.assess({structure:w.ApexLevels(s,side,{}).structure},false,true).rows[4];
const expected=(dir,r,sig)=>{ const s=read(dir+'dashboard-health.js'), m=s.match(/label:r\.label,value:(.*),\n/); assert(m); return new Function('r','sig','return '+m[1])(r,sig); };
const w=world(FIX); let t=OPEN+60; const go=(px,side='CE')=>{const r=rowOf(w,pub(w,t,px),side);t++;return r;}, say=r=>neu(r,w.ApexEvidence);
const is=(r,b,small)=>{const x=say(r);assert.equal(x.b,b);assert.equal(x.small,small);assert.equal(x.tone,'ins-quiet');assert.doesNotMatch(x.b+x.small,/pts|covered|[+−]/);};
test('nothing tested yet: the level and the words, no number that looks like a score',()=>{ go(25420); is(go(25420,'PE'),'▼ 25,400','futures · not tested yet'); });
test('a call looks up to the next round number; with no level above it says so',()=>{ is(go(25420,'CE'),'▲ 25,500','futures · not tested yet'); const v=world(FIX); is(rowOf(v,pub(v,OPEN+60,25500),'CE'),'▲ none','no level in view'); });
test('one hold: "held 1 of 1 · tested just now"',()=>{ for(const p of [25412,25405,25401,25401,25408,25414])go(p); is(go(25420,'PE'),'▼ 25,400','futures · held 1 of 1 · tested just now'); });
test('five minutes later the age is stated, the count is the same',()=>{ let r; for(let i=0;i<301;i++)r=go(25420,'PE'); is(r,'▼ 25,400','futures · held 1 of 1 · tested 5 min ago'); });
test('a break is counted: held 1 of 2',()=>{ for(const p of [25412,25405,25401,25398,25393,25390,25395,25402,25410])go(p); is(go(25420,'PE'),'▼ 25,400','futures · held 1 of 2 · tested just now'); });
test('the ruler: solid when it has held, "failed" when it was tested and did not, "untested" only when nothing happened',()=>{ const fig=dir=>{const s=read(dir+'insights.js'),a=s.indexOf('  function figure(r) {'),b=s.indexOf('\n  }\n',a)+5;return new Function('esc','return '+s.slice(a,b))(x=>String(x));};
  const r={id:'structure',facts:{ruler:{price:25420,line:'x',above:{at:25500,away:80,tested:false,held:0,failed:0},below:{at:25400,away:20,tested:false,held:0,failed:2}}}}, x=fig(FIX)(r), o=fig(NOW)(r);
  assert.match(x,/25500 · 80 away · untested/); assert.match(x,/25400 · 20 away · failed/); assert.match(o,/25400 · 20 away · untested/); r.facts.ruler.below.tested=true; assert.match(fig(FIX)(r),/class="on"\/><text[^>]*>25400 · 20 away<\/text>/); });
test('a call looks up, a put looks down, on the same second',()=>{ const s=pub(w,t++,25420); assert.match(say(rowOf(w,s,'CE')).b,/^▲ /); assert.match(say(rowOf(w,s,'PE')).b,/^▼ /); });
test('at most twelve words on the card',()=>{ const x=say(go(25420,'PE')); assert.ok((x.b+' '+x.small).split(/\s+/).filter(q=>q!=='·').length<=12); });
test('the health check expects the same words as the card shows, and the other rows as before',()=>{ const r=go(25420,'PE'); assert.equal(expected(FIX,r,w.ApexEvidence.sig),say(r).b); assert.equal(expected(FIX,{id:'flow',value:12,face:'Buyers · x'},w.ApexEvidence.sig),w.ApexEvidence.sig(12)); });
test('a reading of another strike (no facts in it) prints the same words',()=>{ const s=pub(w,t++,25420), x=w.ApexLevels(s,'PE',{}).structure, full=w.ApexEvidence.assess({structure:x},false,true).rows[4], slim=w.ApexEvidence.assess({structure:x},false,true,new Map(),true).rows[4]; assert.equal(slim.facts,undefined); assert.deepEqual(say(slim),say(full)); });
test('no trade for 9 seconds: the same words; after 20 seconds the age of the price stands, still under twelve words',()=>{ let r; for(let i=0;i<9;i++)r=rowOf(w,pub(w,t++,null),'PE'); is(r,'▼ 25,400','futures · held 1 of 2 · tested just now'); for(let i=0;i<11;i++)r=rowOf(w,pub(w,t++,null),'PE'); is(r,'▼ 25,400','futures · held 1 of 2 · price 20 s old'); for(let i=0;i<100;i++)r=rowOf(w,pub(w,t++,null),'PE'); is(r,'▼ 25,400','futures · held 1 of 2 · price 2 min old'); });
test('yesterday’s map never stands on a new morning',()=>{ const v=world(FIX); for(let i=0;i<5;i++)rowOf(v,pub(v,OPEN+20000+i,25420),'PE'); const m=pub(v,OPEN+60,null,null,{now:'2026-12-25 09:16:00'}), r=rowOf(v,m,'PE'); assert.equal(r.face,''); assert.deepEqual(neu(r,v.ApexEvidence),old(r,v.ApexEvidence)); });
test('no futures price at all today: the old words stay (waiting), nothing invented',()=>{ const v=world(FIX), r=rowOf(v,pub(v,OPEN+60,null),'CE'); assert.deepEqual(neu(r,v.ApexEvidence),old(r,v.ApexEvidence)); });
test('the other five cards are drawn as before',()=>{ for(const id of ['anchor','stocks','flow','position','sellers'])for(const v of [null,0,12.3,-40]){ const r={id,value:v,quality:v===null?0:.4,points:v===null?0:v*.06,budget:15,face:'x · y',facts:{}}; assert.deepEqual(neu(r,w.ApexEvidence),old(r,w.ApexEvidence)); } });
let count=0;
for(const rep of [false,true]) test('score unchanged, second by second, repair '+(rep?'on':'off')+': the whole row but its face is the same, for call and put',()=>{
  const A=world(NOW,rep), B=world(FIX,rep); let seed=195, p=25412, T=OPEN+30; const u=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  for(let i=0;i<4000;i++){ p+=Math.round((u()-.5)*50)/10; for(const side of ['CE','PE']){ const a=rowOf(A,pub(A,T,p),side), {face,...b}=rowOf(B,pub(B,T,p),side); delete a.face; assert.ok(face); if(i%50)assert.deepEqual([b.value,b.quality,b.points,b.reason,b.detail],[a.value,a.quality,a.points,a.reason,a.detail]); else assert.deepEqual(b,a); if(a.quality)count++; } T++; } });
console.log('scored rows compared:',count); process.exitCode=bad?1:0; console.log(bad?bad+' failed':'all passed');
