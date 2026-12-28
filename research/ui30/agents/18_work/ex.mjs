import fs from 'fs';import zlib from 'zlib';import rl from 'readline';
function patch(old,d){if(d[0]===0)return d[1];if(d[0]===1){const o={...old};for(const k of d[2])delete o[k];for(const k in d[1])o[k]=patch(o[k],d[1][k]);return o;}const a=old.slice();for(const i in d[1])a[i]=patch(a[i],d[1][i]);return a;}
const out=[];const stat={};
for(const n of ['orb','apex','ce','loss'].filter(n=>fs.existsSync('../../rig/tape/'+n+'.jsonl.gz'))){let s=null,i=0,N=0,ch=0,old=0,sum=0,pw=null,walls=new Set();
 try{for await(const l of rl.createInterface({input:fs.createReadStream('../../rig/tape/'+n+'.jsonl.gz').pipe(zlib.createGunzip())})){if(!i++)continue;let r;try{r=JSON.parse(l)}catch{continue}if(r.s)s=patch(s,r.s);if(!s)continue;N++;
  const p=s.pressure||{};if(p.chain_age>60)old++;sum+=p.chain_age||0;walls.add(JSON.stringify([p.walls_up?.[0]?.[0],p.walls_dn?.[0]?.[0],s.gex?.call_wall,s.gex?.put_wall]));
  if(i%20===0&&s.quant?.po)out.push([r.t,s.quant.atm,s.quant.po.CE?.up_by?.[4],s.quant.po.PE?.up_by?.[4]]);}}catch(e){console.log(n,'stopped',e.message)}
 stat[n]={N,chain_over60:Math.round(100*old/N),mean:Math.round(sum/N),walls:[...walls].slice(0,8)};}
console.log(JSON.stringify(stat,null,0));fs.writeFileSync('race.json',JSON.stringify(out));
