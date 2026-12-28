import fs from 'node:fs';import zlib from 'node:zlib';
for(const f of ['lv23_on.json.gz','lv24_on.json.gz']){
const o=JSON.parse(zlib.gunzipSync(fs.readFileSync(f)));const S=o.secs,Z=o.zones;const cur={1:null,'-1':null},cand={1:null,'-1':null},MIN=6.5,HOLD=60;const out={20:0,30:0,40:0,50:0,60:0};let T=0,both=0;
for(let i=0;i<S.length;i++){const [t,px,ids]=S[i],dt=Math.min(60,(S[i+1]?.[0]??t)-t),L=ids.map(id=>({id,p:Z[id].p,w:Z[id].w}));const a={};
  for(const d of [1,-1]){const near=L.filter(z=>(z.p-px)*d>=MIN).sort((a,b)=>(a.p-b.p)*d)[0]||null,u=cur[d]&&L.find(z=>z.id===cur[d]);let next=u;
    if(!u||(px-u.p)*d>=2*u.w)next=near;else if(near&&near.id!==u.id&&(near.p-u.p)*d<0){cand[d]??=t;if(t-cand[d]>=HOLD)next=near;}else cand[d]=null;
    if((next?.id??null)!==cur[d]){cur[d]=next?.id??null;cand[d]=null;}a[d]=next?Math.abs(next.p-px):999;}
  T+=dt;for(const k in out)out[k]+=dt*((a[1]>k)+(a[-1]>k))/2;}
console.log(o.day,'share of the time a shown wall is farther than',Object.entries(out).map(([k,v])=>k+': '+(100*v/T).toFixed(0)+'%').join('  '));}
