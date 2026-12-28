// How calm can the two walls be? Design on 23 December, one look at 24 December. node explore.mjs lv23_on.json.gz
import fs from 'node:fs';import zlib from 'node:zlib';
const o=JSON.parse(zlib.gunzipSync(fs.readFileSync(process.argv[2])));
const q=(a,p)=>{const s=[...a].sort((x,y)=>x-y);return s.length?+s[Math.min(s.length-1,Math.floor(p*s.length))].toFixed(1):null;};
const S=o.secs,Z=o.zones,tEnd=S.at(-1)[0],t0=S[0][0],H=(tEnd-t0)/3600;
function run(MIN,HOLD,BREAK=2){
  const cur={1:null,'-1':null},cand={1:null,'-1':null},since={1:0,'-1':0};let changes=0,breaks=0,brokenShare=0;const life=[],away=[],none={1:0,'-1':0};let tot=0,nearer=0;
  for(let i=0;i<S.length;i++){const [t,px,ids]=S[i],dt=Math.min(60,(S[i+1]?.[0]??t)-t);tot+=dt;const L=ids.map(id=>({id,p:Z[id].p,w:Z[id].w}));
    for(const d of [1,-1]){
      const near=L.filter(z=>(z.p-px)*d>=MIN).sort((a,b)=>(a.p-b.p)*d)[0]||null;let u=cur[d]&&L.find(z=>z.id===cur[d].id);let why='';
      if(cur[d]&&!u)why='gone';else if(u&&(px-u.p)*d>=BREAK*u.w){why='broken';breaks++;}
      let next=u;
      if(!cur[d]||why){next=near;}
      else if(near&&near.id!==u.id&&(near.p-u.p)*d<0){if(cand[d]?.id===near.id){if(t-cand[d].t>=HOLD)next=near;}else if(!cand[d]||(near.p-cand[d].p)*d!==0)cand[d]={id:near.id,p:near.p,t:cand[d]?cand[d].t:t};
        if(cand[d]&&t-cand[d].t>=HOLD)next=near;}
      else cand[d]=null;
      if((next?.id??null)!==(cur[d]?.id??null)){if(cur[d])life.push(t-since[d]);if(cur[d]||next)changes++;cur[d]=next?{id:next.id,p:next.p}:null;since[d]=t;cand[d]=null;}
      if(!cur[d])none[d]+=dt;else{away.push((cur[d].p-px)*d);if(near&&(near.p-cur[d].p)*d<0)nearer+=dt/2;}
    }}
  return {MIN,HOLD,perHour:(changes/H).toFixed(0),breaksPerHour:(breaks/H).toFixed(0),life50:q(life,.5),away10:q(away,.1),away50:q(away,.5),away90:q(away,.9),away99:q(away,.99),none:((none[1]+none[-1])/2/tot*100).toFixed(1)+'%',nearerNotShown:(nearer/tot*100).toFixed(0)+'%'};
}
console.log(o.day,'hours',H.toFixed(2));
const rows=[];const ask=process.argv[3]?JSON.parse(process.argv[3]):null;if(ask)for(const [a,b] of ask)rows.push(run(a,b));else for(const MIN of [0,3,5,6.5,8,10,12])for(const HOLD of [0,30,60,120])rows.push(run(MIN,HOLD));console.table(rows);
