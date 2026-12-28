const fs=require('fs'),rl=require('readline').createInterface({input:fs.createReadStream('D:/ApexOptions/data/evidence/2026-12-24.jsonl')});
const T0=Date.parse('2026-12-24T00:00:00+05:30')/1000;const hm=s=>new Date((s+19800)*1000).toISOString().slice(11,19);
const W=[['0915-0925',9.25,9+25/60],['0925-1100',9+25/60,11],['1100-1120',11,11+20/60],['1120-1233',11+20/60,12.5578],['1250-1530',12.8424,15.5],['1530-1545',15.5,15.75]];
const A={};let last=null,keys={},gaps=[],runs=[],cur=null,prevAt=null;
rl.on('line',l=>{let r;try{r=JSON.parse(l)}catch{return}
 for(const k in r)keys[k]=(keys[k]||0)+1;
 const sec=Math.floor(r.at);if(sec===last)return;last=sec;
 if(prevAt&&r.at-prevAt>2.5)gaps.push([hm(prevAt),hm(r.at),(r.at-prevAt).toFixed(1)]);prevAt=r.at;
 const g=r.halted?String(r.guard||'(none)').replace(/\d+/g,'N'):null;
 if(cur&&cur.g===g)cur.e=sec;else{if(cur)runs.push(cur);cur={g,s:sec,e:sec}}
 const h=(r.at-T0)/3600;const w=W.find(x=>h>=x[1]&&h<x[2]);if(!w)return;
 const a=A[w[0]]??={n:0,halt:{},score:0,fac:[{},{},{},{},{},{}],held:0};a.n++;if(r.trade)a.held++;
 if(r.halted){a.halt[g]=(a.halt[g]||0)+1;return}
 if(r.reading?.[2]!=null)a.score++;
 r.detail?.forEach((d,i)=>{if(!(d[1]>0)){const k=String(d[4]||'?').replace(/\d+(\.\d+)?/g,'N').slice(0,90);a.fac[i][k]=(a.fac[i][k]||0)+1}});
});
rl.on('close',()=>{runs.push(cur);console.log(JSON.stringify(keys));console.log('gaps',JSON.stringify(gaps));

 for(const w of W)console.log(w[0],JSON.stringify(A[w[0]],null,1))});
