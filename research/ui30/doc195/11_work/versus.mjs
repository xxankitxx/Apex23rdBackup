// The switch on against off, same market: what changes in the levels and in the futures part of the points (nine of the row's fifteen)?
//   node versus.mjs <day> <file with the switch> <switches off> <switches on> [from] [to] [mode]
import {input,loadLean,play} from './lean.mjs'; import {at,quant} from './lib.mjs';
const [,,dd,file,A,Bs,from,to,mode]=process.argv, I=input(dd), c0=process.cpuUsage(); let B=null;
const pts=r=>r?.15*(r.quality||0)*(r.value||0):0;let n=0,tested=0,moved=0,flip=0,one=0,big=0;const dp=[],size=[[],[]],T=[[0,0],[0,0]],born=[new Set(),new Set()],zones=[0,0],life=[{},{}],end=[[],[]];let prev=null;const far=[],F=[[],[]];
const m=+(mode||1);
play(I,()=>{const b=B=loadLean(file,{sw:JSON.parse(Bs),mode:m}),a=loadLean(file,{sw:JSON.parse(A),mode:m}),stop=a.L.interrupt;a.L.interrupt=()=>{stop();b.L.interrupt();};return a;},(r,p,t,why,row,x)=>{
  if(why)return;const q=B.L.__structure(x.s,'CE',x.now,x.src,x.more);if(!r.d||!q.d)return;n++;const step=prev?Math.min(4.5,t-prev):0;prev=t;
  [r.d,q.d].forEach((d,i)=>{if(d.sup||d.res)T[i][0]+=step;if(d.sup&&d.res)T[i][1]+=step;zones[i]+=d.zones.length;for(const z of d.zones)born[i].add(z);
    const pair=d.sup&&d.res?d.sup.z.id+'/'+d.res.z.id:null;if(pair!==life[i].p){if(life[i].p)end[i].push(t-life[i].t);life[i]={p:pair,t};}});
  const a=[r.d.sup?.z.p??null,r.d.res?.z.p??null],b=[q.d.sup?.z.p??null,q.d.res?.z.p??null];if(a.some((u,i)=>u===null||b[i]===null?u!==b[i]:Math.abs(u-b[i])>.05))tested++;
  a.forEach((u,i)=>{if(u!==null&&b[i]!==null)far.push(Math.abs(u-b[i]));});[r.d,q.d].forEach((d,i)=>{for(const z of d.zones){for(const x of z.reactions)F[i][0]=(F[i][0]||new Set()).add(x);for(const x of z.fails)F[i][x.kind==='timeout'?2:1]=(F[i][x.kind==='timeout'?2:1]||new Set()).add(x);}});
  const u=pts(r),v=pts(q),d=Math.abs(u-v);dp.push(d);size[0].push(Math.abs(u));size[1].push(Math.abs(v));if(d>=.5)moved++;if(d>=1)one++;if(d>=2)big++;if(u*v<0&&Math.min(Math.abs(u),Math.abs(v))>=.2)flip++;
},{from:from?at(I.day,from):0,to:to?at(I.day,to):Infinity});
const c=process.cpuUsage(c0),pc=x=>(100*x/n).toFixed(1)+'%',tot=x=>x.toFixed(0);
console.log(dd,from||'',to||'',file,'mode',m,'n',n,'| tested level differs',pc(tested),'| points differ by 0.5 / 1 / 2 or more',pc(moved),pc(one),pc(big),'| other sign',pc(flip),'| difference 50/90/99/100 %',[.5,.9,.99,1].map(q=>quant(dp,q).toFixed(2)).join(' '),'| same side, how far apart, points 25/50/75/90 %',[.25,.5,.75,.9].map(q=>quant(far,q).toFixed(1)).join(' '),'| cpu',((c.user+c.system)/1e6).toFixed(0));
[0,1].forEach(i=>console.log('   ',i?'on ':'off','levels made',born[i].size,'on the chart',(zones[i]/n).toFixed(1),'| seconds with a tested level',tot(T[i][0]),'with both',tot(T[i][1]),'| pair ended',end[i].length,'middle life',quant(end[i],.5)?.toFixed(1),'| tests held / broke / no answer',[0,1,2].map(k=>F[i][k]?.size||0).join(' / '),'| middle size of the points',quant(size[i],.5).toFixed(2)));
