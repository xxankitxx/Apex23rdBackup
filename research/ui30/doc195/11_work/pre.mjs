// All inputs of a day, one short row for each publication, worked out once (temporary folder). Runs afterwards only read it.
import fs from 'node:fs'; import {Day} from './day.mjs';
const [,,dd,out]=process.argv, D=new Day(dd), c0=process.cpuUsage(), t0=Date.now();
const last=(a,x,k,i)=>{while(i+1<a.length&&a[i+1][k]<=x)i++;return i;};        // time only moves forward here
let ij=-1,ip=-1,ia=-1,ib=-1,isg=-1,cacheK='',cacheV=null,starts=D.starts.slice(); const lines=[]; const R2=x=>Math.round(x*100)/100;
for(const [i,t,race,halted,guard,key] of D.PUB){
  let start=0; if(starts.length&&t>=starts[0]-.001){starts.shift();start=1;}
  if(guard){lines.push(JSON.stringify([t,1,start]));continue;}
  ij=last(D.st,t,0,ij); const mid=race!==null&&race!==undefined, j=mid?race:ij; if(j<0||t<D.open)continue;
  const [rc,ltt,px,hi,lo,prev,ttq]=D.st[j]; isg=last(D.SIG,t,0,isg);
  const sp=D.price('NIFTY|SPOT',t),spot=sp?sp[0]:null,atm=Math.round(px/50)*50; ip=last(D.polls,t,1,ip); let W=null;
  if(ip>=0&&spot){const slot=Math.floor(spot/50)+(spot%50?.5:0),k=ip+'/'+atm+'/'+Math.round(spot/50)+'/'+slot;
    if(k!==cacheK){const rows=D.polls[ip][2]; let ce=null,pe=null; const c50=Math.round(spot/50)*50;
      for(const r of rows){if(Math.abs(r[0]-c50)>500)continue;if(r[0]>=spot&&r[1]>0&&(!ce||r[1]>ce[1]))ce=r;if(r[0]<=spot&&r[2]>0&&(!pe||r[2]>pe[2]))pe=r;}
      cacheK=k;cacheV=[D.walls(rows,spot,1).slice(0,4),D.walls(rows,spot,2).reverse().slice(0,4),[ce,pe].filter(Boolean)];}
    W=[...cacheV,+(t-D.polls[ip][1]).toFixed(1)];}
  ia=last(D.lines,t,1,ia); ib=last(D.books,t,1,ib);
  const L=ia>=0&&t-D.lines[ia][1]<=5?D.lines[ia]:null, K=ib>=0&&t-D.books[ib][1]<=3?ib:-1;
  const marks=[];for(const rr of ['CE','PE'])for(const n of [0,1,2,-1]){const q=D.price((atm+(rr==='CE'?-50:50)*n)+'|'+rr,t);marks.push(q&&q[2]<=4&&q[1]>=D.open?[q[0],+(t-q[1]).toFixed(2)]:0);}
  lines.push(JSON.stringify([t,0,start,key[0],key[1],px,hi||0,lo||0,prev,mid||t-rc<-1e-9?null:+(t-rc).toFixed(3),ltt,ttq,isg<0?null:D.SIG[isg][1],spot,sp?sp[2]:null,atm,W,L?[L[2],L[3],L[4],...L[5].map(x=>x[3]),...L[6].map(x=>x[3])]:null,K,marks]));
}
fs.writeFileSync(out,lines.join('\n')); fs.writeFileSync(out.replace('.jsonl','_books.json'),JSON.stringify(D.books));
const c=process.cpuUsage(c0); console.log(dd,'rows',lines.length,'cpu',((c.user+c.system)/1e6).toFixed(1),'wall',((Date.now()-t0)/1000).toFixed(1),'bytes',fs.statSync(out).size);
