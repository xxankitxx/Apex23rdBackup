import fs from 'node:fs';
const ch=fs.readFileSync(process.argv[2]+'/f24.jsonl','utf8').split('\n').filter(l=>l.startsWith('["c"')).map(JSON.parse);
const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
for(const p of process.argv.slice(3)){const w={};new Function('window',fs.readFileSync(p,'utf8'))(w);const out=[];
 for(let i=0;i<ch.length;i++){const c=ch[i],T=ist(c[1]).slice(11);if(T<'10:45'||T>'11:22')continue;
  for(let t=c[1]+1;t<(ch[i+1]?.[1]??c[1]+90);t+=4){const r=w.ApexFlows({now:ist(t),published_s:t,mode:'live',feed:'LIVE',w0:c[2],reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],heroes:[],atm:25350,spot:25340,
    chain_expiry:c[2],chain_stamp_s:c[1],pressure:{chain_age:t-c[1],pair_skew_s:c[4].pair_skew_s},chain:Object.entries(c[3]).map(([k,v])=>[+k,...v])},'CE',{}).position;
   if(t<c[1]+2||t>c[1]+88)out.push(ist(t).slice(11)+' '+(r.quality?(.12*r.quality*r.value).toFixed(2)+'/'+(12*r.quality).toFixed(1):r.reason));}}
 console.log(p.slice(-30));console.log(out.filter((x,i)=>i%2===0).join(' | '));}
