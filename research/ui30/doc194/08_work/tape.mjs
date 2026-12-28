// real insight-stocks/flows/research on the rig's recorded publications. node tape.mjs NAME [staticDir]
import fs from 'node:fs';import zlib from 'node:zlib';import vm from 'node:vm';import path from 'node:path';
import {patch} from '../../rig/patch.mjs';
const name=process.argv[2],dir=process.argv[3]||'D:/ApexOptions/apex/static';
const w={ApexLevels:{cross:()=>null,source:()=>null},niftyBreadth:[]};w.window=w;
for(const f of ['stocks','flows','research'])vm.runInNewContext(fs.readFileSync(path.join(dir,`insight-${f}.js`),'utf8'),{window:w});
let src=fs.readFileSync(path.join(dir,'insight-flows.js'),'utf8').replace("const response=(r, old, future)","window.__judge=judge;const response=(r, old, future)");
vm.runInNewContext(src,{window:w});
const T=`D:/ApexOptions/research/ui30/rig/tape/${name}/`,head=JSON.parse(fs.readFileSync(T+'head.json','utf8'));
const lines=head.minutes.slice(0,Number(process.argv[4]||99)).flatMap(m=>zlib.gunzipSync(fs.readFileSync(T+m[1]+'.gz')).toString('utf8').split('\n').filter(Boolean));
let s,f={};const hist=new Map(),o={n:0,scored:[],w:[],top3:[],over50:0,lead:{},heavyMiss:0,missNames:{},pairs:0,credited:0,unexp:0,unexp_kind:{},grow:0,qloss:0,qlossUn:0,fut:0,futUn:0,futGrow:0,ex:[],anti:0,pts:[]};
let last=0;
const TOP=['HDFCBANK','ICICIBANK','RELIANCE'];
for(const l of lines){const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(r.f)for(const k in r.f)f[k]=patch(f[k],r.f[k]);
  if(!s?.published_s||s.published_s-last<1)continue;last=s.published_s;
  if(f.nifty_breadth)w.niftyBreadth=[JSON.parse(JSON.stringify(f.nifty_breadth))];
  const a=w.ApexStocks(s,'CE'),b=w.ApexStocks(s,'PE');
  if(a.attribution?.length){o.n++;
    if(Math.abs(a.value+b.value)>1e-9)o.anti++;
    const g=a.attribution.map(x=>Math.abs(x.net)).sort((x,y)=>y-x),t=g.reduce((x,y)=>x+y,0);
    const c=t?100*(g[0]+g[1]+g[2])/t:0;o.top3.push(c);if(c>50)o.over50++;o.scored.push(g.length);o.w.push(a.facts.record.w_1m);o.pts.push(a.facts.record.pts);
    const have=new Set(a.attribution.map(x=>x.sym));for(const n of TOP)if(!have.has(n)){o.missNames[n]=(o.missNames[n]||0)+1;}
    const k=a.attribution[0].sym;o.lead[k]=(o.lead[k]||0)+1;}
  const now=new Map((s.heroes||[]).filter(Boolean).map(h=>[h.strike+h.rr,h]));
  const fb=s.fut_book;if(fb)now.set('FUT',{bid:s.fut_bid,ask:s.fut_ask,age_s:s.fut_age,ttq:fb.ttq,depth_age_s:s.fut_depth_age_s,imb_o:fb.imb_o,imb_q:fb.imb_q,sbo:fb.sbo,sso:fb.sso,sb:fb.sb,ss:fb.ss,cls_b:fb.bid_cls,cls_s:fb.ask_cls,cls_bo:fb.bid_ord_cls,cls_so:fb.ask_ord_cls});
  hist.set(Math.round(last),now);const old=hist.get(Math.round(last)-10);if(!old)continue;
  for(const [k,q] of now){const p=old.get(k);if(!p)continue;const j=w.__judge(q,p,k==='FUT');if(j.x==null)continue;const F=k==='FUT';
    if(!F)o.pairs++;else o.fut++;
    if(j.dBid==null||!j.dv)continue;
    const loss=j.dBid<0?-j.dBid:0,big=loss>=.3*p.sb;
    if(!F&&big){o.qloss++;if(j.dv<.25*loss)o.qlossUn++;}
    if(!j.x)continue;if(!F)o.credited++;
    const drop=j.x>0?-j.dAsk:-j.dBid;
    if(drop<=0){F?o.futGrow++:o.grow++;}
    else if(j.dv<.25*drop){F?o.futUn++:o.unexp++;if(o.ex.length<6)o.ex.push([k,Math.round(last),j.kind,+j.x.toFixed(1),j.dBid,j.dAsk,j.dv,j.cls]);}
  }}
const med=a=>{a=a.slice().sort((x,y)=>x-y);return a.length?[a[a.length>>1],a[Math.floor(.9*a.length)],a[0],a.at(-1)].map(x=>+x.toFixed(2)):null};
for(const k of ['scored','w','top3','pts'])o[k]=med(o[k]);
o.futFields=s.fut_book;console.log(name,JSON.stringify(head).slice(0,200));console.log(JSON.stringify(o,null,1));
