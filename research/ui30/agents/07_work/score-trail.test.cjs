const A=require('assert'),fs=require('fs'),path=require('path');
const src=fs.readFileSync(path.join(__dirname,'score-trail.js'),'utf8');
const w={performance:{now:()=>0}};new Function('window',src)(w);const {create,mount,CFG}=w.ApexScoreTrail;
let bad=0,n=0;const test=(s,f)=>{n++;try{f();}catch(e){bad++;console.log('FAIL',s,'·',e.message.split('\n')[0]);}};
const T=1798084737.6,K='c|fill|3';
const box=()=>{const o={};return {o,getItem:k=>o[k]??null,setItem(k,v){o[k]=v;}};};
const rig=(store=box())=>{let c=0;const k=create({store,clock:()=>c});return {k,store,go(s,v,x={}){c=s;return k.push({key:K,tin:T,at:T+s,total:v,n:7,of:9,...x});},wait(s){c+=s;}};};
test('the number is the last total, rounded, never an average',()=>{const r=rig();r.go(0,-40);r.go(1,40);A.equal(r.k.view().total,40);r.go(1.5,-12.6);A.equal(r.k.view().total,-13);A.equal(r.k.view().step,-53);});
test('an older publication is refused; the same one replaces itself and is not a step',()=>{const r=rig();r.go(5,10);A.equal(r.go(4,90),false);r.go(5,30);const v=r.k.view();A.equal(v.total,30);A.equal(v.step,0);A.equal(v.b.length,1);});
test('nothing that is not a total gets in',()=>{const r=rig();for(const v of [null,NaN,undefined,'5',101,-101,Infinity])A.equal(r.go(1,v),false);A.equal(r.go(-3,5),false);A.equal(r.k.view(),null);});
test('arrow: none in the first minute, then against the reading 60 s back; none after a gap over that point',()=>{
  const r=rig();for(let s=0;s<60;s++)r.go(s,s);A.equal(r.k.view().back,null);r.go(60,60);A.equal(r.k.view().back,60);r.go(61,60);A.equal(r.k.view().back,59);
  r.go(140,5);A.equal(r.k.view().back,null);A.equal(r.k.view().step,0);});
test('since the purchase, highest and lowest are exact',()=>{const r=rig();r.go(.5,-14);r.go(30,-42);r.go(50,22);r.go(70,13);const v=r.k.view();
  A.deepEqual([v.start.v,v.start.change,v.start.atStart,v.hi.v,v.lo.v,v.hi.at-T],[-14,27,true,22,-42,50]);});
test('a page opened late does not claim the purchase; the observer’s fill reading does',()=>{const r=rig();r.go(300,10);A.equal(r.k.view().start.atStart,false);
  A.equal(r.k.seed({key:K,at:T+200,total:1,n:5,of:9}),false);A.equal(r.k.seed({key:K,at:T,total:-39.6,n:5,of:9}),true);const v=r.k.view();
  A.deepEqual([v.start.v,v.start.change,v.start.atStart,v.start.n,v.lo.v,v.b.length],[-40,50,true,5,-40,2]);A.equal(r.k.seed({key:K,at:T,total:9,n:5,of:9}),false);});
test('six hours held: at most 400 buckets, extremes kept, under the storage limit',()=>{const r=rig();let hi=-1e9;for(let s=0;s<21600;s+=.56){const v=90*Math.sin(s/97)*Math.cos(s/1301);hi=Math.max(hi,v);r.go(s,v);}
  r.k.save();const v=r.k.view();A.ok(v.b.length<=400&&v.b.length>200);A.equal(v.hi.v,Math.round(hi));A.ok(Math.max(...v.b.map(e=>e[3]))>hi-1e-9);const L=r.store.o[CFG.store].length;A.ok(L<CFG.bytes);console.log('  stored after six hours',L,'characters, bucket',v.w,'s');});
test('reload: the same trade goes on, with its gap; another trade or version starts clean',()=>{const r=rig();for(let s=0;s<200;s++)r.go(s,s/4);r.k.save();
  const q=rig(r.store);q.go(230,60);const v=q.k.view();A.equal(v.start.v,0);A.equal(v.start.atStart,true);A.equal(v.total,60);A.equal(v.step,0);A.equal(v.b.length,201);
  const z=rig(r.store);z.go(230,60,{key:'c|fill|4'});A.equal(z.k.view().b.length,1);const y=rig(r.store);y.go(230,60,{tin:T+1});A.equal(y.k.view().b.length,1);});
