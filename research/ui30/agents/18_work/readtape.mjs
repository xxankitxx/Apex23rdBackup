import fs from 'fs';import zlib from 'zlib';
function patch(old,d){if(d[0]===0)return d[1];if(d[0]===1){const o={...old};for(const k of d[2])delete o[k];for(const k in d[1])o[k]=patch(o[k],d[1][k]);return o;}const a=old.slice();for(const i in d[1])a[i]=patch(a[i],d[1][i]);return a;}
for(const n of process.argv.slice(2)){let raw=zlib.gunzipSync(fs.readFileSync('../../rig/tape/'+n+'.jsonl.gz')).toString().split('\n');let s=null,N=0,nulls={},cnt=0,first,q={},h=0;
let agree=0,ag=0;
for(let i=1;i<raw.length;i++){if(!raw[i])continue;let r;try{r=JSON.parse(raw[i])}catch{break}if(r.s)s=patch(s,r.s);if(!s)continue;N++;first??=s;
 for(const t of s.tiles||[]){if(t.m==null)nulls[t.s||t.sym]=(nulls[t.s||t.sym]||0)+1;}
 if((s.heroes||[]).length)h++;}
console.log(n,'rows',N,'heroes',h,'null m',nulls);
if(n===process.argv[2]){console.log(Object.keys(s).join(' '));for(const k of ['tiles','heroes','chain','quant','gex','force','spot_range','voice','conductor','learning','pressure'])console.log('##',k,JSON.stringify(s[k])?.slice(0,900));console.log('nvar',s.variants?.length,JSON.stringify(s.variants?.[0]).slice(0,300))}}
