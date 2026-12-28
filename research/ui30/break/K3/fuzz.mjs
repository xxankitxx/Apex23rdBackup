// K3: 300,000 made-up sets of nine answers: the page's own total, points, word and card text against the independent calculator
import {createRequire} from 'node:module';import {total,printed,points,bucket,steadyWord,rupees} from '../../check/oracle.mjs';
globalThis.window={evidenceObserver:true};const req=createRequire(import.meta.url);
req('./snap/static/insight-model.js');const E=globalThis.window.ApexEvidence;const w=globalThis.window;delete globalThis.window;
globalThis.ApexEvidence=E;req('./snap/static/live-card.js');const C=globalThis.ApexLiveCard;
let seed=7;const rnd=()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},pick=a=>a[Math.floor(rnd()*a.length)];
const ID=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'];
const gen=[()=>rnd()<.3?pick([-1,-.5,0,.2,-.2,.004,-.004,.036,-.036,1]):rnd()*2-1,()=>Math.max(-1,Math.min(1,(rnd()-rnd())*2)),()=>(Math.floor(rnd()*11)-5)/5,()=>(Math.floor(rnd()*9)-4)/4,()=>{const a=Math.floor(rnd()*30),b=Math.floor(rnd()*30);return a+b?(a-b)/(a+b):0;},()=>pick([-1,0,1]),()=>pick([-.5,0,.5]),()=>(Math.floor(rnd()*7)-3)/3,()=>pick([-1,-.5,0,.5,1])];
const sg=v=>v>0?'+'+v:v<0?'−'+-v:'0',bad={},add=(k,x)=>{(bad[k]??=[]).push(x);};let N=300000,half=0,near=0,tie=0;
const word={take:'HOLD',cheaper:'SPLIT',away:'AGAINST',none:'TOO FEW ANSWERS'};
for(let i=0;i<N;i++){
  const k=pick([1,2,3,4,5,6,7,8,9,9,9,8,7]),idx=ID.map((_,j)=>j).sort(()=>rnd()-.5).slice(0,k),x=ID.map((_,j)=>idx.includes(j)?gen[j]():null);
  const rows=ID.map((id,j)=>({id,x:x[j]==null?null:(Math.max(-1,Math.min(1,x[j]))||0),weight:1})),got=rows.filter(r=>r.x!=null),t=100*got.reduce((a,r)=>a+r.x,0)/got.length;
  const c={total:t,n:got.length,of:9,holding:true,rows,...E.callState(t,got.length,true)},sh=E.callShares(c),T=total(x),P=printed(T),pt=points(x,sh.total);
  if(Math.abs(T-t)>1e-9)add('total',[x,T,t]);
  if(P.also!=null)half++;
  if(sh.total!==P.value&&sh.total!==P.also)add('printed',[t,sh.total,P.value]);
  if(Math.abs(t)<20&&Math.abs(Math.round(t))===20)near++;
  const mine=ID.map(id=>sh.by[id]??null);if(mine.reduce((a,b)=>a+(b??0),0)!==sh.total)add('points do not add up',[x,mine,sh.total]);
  if(JSON.stringify(mine)!==JSON.stringify(pt)){const d=mine.map((v,j)=>v==null?0:Math.abs(v-pt[j]));if(Math.max(...d)>1)add('points differ by more than one',[x,mine,pt]);else tie++;}
  mine.forEach((v,j)=>{if(v!=null&&v*x[j]<0)add('a tile with the wrong sign',[x[j],v]);});
  mine.forEach((v,j)=>{if(v!=null&&Math.abs(v-100*x[j]/got.length)>1.0001)add('a tile more than one point off its share',[x[j],v,100*x[j]/got.length]);});
  if(E.callState(t,got.length,true).badge!==word[bucket(T,got.length)])add('word',[t,got.length,c.badge,bucket(T,got.length)]);
  // the card
  const v={key:'k',held:true,fill:1798086613,strike:25450,side:'PE',expiry:'2026-12-29',at:1798087000,ageMs:200,state:'live',total:Math.round(t*10)/10,shown:sh.total>0?'+'+sh.total:sh.total<0?'−'+-sh.total:'0',word:c.badge,tone:{take:'for',cheaper:'split',away:'against',none:'none'}[c.bucket],answered:got.length,possible:9,thin:false,note:'',rows:rows.map((r,j)=>({id:r.id,name:r.id,points:mine[j],value:r.x,state:r.x==null?'waiting':'live',ageMs:200,counted:r.x!=null})),sale:null,cost:null};
  if(i%6===0){const m=C.model(v,{status:'held',src:'spot_orb45',name:'x',strike:25450,side:'PE',expiry:'2026-12-29',lots:12,units:780,paid:149.9,now:150,netRs:1,netPct:0,fill:1798086613,state:'live',ageMs:0,today:{}},{vAge:.2,tAge:0,kept:null,points:{},names:null,now:1});
    const plus=mine.reduce((a,b)=>a+Math.max(0,b??0),0),minus=-mine.reduce((a,b)=>a+Math.min(0,b??0),0);
    if(m.total!==v.shown)add('card total',[m.total,v.shown]);if(m.plus!==plus||m.minus!==minus)add('card for and against',[x,mine,m.plus,m.minus,plus,minus,m.total]);
    m.tiles.forEach((q,j)=>{const p=mine[j],want=p==null?'–':(p>0?'▲ +'+p:p<0?'▼ −'+-p:'● 0');if(q.text!==want)add('card tile',[p,q.text]);});
    if(m.word!==c.badge)add('card word',[m.word,c.badge]);}
}
console.log(N,'sets;',half,'exact halves;',near,'just under a line;',tie,'sets where a tie went to another tile (one point, sum the same)');
for(const k in bad)console.log('>>',k,bad[k].length,JSON.stringify(bad[k].slice(0,3)));if(!Object.keys(bad).length)console.log('no difference');
// exact lines and halves by hand
for(const [t,n] of [[20,9],[19.999999999,9],[19.96,9],[19.5,9],[19.4,9],[-20,9],[-19.96,9],[-19.5,8],[-19.4,3],[0,9],[-0,9],[.4,9],[-.4,9],[.5,9],[-.5,9],[33.5,9],[-33.5,9],[100,9],[-100,9],[20,2],[20,3]]){
  const got=n,x=ID.map((_,j)=>j<n?t/100:null),rows=ID.map((id,j)=>({id,x:x[j],weight:1})),c={total:t,n,of:9,holding:true,rows},sh=E.callShares(c),st=E.callState(t,n,true),P=printed(t);
  console.log(String(t).padStart(14),'on',n,'-> prints',String(sh.total).padStart(4),st.badge.padEnd(16),'must',P.value,P.also??'',word[bucket(t,n)],'tiles',ID.map(id=>sh.by[id]??'-').join(' '));}
// the steady word: 20,000 random walks
let steps=0,part=0;for(let i=0;i<20000;i++){let a=null,b=null,at=1000,t=rnd()*80-40;for(let j=0;j<40;j++){at+=pick([.5,.5,.5,1,1,2,7]);t+=(rnd()-.5)*pick([2,8,20]);t=Math.max(-100,Math.min(100,t));const n=rnd()<.03?2:7,c={total:t,n,holding:true,rows:[],...E.callState(t,n,true)};
  const r=E.steadyWord(a,'k',at,c);a=r.keep;const o=steadyWord(b,'k',at,t,n);if(o)b=o;steps++;if(n>=3){const W=word[o.now];if(r.call.badge!==W)part++;}}}
console.log('steady word:',steps,'steps,',part,'with another word than the calculator');
