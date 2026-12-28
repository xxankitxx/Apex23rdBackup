// Random attack. A made-up market swings round 25,000 for ten minutes while faults strike at random: silence, late and early stamps, trades
// delivered 6 to 9 s late, spells without a trade, half-written quotes, reconnects, guard pauses, a page that stops. The true tape is known,
// so three things can be checked without asking the chart's own rules:
//   A  no finished test may vanish            B  nothing unseen may be booked as a failure
//   C  no test may be settled over trades that stayed hidden from the chart for more than 6.5 s
// node fuzz.mjs <folder> <off|on> <runs> [clean]
import fs from 'node:fs'; import path from 'node:path';
import {HERE,Engine,at} from './sim.mjs';
const [,,dir,mode,runs,clean]=process.argv, LEN=600;
let code=fs.readFileSync(path.join(HERE,dir,'insight-levels.js'),'utf8');
const put=(a,b,must=true)=>{const n=code.split(a).length-1;if(n!==1&&(must||n))throw Error(n+' x '+a);code=code.replace(a,()=>b);};
put('levels.interrupt = pause;','levels.interrupt = pause; levels.__desks=desks;');
put('z.reactions.push({t:now, side, travel',"levels.__e('held',z,side,now,z.touch); z.reactions.push({t:now, side, travel");
put('z.fails.push({t:now, side, kind, speed:z.speed});',"levels.__e(kind,z,side,now,z.touch); z.fails.push({t:now, side, kind, speed:z.speed});");
put("z.fails.push({t:now, side:was, kind:'gap', speed:null});","levels.__e('gap',z,was,now,z.touch); z.fails.push({t:now, side:was, kind:'gap', speed:null});");
put('      d = {hard,soft,t:-1,','      if(d)levels.__w(d);\n      d = {hard,soft,t:-1,');
const rng=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
const KINDS=['silence','ahead','delayed','quiet','reconnect','age','guard','stop','chain'];
const total={runs:0,tests:0,held:0,erased:0,runsErased:0,gapFail:0,hiddenSettled:0,hiddenHeldWrong:0,byFault:{}}; const lists=[];
const S0=+(process.env.SEED0||0);
for(let seed=S0+1;seed<=S0+(+runs);seed++){
  const R=rng(seed*7919), T=at('2026-12-24','10:00:00'), e=new Engine({day:'2026-12-24'}), q=[], F=[], E=[]; let erased=0;
  const gauss=()=>Math.sqrt(-2*Math.log(1-R()))*Math.cos(2*Math.PI*R());
  if(!clean)for(let x=60;x<LEN-40;){x+=15+R()*40;const kind=KINDS[Math.floor(R()*KINDS.length)],n=kind==='chain'||kind==='age'?1:3+R()*22;F.push({kind,a:x,b:x+n,k:1+Math.floor(R()*9),add:6+R()*3});x+=n;}
  const inF=(kind,x)=>F.find(f=>f.kind===kind&&x>=f.a&&x<f.b);
  const tape=[]; let px=25000, lastS=0, lastP=25000;
  for(let i=0;i<LEN;i++){
    px+=2.6*gauss()-.035*(px-25000);
    if(R()<.85&&!inF('quiet',i)){
      const x=i+R()*.95, p=Math.round(px*10)/10, sec=T+Math.floor(x); tape.push([Math.floor(x),p,x]);
      const slow=inF('delayed',x), ahead=inF('ahead',x), hush=y=>inF('silence',y), arrive=x+.25+.25*R()+(slow?slow.add:0);
      const stamp=sec+(ahead?ahead.k:0), back=R()<.12?1+Math.floor(R()*2):0, ps=lastS, pp=lastP;
      if(!hush(arrive))q.push([T+arrive,()=>e.packet(T+arrive,stamp,p)]);
      // the quote packet that follows still carries an older trade now and then, as Breeze's does
      if(!hush(arrive+.5))q.push([T+arrive+.5,()=>back&&ps?e.packet(T+arrive+.5,ps,pp):e.quote(T+arrive+.5)]);
      lastS=stamp;lastP=p;
      const ch=inF('chain',x); if(ch&&!hush(arrive+.6))q.push([T+arrive+.55,()=>e.packet(T+arrive+.55,stamp-2,p)],[T+arrive+.6,()=>e.packet(T+arrive+.6,stamp-4,p)]);
    }else if(!inF('silence',i+.3))q.push([T+i+.3,()=>e.quote(T+i+.3)]);
  }
  for(const f of F){if(f.kind==='reconnect')q.push([T+f.a,()=>{e.reconnects++;}]);if(f.kind==='guard')q.push([T+f.a,()=>{e.blackout=true;}],[T+f.b,()=>{e.blackout=false;e.gaps++;}]);}
  q.sort((a,b)=>a[0]-b[0]);
  const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:mode==='on'}};new Function('window',code)(w);const L=w.ApexLevels;
  L.__e=(kind,z,side,t,from)=>E.push({kind,p:+z.p.toFixed(1),w:z.w,side,t,from});L.__w=d=>{erased+=d.zones.reduce((n,z)=>n+z.reactions.length+z.fails.length,0);};
  const sod=(T+19800)%86400, seenAt=[]; let last=0,stream='',i=0;
  for(let t=T+.6;t<T+LEN;t+=.45+.1*R()){
    while(i<q.length&&q[i][0]<=t)q[i++][1]();
    if(inF('stop',t-T))continue;
    if(e.blackout){if(last)L.interrupt();last=0;stream='';continue;}
    const k=e.reconnects+'/'+e.gaps; if(last&&t-last>4.5||stream&&k!==stream)L.interrupt(); stream=k;last=t;
    L(e.state(t,inF('age',t-T)?{fut_age:null}:{}),'CE',{});
    const d=L.__desks.get('FUT'); if(d)seenAt.push([t-T,d.t-sod]);
  }
  // when did the chart first get at or past each true second?
  const hidden=[]; let j=0; for(const [s,p] of tape){while(j<seenAt.length&&(seenAt[j][1]<s||seenAt[j][0]<s))j++;const when=j<seenAt.length?seenAt[j][0]:LEN+99;if(when-s>6.5&&when<=LEN)hidden.push([s,p]);}
  total.runs++; total.erased+=erased; if(erased)total.runsErased++;
  for(const x of E){
    if(x.kind==='gap'){total.gapFail++;continue;}
    total.tests++; if(x.kind==='held')total.held++;
    if(x.from===null)continue;
    const a=x.from-sod,b=x.t-sod,h=hidden.filter(([s])=>s>a&&s<b);
    if(h.length){if(process.env.TELL)console.log('seed',seed,x.kind,x.p,'visit',a,'to',b,'hidden',h.map(r=>r[0]+':'+r[1]).join(' '),'faults',JSON.stringify(F.filter(f=>f.b>a-10&&f.a<b+5)),'looks',seenAt.filter(r=>r[0]>a-1&&r[0]<b+2).filter((r,i,l)=>!i||r[1]!==l[i-1][1]).map(r=>r[0].toFixed(1)+'>'+r[1]).join(' '));total.hiddenSettled++;const f=F.find(f=>f.b>a&&f.a<b)?.kind;total.byFault[f]=(total.byFault[f]||0)+1;
      if(x.kind==='held'&&h.some(([,p])=>(x.p-p)*x.side>=2*x.w))total.hiddenHeldWrong++;}
  }
  lists.push(E.map(x=>[x.kind,x.p,x.side,x.t,x.from].join()).join(' '));
}
console.log(dir,mode,clean||'',JSON.stringify(total));
if(clean)fs.writeFileSync(path.join(HERE,`clean_${dir.replace('/','_')}_${mode}.txt`),lists.join('\n'));
