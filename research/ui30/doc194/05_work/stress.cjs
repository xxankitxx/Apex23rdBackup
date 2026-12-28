// The minute-fed readings may move faster live than in the file. Add a wandering error to the total and rerun; also proves the shipped steadyWord.
global.X=1;const {series,run}=require('./sim.cjs');
require('./tree/apex/static/insight-model.js');const E=window.ApexEvidence;   // the patched model
let seed=7;const g=()=>{let s=0;for(let i=0;i<12;i++){seed=(seed*1103515245+12345)%2147483648;s+=seed/2147483648;}return s-6;};
function real(v){let k=null,ch=0,b=null,off=0,n=0,far=0,late=0,sinceRaw=null;for(const p of v.pts){if(!p.c||p.c.bucket==='none'){k=null;b=null;continue;}
  const w=E.steadyWord(k,p.key,p.t,p.c);if(k&&w.call.bucket!==k.bucket&&k.key===p.key)ch++;k=w.keep;n++;if(w.call.crossing){off++;far=Math.max(far,Math.abs(p.c.total-w.call.crossing));late=Math.max(late,p.t-k.since);}}return {ch,off,n,far,late};}
for(const sd of [0,3,6,10]){const out=[],now=[];let off=0,n=0,far=0,late=0;
  for(const v of series.slice(0,4)){let e=0;const pts=v.pts.map(p=>{if(!p.c||p.c.total==null)return p;e=.8*e+.6*sd*g();const t=Math.max(-100,Math.min(100,p.c.total+e));return {...p,c:{...p.c,total:t,...E.callState(t,p.c.n,true)}};});
    const r=real({pts});out.push(r.ch);off+=r.off;n+=r.n;far=Math.max(far,r.far);late=Math.max(late,r.late);now.push(run({pts},0,0).ch);}
  console.log('added error',sd,'points | changes now',now.join('/'),'| with the rule',out.join('/'),'| word waits',(100*off/n).toFixed(1)+'%','at most',far.toFixed(1),'points,',late.toFixed(1),'s');}