test('damaged or future storage is dropped, never shown',()=>{const r=rig();for(let s=0;s<50;s++)r.go(s,s);r.k.save();const g=r.store.o[CFG.store];
  for(const f of [s=>s.slice(0,90),s=>s.replace('"w":1','"w":3'),s=>{const j=JSON.parse(s);j.b[3][1]=500;return JSON.stringify(j);},s=>{const j=JSON.parse(s);j.b[9][0]=2;return JSON.stringify(j);},s=>{const j=JSON.parse(s);j.l[0]+=9999;return JSON.stringify(j);},()=>'null']){
    const b=box();b.setItem(CFG.store,f(g));const q=rig(b);q.go(60,1);A.equal(q.k.view().b.length,1);}});
test('no storage at all: memory only, no error',()=>{const r=rig(null);r.go(1,5);A.equal(r.k.save(),false);A.equal(r.k.view().total,5);const t=rig({getItem(){throw 1;},setItem(){throw 1;}});t.go(1,5);t.go(9,6);A.equal(t.k.view().total,6);});
test('an old total is marked old with its age',()=>{const r=rig();r.go(1,5);A.equal(r.k.view().old,false);r.wait(7);const v=r.k.view();A.equal(v.old,true);A.equal(v.age,7);});
function dom(){const nodes={};const el=()=>{const c=new Set();return {style:{},hidden:false,writes:0,set textContent(v){this.t=v;this.writes++;},setAttribute(k,v){this['a_'+k]=v;},classList:{add:x=>c.add(x),toggle:(x,on)=>on?c.add(x):c.delete(x),has:x=>c.has(x)}};};
  const h=el(),moves=[];const g2=new Proxy({},{get:(o,k)=>k==='moveTo'?(x,y)=>moves.push(x):k in o?o[k]:()=>{}});h.querySelector=q=>nodes[q]??=Object.assign(el(),{getContext:()=>g2});h.moves=moves;return {h,nodes};}
const draw=(r,o={})=>{const d=dom(),s={hidden:false,calm:false,...o},m=mount(d.h,{hidden:()=>s.hidden,calm:()=>s.calm,watch:f=>f(600,100)});return {...d,s,paint:()=>m.draw(r.k.view())};};
test('flash on a step of 5 or more only, once; none with reduced motion',()=>{const r=rig(),d=draw(r),c=()=>d.nodes['.sct-n'].className;r.go(0,10);d.paint();A.doesNotMatch(c(),/sct-f/);r.go(1,14);d.paint();A.doesNotMatch(c(),/sct-f/);
  r.go(2,30);d.paint();const a=c();A.match(a,/sct-f\d sct-up/);d.paint();A.equal(c(),a);r.go(3,10);d.paint();A.match(c(),/sct-dn/);A.notEqual(c().match(/sct-f\d/)[0],a.match(/sct-f\d/)[0]);
  const e=draw(r,{calm:true});r.go(4,60);e.paint();r.go(5,10);e.paint();A.doesNotMatch(e.nodes['.sct-n'].className,/sct-f/);});
test('hidden tab: nothing is drawn, all is kept, one quiet paint on return',()=>{const r=rig(),d=draw(r);r.go(0,0);d.paint();d.s.hidden=true;for(let s=1;s<100;s++){r.go(s,s%50);A.equal(d.paint(),false);}
  A.equal(d.nodes['.sct-n'].writes,1);d.s.hidden=false;r.go(100,-60);d.paint();A.equal(d.nodes['.sct-n'].t,'−60');A.doesNotMatch(d.nodes['.sct-n'].className,/sct-f/);A.equal(r.k.view().b.length,101);});
test('a gap breaks the line; it is not bridged',()=>{const r=rig(),d=draw(r);for(let s=0;s<20;s++)r.go(s,1);for(let s=40;s<60;s++)r.go(s,2);d.paint();A.equal(d.h.moves.length,3);});
test('an unchanged total writes nothing',()=>{const r=rig(),d=draw(r);r.go(0,5);d.paint();const w0=d.nodes['.sct-n'].writes;for(let i=0;i<5;i++)d.paint();A.equal(d.nodes['.sct-n'].writes,w0);});
console.log(bad?bad+' of '+n+' FAILED':'PASS '+n+' score trail cases');process.exit(bad?1:0);
