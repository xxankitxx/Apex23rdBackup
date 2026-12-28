// One chart of the support-and-resistance row, a whole session, on the page's own observe(). Charts do not touch each other, so each is run alone.
// node chart.mjs <data folder> <day> <chart FUT or 25400CE,25350CE,...> <repair 0|1> <sources base|more> <width live|3> <out file>
import fs from 'node:fs'; import path from 'node:path'; import {load,ist} from './rig.mjs';
const [,,W,day,charts,rep,src,widthMode,out]=process.argv, TAU=900, t0=Date.now();
const w=load(rep==='1','insight-levels.probe.js'), L=w.ApexLevels;
const meta=JSON.parse(fs.readFileSync(path.join(W,`px_${day}.json`))), buf=fs.readFileSync(path.join(W,`px_${day}.f32`));
const A=new Float32Array(buf.buffer,buf.byteOffset,buf.length/4), N=meta.n, at=(k,f,i)=>A[(k*2+f)*N+i], spotK=meta.keys.indexOf('NIFTY|SPOT');
const sig=JSON.parse(fs.readFileSync(path.join(W,`sigma_${day}.json`)));
const ev=fs.readFileSync(path.join(W,`fut_${day}.jsonl`),'utf8').split('\n').filter(Boolean).map(JSON.parse), P=ev.filter(r=>r[0]==='p'), C=ev.filter(r=>r[0]==='c');
const open=Date.parse(day+'T09:15:00+05:30')/1000, end=open+6.25*3600, w0='2026-12-29';
// The document's block written from its text: tests as [time, side, travel in widths, delay] and [time, side, kind].
function mine(T,side,t,dist,zw){
  let H=0,F=0,O=0,n=0,sum=0,last=-Infinity; const e=x=>Math.exp(-(t-x)/TAU);
  for(const r of T.r) if(r[1]===side){ H+=e(r[0]); n++; sum+=.35*Math.min(r[2]/6,1)+.2/(1+r[3]/45); last=r[0]; }
  for(const f of T.f) if(f[1]===side){ if(f[2]==='timeout')O+=e(f[0]); else F+=e(f[0]); }
  const m=H+F+.5*O, D=m?1-Math.pow(.5,m):0; if(!n)return {D,S:null};
  return {D,S:100*(.2+.25*Math.min(n/3,1)+sum/n)*Math.exp(-(t-last)/TAU)*H/m/(1+dist/(6*zw))};
}
const snap=z=>({r:z.reactions.map(r=>[r.t,r.side,r.travel,r.delay]),f:z.fails.map(f=>[f.t,f.side,f.kind])});
const mark=(T,s)=>T.r.filter(r=>r[1]===s).length+'/'+T.f.filter(r=>r[1]===s).length+'/'+Math.max(0,...T.r.filter(r=>r[1]===s).map(r=>r[0]),...T.f.filter(r=>r[1]===s).map(r=>r[0]));
const keys=charts.split(','), K=new Map(keys.filter(k=>k!=='FUT').map(k=>[k.slice(0,-2)+'|'+k.slice(-2),meta.keys.indexOf(k.slice(0,-2)+'|'+k.slice(-2))]));
// levelByTest: another level counts now because a test ended this very second
const move={age:0,distance:0,tests:0,level:0,levelByTest:0}; let checked=0,wrong=0,changed=0,quietChange=0,secs=0; const prev=new Map(), lines=[];
let i=0,h=null,recv=0,c=-1,si=0,sigma=null,vN=0,vD=0,lastQ=null;
for(let t=open+2;t<end;t++){
  for(;i<P.length&&P[i][1]<=t+.5;i++){ const e=P[i]; if(e[6]<open)continue; const ok=!h||!(e[6]<h.ltt-2); recv=e[1];
    if(lastQ!==null&&e[5]>lastQ){vN+=e[2]*(e[5]-lastQ);vD+=e[5]-lastQ;} if(e[5]>0)lastQ=Math.max(lastQ??0,e[5]);
    if(ok)h={ltp:e[2],hi:e[3],lo:e[4],ltt:e[6],prev:e[7],ttq:Math.max(e[5],h?.ttq||0)}; else h.ttq=Math.max(h.ttq,e[5]); }
  while(c+1<C.length&&C[c+1][1]<=t+.5)c++;
  while(si<sig.length&&sig[si][0]<=t+1){sigma=sig[si][1];si++;}
  if(!h||t-recv>60)continue;
  const k=t-meta.base, p=t+.5, now=33300+(t-open), atm=Math.round(h.ltp/50)*50;
  const s={mode:'live',now:ist(t),published_s:p,w0,reconnects:0,blackout:{gaps_today:0},fut_ltp:h.ltp,fut_hi:h.hi||undefined,fut_lo:h.lo||undefined,fut_prev:h.prev,fut:h.ltp,
    fut_age:Math.max(0,p-recv),fut_book:{ttq:h.ttq},domino:widthMode==='live'&&sigma?{sigma15:sigma}:undefined,spot:at(spotK,0,k)||undefined};
  if(src==='more'&&c>=0){ s.chain=Object.entries(C[c][3]).map(([x,v])=>[+x,...v]).sort((x,y)=>x[0]-y[0]); s.chain_expiry=C[c][2]; s.pressure={chain_age:p-C[c][1],walls_up:[],walls_dn:[]}; }
  let ce=0,cov=0,tests=0,detail=null,event=0,before=0,after=0;
  const look=(id,d,wt,own)=>{
    for(const [z,sd] of [[d.sup,1],[d.res,-1]]){
      const key=id+sd, was=prev.get(key), scale=own*sd*.15*wt/2;
      const fresh=v=>v&&[...v.reactions,...v.fails].some(r=>r.t===d.t);
      if(!z){ if(was){move[fresh(was.z)?'levelByTest':'level']+=Math.abs(was.c);event++;prev.delete(key);} continue; }
      const T=snap(z.z), m=mine(T,sd,d.t,Math.abs(d.px-z.z.p),z.z.w), mk=mark(T,sd); checked++;
      if(m.S===null||Math.abs(m.D-z.depth)>1e-9||Math.round(m.S)!==z.strength)wrong++;
      const c1=scale*m.D*m.S; ce+=scale*z.depth*z.strength; cov+=15*wt/2*z.depth; tests+=z.count+z.failed+z.stalled;
      if(was&&was.id===z.z.id){ if(d.t>was.t){
          const a0=mine(was.T,sd,d.t,was.dist,z.z.w), b0=mine(was.T,sd,d.t,Math.abs(d.px-z.z.p),z.z.w), ca=a0.S===null?0:scale*a0.D*a0.S, cb=b0.S===null?0:scale*b0.D*b0.S;
          move.age+=Math.abs(ca-was.c); move.distance+=Math.abs(cb-ca); move.tests+=Math.abs(c1-cb); if(mk!==was.mk)event++; } }
      else { move[fresh(z.z)||fresh(was?.z)?'levelByTest':'level']+=Math.abs(c1-(was?was.c:0)); event++; }
      prev.set(key,{z:z.z,id:z.z.id,t:d.t,dist:Math.abs(d.px-z.z.p),T,c:c1,mk});
    } };
  let any=false;
  if(keys.includes('FUT')){
    const stale=p-h.ltt>5&&!(rep==='1');             // the page pauses the futures reading when the last trade is over five seconds old; levels survive with the repair
    if(p-h.ltt<=5){ const d=L.observe(s,now-Math.max(rep==='1'?0:-Infinity,t-h.ltt),h.ltp,'FUT',{heard:rep==='1',lines:src==='more'&&vD>0?[vN/vD,null,null]:[null,null,null],pivots:[]}); any=true; look('FUT',d,.6,1);
      const f=z=>z?[z.z.p,z.z.id,z.count,z.failed,z.stalled,z.strength,+z.depth.toFixed(4),+z.distance.toFixed(2),z.last]:null, u=v=>v?[v.z.p,+v.distance.toFixed(2),v.count,v.failed+v.stalled,v.z.id]:null;
      detail=[h.ltp,f(d.sup),f(d.res),u(d.up),u(d.down),d.w,d.gaps]; }
    else if(stale){ const idle=L.desks.get('FUT'); if(idle)idle.hold=true; }
  }
  for(const [id,x] of K){ const strike=+id.split('|')[0], rr=id.split('|')[1], step=rr==='CE'?(atm-strike)/50:(strike-atm)/50; if(x<0||![0,1,2,-1].includes(step))continue;
    const px=at(x,0,k), ag=at(x,1,k); if(!(px>0&&ag>=0&&ag<=5))continue; any=true;
    const d=L.observe(s,now-ag,+px.toFixed(2),id); if(d.sup||d.res)look(id,d,.05,rr==='CE'?1:-1); }
  if(!any)continue; secs++;
  const txt=ce.toFixed(2); if(lines.length&&txt!==lines.last){changed++; if(!event)quietChange++;} lines.last=txt;
  lines.push(JSON.stringify([t,+ce.toFixed(5),+cov.toFixed(4),tests,event,...(detail||[])]));
}
fs.writeFileSync(out,lines.join('\n'));
const S=Object.values(move).reduce((a,b)=>a+b,0);
console.log(day,charts,'repair',rep,src,'width',widthMode,'| seconds',secs,((Date.now()-t0)/1000).toFixed(0)+'s | my formula against the page:',checked,'levels,',wrong,'differ');
console.log('  movement by cause',Object.fromEntries(Object.entries(move).map(([a,b])=>[a,(100*b/S).toFixed(1)+'%'])),'total',S.toFixed(1),'points | two-decimal number changed in',(100*changed/secs).toFixed(1)+'% of seconds,',(100*quietChange/changed).toFixed(1)+'% of the changes without a new test or level');
