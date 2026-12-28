import fs from 'node:fs';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';
const mk=dir=>{const w={ApexLevels:{cross:()=>null,source:()=>null},niftyBreadth:[]};for(const f of ['stocks','flows','research'])new Function('window',fs.readFileSync(dir+`/insight-${f}.js`,'utf8'))(w);return w;};
const A=mk('D:/ApexOptions/apex/static'),B=mk('D:/ApexOptions/research/ui30/doc194/08_work/fix/apex/static');
const name=process.argv[2],side=process.argv[3],K=Number(process.argv[4]),T=`D:/ApexOptions/research/ui30/rig/tape/${name}/`,head=JSON.parse(fs.readFileSync(T+'head.json','utf8'));
let s,f={},last=0,n=0,diff=0,sw=[0,0],pf=[],H=[],m={n:0,roll:0,kyle:0,neg:0,flip:0},pk=null;const F=[{},{}];
for(const mi of head.minutes.slice(0,10))for(const l of zlib.gunzipSync(fs.readFileSync(T+mi[1]+'.gz')).toString('utf8').split('\n').filter(Boolean)){
  const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(r.f)for(const k in r.f)f[k]=patch(f[k],r.f[k]);
  if(!s?.published_s||s.published_s-last<1)continue;last=s.published_s;
  const z={...s,pos:null},pk1=JSON.parse(JSON.stringify(f.nifty_breadth??null));A.niftyBreadth=B.niftyBreadth=pk1?[pk1]:[];
  const a=A.ApexStocks(z,side),b=B.ApexStocks(z,side),x=A.ApexFlows(z,side,{strike:K,qty:845}).flow,y=B.ApexFlows(z,side,{strike:K,qty:845}).flow;n++;
  if(a.value!==b.value||a.quality!==b.quality||x.value!==y.value||x.quality!==y.quality)diff++;
  [b.face,y.face].forEach((t,i)=>{F[i][t]=(F[i][t]||0)+1;if(t!==pf[i])sw[i]++;pf[i]=t;});
  H.push({t:last,px:s.fut_ltp,vol:s.fut_book?.ttq,bid:s.fut_bid,ask:s.fut_ask,quoteAt:last-s.fut_age});if(H.length>200)H.shift();
  if(H.length>95){const q=A.ApexResearch.micro({t:last},H);m.n++;if(q.roll!=null)m.roll++;const k=q.lambdaMid??q.lambda;if(k!=null){m.kyle++;if(k<0)m.neg++;if(pk!=null&&k*pk<0)m.flip++;pk=k;}}
}
const top=o=>Object.entries(o).sort((a,b)=>b[1]-a[1]).slice(0,9);
console.log(name,'n',n,'score differences',diff,'text changes stocks/queue',sw,'\n',JSON.stringify(top(F[0])),'\n',JSON.stringify(top(F[1])),'\n micro',m);
