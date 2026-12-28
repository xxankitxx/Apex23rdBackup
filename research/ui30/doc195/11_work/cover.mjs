// How much of the day does each side have a change over 30 seconds and over 5 minutes? The cards beside today's pair rule.
// And every number of the cards is worked out a second time, from the strengths the page itself showed second by second.
//   node cover.mjs <day> <switches> <file> [from] [to]
import {input,loadLean,play} from './lean.mjs'; import {at,quant} from './lib.mjs';
const [,,dd,swArg,file,from,to]=process.argv, sw=JSON.parse(swArg||'{}'), I=input(dd), c0=process.cpuUsage();
const O={tot:0,fut:0,sup:0,res:0,one:0,both:0,s30:0,s300:0,r30:0,r300:0,b30:0,b300:0,p30:0,p300:0,other30:0,other300:0,any30:0,any300:0}, why={s30:new Map(),s300:new Map()}, shown=new Map(), states=new Map(), ids=new Set(); let bad=0,checked=0,prev=null,had=null,maxParts=0,sum=0; const ex=[],evi=[0,0,0];
const page=()=>{const p=loadLean(file,{sw,mode:1,probes:[['  function structure(s,side,now,source,more) {','  levels.__sides=sides;\n  function structure(s,side,now,source,more) {']]});shown.clear();return p;};
let last=null;
const count=step=>{ if(!last)return; const {d,v,rec}=last; O.fut+=step; const S=v.support,R=v.resistance; if(S.id)O.sup+=step;if(R.id)O.res+=step;if(S.id||R.id)O.one+=step;if(S.id&&R.id)O.both+=step;
  for(const [k,n] of [['s30',30],['s300',300]]){const a=S.id&&S[k].change!==null,b=R.id&&R[k].change!==null;if(a)O['s'+n]+=step;if(b)O['r'+n]+=step;if(a||b)O['any'+n]+=step;if(v.both[k].change!==null)O['b'+n]+=step;if(a&&S[k].other!==undefined||b&&R[k].other!==undefined)O['other'+n]+=step;
    for(const x of [S,R]){const w=x.id?(x[k].change===null?x[k].why.replace(/[\d:.]+/g,'#'):'there'):x.why.replace(/[\d:.]+/g,'#');why[k].set(w,(why[k].get(w)||0)+step);}
    const old=d.diff.find(r=>r[0]>=d.t-n);if(d.sup&&d.res&&old&&old[0]<=d.t-n+2)O['p'+n]+=step;} };
play(I,page,(r,p,t,w,row)=>{
  if(prev!==null){const step=Math.min(4.5,t-prev);O.tot+=step;if(w!=='guard'&&last)count(step);}
  prev=t; if(w==='guard'){last=null;return;} if(w==='same')return;
  if(!r?.d){last=null;return;}
  const d=r.d,v=p.L.__sides(d); if(d!==had){had=d;shown.clear();} last={d,v};
  // second way: what did the page itself show for this very level at the last second it looked, 30 or 300 seconds before?
  for(const x of [...d.ladder,...[d.sup,d.res].filter(x=>x&&x.distance===0)]){const id=x.z.card.id+'/'+x.side;ids.add(x.z.card.id);if(x.strength!==null){let a=shown.get(id);if(!a)shown.set(id,a=[]);if(a.at(-1)?.[0]===d.t)a.pop();a.push([d.t,x.strength]);if(a.length>320)a.shift();}}
  for(const z of d.zones){const k=z.card.state;states.set(k,(states.get(k)||0)+1);}
  for(const [S,side] of [[v.support,1],[v.resistance,-1]])if(S.id)for(const [k,n] of [['s30',30],['s300',300]]){
    const at0=d.path.findLast(q=>q[0]<=d.t-n),h=at0&&d.t-n-at0[0]<=5?(shown.get(S.id+'/'+side)||[]).find(q=>q[0]===at0[0]):null;
    const want=h?S.strength-h[1]:null; checked++; if(want!==S[k].change&&d.born<=d.t-n){bad++;if(ex.length<4)ex.push([t,S.id,k,want,JSON.stringify(S[k])]);}
    if(S[k].change!==null){const q=S[k];maxParts=Math.max(maxParts,Math.abs(q.place+q.age+q.tests-q.exact));evi[0]+=Math.abs(q.place);evi[1]+=Math.abs(q.age);evi[2]+=Math.abs(q.tests);sum++;}
  }
},{from:from?at(I.day,from):0,to:to?at(I.day,to):Infinity});
const c=process.cpuUsage(c0),pc=x=>(100*x/O.tot).toFixed(1)+'%';
console.log(dd,swArg,file,'| session',(O.tot/3600).toFixed(2),'h, futures price usable',pc(O.fut),'| cpu',((c.user+c.system)/1e6).toFixed(0));
console.log('  tested support',pc(O.sup),'tested resistance',pc(O.res),'either',pc(O.one),'both',pc(O.both));
console.log('  30 s change: support',pc(O.s30),'resistance',pc(O.r30),'either',pc(O.any30),'two-sided',pc(O.b30),'| today\'s pair rule',pc(O.p30));
console.log('  5 min change: support',pc(O.s300),'resistance',pc(O.r300),'either',pc(O.any300),'two-sided',pc(O.b300),'| today\'s pair rule',pc(O.p300));
console.log('  another level stood nearest then: 30 s',pc(O.other30),'5 min',pc(O.other300),'| identities',ids.size,'| checked a second way',checked,'wrong',bad,'| parts off by at most',maxParts.toFixed(3),'| share of all movement place/age/tests',evi.map(x=>(100*x/evi.reduce((a,b)=>a+b,0)).toFixed(0)+'%').join(' / '));
for(const k of ['s30','s300'])console.log('  ',k,[...why[k]].sort((a,b)=>b[1]-a[1]).slice(0,9).map(([w,x])=>w+' '+(50*x/O.tot).toFixed(1)+'%').join(' · '));
console.log('   states of all levels on the chart',[...states].map(([k,x])=>k+' '+(100*x/[...states.values()].reduce((a,b)=>a+b,0)).toFixed(0)+'%').join(', '));for(const e of ex)console.log('   ',e.join(' '));
