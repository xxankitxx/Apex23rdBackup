function callShares(c){                      // CALL = the model's CALL; c = callTotal(...)
  const on=c.rows.filter(r=>r.weight>0&&r.x!=null), W=on.reduce((s,r)=>s+r.weight,0);
  if(c.bucket==='none'||!W) return {total:null,by:{}};
  let T=Math.round(c.total); if(c.bucket==='cheaper') T=Math.max(CALL.away+1,Math.min(CALL.take-1,T));
  const p=on.map((r,i)=>{const e=100*r.weight*r.x/W,f=Math.floor(e+1e-9),d=e-f;return {id:r.id,i,f,rest:d>1e-9?d:0};});
  let k=T-p.reduce((s,q)=>s+q.f,0);
  for(const q of [...p].sort((a,b)=>b.rest-a.rest||a.f-b.f||a.i-b.i)) if(k>0){q.f++;k--;}
  for(const q of [...p].sort((a,b)=>b.f-a.f||a.i-b.i)) if(k<0&&q.f>0){q.f--;k++;}
  return {total:T+0,by:Object.fromEntries(p.map(q=>[q.id,q.f+0]))};
}
