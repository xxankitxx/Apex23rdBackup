import fs from 'node:fs';import zlib from 'node:zlib';
function patch(old,d){if(d[0]===0)return d[1];if(d[0]===1){const o={...old};for(const k of d[2])delete o[k];for(const k in d[1])o[k]=patch(o[k],d[1][k]);return o;}
 const a=old.slice();for(const i in d[1])a[i]=patch(a[i],d[1][i]);return a;}
const [,,name,...srcs]=process.argv;
const raw=zlib.gunzipSync(fs.readFileSync(`research/ui30/rig/tape/${name}.jsonl.gz`),{finishFlush:zlib.constants.Z_SYNC_FLUSH}).toString().split('\n');
const mods=srcs.map(p=>{const w={};new Function('window',fs.readFileSync(p,'utf8'))(w);return {p,w,wipe:0,prev:null,cov:[],pts:[],tested:0};});
let s=null,f={},lastT=null,back=0,n=0,markBack=0,lm={};
for(let i=1;i<raw.length;i++){if(!raw[i])continue;let r;try{r=JSON.parse(raw[i]);}catch{break;}
 if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}
 n++;const t=s.fut_trade_stamp_s;if(t<lastT)back++;lastT=t;
 const mk=f.nifty_breadth?.anchors?.marks||{};for(const k in mk){if(mk[k][1]<lm[k])markBack++;lm[k]=mk[k][1];}
 for(const m of mods){const b=f.nifty_breadth;if(b&&m.w.niftyBreadth?.[0]!==b)m.w.niftyBreadth=[b,...(m.w.niftyBreadth||[])].slice(0,3);
  const x=m.w.ApexLevels(s,'CE',{}).structure,rec=x.facts?.record;if(!rec)continue;
  if(Number.isFinite(rec.watch_s)){if(rec.watch_s<m.prev)m.wipe++;m.prev=rec.watch_s;}
  m.cov.push(15*x.quality);m.pts.push(Math.abs(.15*x.quality*(x.value||0)));if(rec.sup_level||rec.res_level)m.tested++;m.last=x;}
}
const q=(a,p)=>{a=[...a].sort((x,y)=>x-y);return +(a[Math.min(a.length-1,Math.floor(p*a.length))]||0).toFixed(2);};
console.log(name,'pubs',n,'fut stamp stepped back',back,'premium mark stamps back',markBack);
for(const m of mods){console.log(m.p.slice(-40),'restarts',m.wipe,'fut level tested',m.tested,'/',m.cov.length,'covered p25/50/75/95/max',[.25,.5,.75,.95,1].map(p=>q(m.cov,p)),'|pts| 50/95/max',[.5,.95,1].map(p=>q(m.pts,p)));}
const x=mods.at(-1).last;console.log(JSON.stringify(x.facts.badges.map(b=>b.text)));
