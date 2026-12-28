import fs from 'node:fs';import zlib from 'node:zlib';
const T='D:/ApexOptions/research/ui30/rig/tape/',check=process.argv[2]==='check';
for(const n of fs.readdirSync(T).filter(x=>fs.existsSync(T+x+'/head.json'))){
  const h=JSON.parse(fs.readFileSync(T+n+'/head.json','utf8'));let c=0,left=0;
  for(const [,m] of h.minutes){const f=T+n+'/'+m+'.gz',a=zlib.gunzipSync(fs.readFileSync(f)).toString('utf8');let b=a;
    for(const t of h.trades){const full=String(t.t_in),r=String(Math.round(t.t_in*1e4)/1e4);if(r===full)continue;
      b=b.replace(new RegExp('("t_in":(?:\\[0,)?)'+r.replace('.','\\.')+'(?=[,}\\]])','g'),(_,p)=>{c++;return p+full;});}
    if(b!==a&&!check){fs.writeFileSync(f+'.tmp',zlib.gzipSync(b,{level:9}));fs.renameSync(f+'.tmp',f);}}
  console.log(n,h.trades.map(t=>t.t_in).join(' '),check?'still rounded:':'corrected:',c);
}
