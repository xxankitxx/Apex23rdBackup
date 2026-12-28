// How large are the test counts of the walls that would be shown? raw = every bounce of 2.5 widths (about 6 points); visits = tests less than G seconds apart are one.
import fs from 'node:fs';import zlib from 'node:zlib';
const o=JSON.parse(zlib.gunzipSync(fs.readFileSync(process.argv[2])));const S=o.secs,Z=o.zones,HOR=2700;
const q=(a,p)=>{const s=[...a].sort((x,y)=>x-y);return s.length?s[Math.min(s.length-1,Math.floor(p*s.length))]:null;};
function tests(z,T,side){return [...z.r.filter(x=>x[1]===side).map(x=>[x[0],'held']),...z.f.filter(x=>x[1]===side).map(x=>[x[0],x[2]])].filter(x=>x[0]<=T&&T-x[0]<HOR).sort((a,b)=>a[0]-b[0]);}
const LAST=process.argv[3]==='last';export function visits(list,G){const out=[];for(const [t,k] of list){const v=out.at(-1);if(v&&t-v.last<G){v.last=t;v.kinds.push(k);}else out.push({t,last:t,kinds:[k]});}return out.map(v=>(LAST?v.kinds.at(-1)==='held':v.kinds.every(k=>k==='held'))?'held':'broke');}
const cur={1:null,'-1':null},cand={1:null,'-1':null},MIN=6.5,HOLD=60;
const raw=[],rawHeld=[],vis={180:[],300:[],600:[]},visHeld={180:[],300:[],600:[]};let hollow=0,n=0;const gaps=[];
for(let i=0;i<S.length;i++){const [t,px,ids]=S[i],T=(t+19800)%86400,L=ids.map(id=>({id,p:Z[id].p,w:Z[id].w}));
  for(const d of [1,-1]){const near=L.filter(z=>(z.p-px)*d>=MIN).sort((a,b)=>(a.p-b.p)*d)[0]||null,u=cur[d]&&L.find(z=>z.id===cur[d]);let next=u;
    if(!u||(px-u.p)*d>=2*u.w)next=near;else if(near&&near.id!==u.id&&(near.p-u.p)*d<0){cand[d]??=t;if(t-cand[d]>=HOLD)next=near;}else cand[d]=null;
    if((next?.id??null)!==cur[d]){cur[d]=next?.id??null;cand[d]=null;}
    if(!next)continue;n++;const l=tests(Z[next.id],T,-d);if(!l.length){hollow++;continue;}
    raw.push(l.length);rawHeld.push(l.filter(x=>x[1]==='held').length/l.length);for(let k=1;k<l.length;k++)gaps.push(l[k][0]-l[k-1][0]);
    for(const G of [180,300,600]){const v=visits(l,G);vis[G].push(v.length);visHeld[G].push(v.filter(x=>x==='held').length/v.length);}}}
const show=(a)=>['p10 '+q(a,.1),'middle '+q(a,.5),'p90 '+q(a,.9),'most '+q(a,.9999)].join(', ');
console.log(o.day,'shown walls',n,'not tested',(100*hollow/n).toFixed(0)+'%');
console.log('raw tests:',show(raw),'| held share mean',(rawHeld.reduce((a,b)=>a+b,0)/rawHeld.length).toFixed(2),'| seconds between two tests',show(gaps));
for(const G of [180,300,600])console.log('visits '+G+' s:',show(vis[G]),'| held share mean',(visHeld[G].reduce((a,b)=>a+b,0)/visHeld[G].length).toFixed(2));
