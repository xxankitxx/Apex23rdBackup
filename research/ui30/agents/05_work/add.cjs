// proves: whole-number contributions always add up to the shown total, and the shown total never contradicts the word.
const fs=require('fs'),path=require('path'),root=path.resolve(__dirname,'../../../..');
const src=fs.readFileSync(path.join(root,'apex/static/insight-model.js'),'utf8');
global.window={}; try{ (0,eval)(src);}catch(e){console.log('load',e.message)}
const M=window.ApexEvidence; console.log('CALL v',M.CALL.version,Object.keys(M).join(' '));
function shares(c){
  const counted=c.rows.filter(r=>r.weight>0&&r.x!=null), W=counted.reduce((s,r)=>s+r.weight,0);
  if(c.bucket==='none'||!W) return {total:null,by:{}};
  let T=Math.round(c.total); if(c.bucket==='cheaper') T=Math.max(M.CALL.away+1,Math.min(M.CALL.take-1,T));
  const p=counted.map((r,i)=>{const e=100*r.weight*r.x/W,f=Math.floor(e+1e-9),d=e-f;return {id:r.id,i,f,rest:d>1e-9?d:0};});
  let k=T-p.reduce((s,q)=>s+q.f,0);
  for(const q of [...p].sort((a,b)=>b.rest-a.rest||a.f-b.f||a.i-b.i)) if(k>0){q.f++;k--;}
  for(const q of [...p].sort((a,b)=>b.f-a.f||a.i-b.i)) if(k<0&&q.f>0){q.f--;k++;}
  return {total:T+0,by:Object.fromEntries(p.map(q=>[q.id,q.f+0])),left:k};
}
const cfg=M.CALL, ids=Object.keys(cfg.weights);
function mk(xs){let s=0,w=0,n=0;const rows=ids.map((id,i)=>{const x=xs[i],wt=cfg.weights[id];if(x!=null&&wt>0){s+=wt*x;w+=wt;n++;}return{id,x,weight:wt};});
 const total=n?100*s/w:null;const b=n<cfg.min?'none':total>=cfg.take?'take':total<=cfg.away?'away':'cheaper';return{total,n,rows,bucket:b};}
const G=[()=>null,()=>Math.random()*2-1,()=>[-1,-.8,-.75,-.6,-.5,-.4,-.2,0,.2,.25,.4,.5,.75,1][Math.floor(Math.random()*14)],()=>0];
let bad=0,badNaive=0,sign=0,edge=0,N=300000,used=0;
for(let t=0;t<N;t++){const c=mk(ids.map(()=>G[Math.floor(Math.random()*4)]()));if(c.bucket==='none')continue;used++;
 const h=shares(c),v=Object.values(h.by);
 if(v.reduce((a,b)=>a+b,0)!==h.total||h.left!==0)bad++;
 const nv=c.rows.filter(r=>r.weight>0&&r.x!=null).map(r=>Math.round(100*r.x/c.n)).reduce((a,b)=>a+b,0);
 if(nv!==Math.round(c.total))badNaive++;
 for(const r of c.rows)if(r.x!=null&&r.weight>0&&h.by[r.id]*r.x<0||r.x===0&&h.by[r.id])sign++;
 if(c.bucket==='cheaper'&&Math.abs(Math.round(c.total))>=20)edge++;}
console.log({used,bad,sign,badNaive,edge});
const rows=JSON.parse(fs.readFileSync(path.join(__dirname,'rows.json')));let nb=0,b2=0,sum=0,eg=[];
for(const r of rows){const o=r[6],c=mk(ids.map(i=>o[i]??null)),h=shares(c);const v=Object.values(h.by);if(v.reduce((a,b)=>a+b,0)!==h.total)b2++;
 const nv=c.rows.filter(q=>q.weight>0&&q.x!=null).map(q=>Math.round(100*q.x/c.n)).reduce((a,b)=>a+b,0);if(nv!==Math.round(c.total))nb++;
 const chips=c.rows.filter(q=>q.weight>0&&q.x!=null).map(q=>Math.round(100*q.x)).reduce((a,b)=>a+b,0);if(chips!==Math.round(c.total))sum++;
 if(['09:34:59','11:09:00','11:09:59','10:00:59','10:25:00','12:03:00','12:06:00','11:54:00'].includes(r[0]))eg.push([r[0],c.total.toFixed(2),c.bucket,JSON.stringify(h)]);}
console.log('24 Dec minutes',rows.length,'new method wrong',b2,'plain rounding wrong',nb,'chips on screen do not sum',sum);eg.forEach(e=>console.log(e.join(' ')));
{const c=mk(ids.map(i=>({forecast:0,conditions:1,sidenow:.4,books:0,premium:-.4})[i]??null)),h=shares(c);console.log('float edge',c.total,c.bucket,JSON.stringify(h),'adds',Object.values(h.by).reduce((a,b)=>a+b,0));}
