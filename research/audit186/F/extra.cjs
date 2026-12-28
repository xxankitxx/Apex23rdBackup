'use strict';
// Step 3: worst cases, the option-quote lag, shock from the edge of the range, and what S/R and the put reading do.
const {run,NAMES,f}=require('./fixture.cjs');
const pad=(s,n)=>String(s).padStart(n);
function line(title,opts,extra={}){
  const r=run(opts,[-1,5,30,60,120],extra),X=opts.X||0,sg=Math.sign(X)||1,b=r.at.get(-1);
  const win=r.all.filter(x=>x.off>=0&&x.off<=120),tot=x=>x.points.reduce((s,p,j)=>s+(p-b.points[j])*sg,0);
  const best=win.reduce((m,x)=>tot(x)>tot(m)?x:m,win[0]);
  const g=new Map();for(const x of win)g.set(x.grade,(g.get(x.grade)||0)+1);
  console.log('\n== '+title);
  console.log('  before: '+b.points.map((p,j)=>NAMES[j]+' '+f(p,1)).join(' · ')+' | net '+f(b.net,1)+' cover '+b.coverage.toFixed(1)+' '+b.grade+' pending '+b.pending);
  for(const off of [5,30,60,120]){const a=r.at.get(off),d=a.points.map((p,j)=>(p-b.points[j])*sg);
    console.log('  '+pad('+'+off+'s',6)+': '+a.points.map((p,j)=>NAMES[j]+' '+f(p,1)).join(' · ')+' | net '+f(a.net,1)+' lo '+f(a.lo,1)+' cover '+a.coverage.toFixed(1)+' '+a.grade+' | moved with '+f(d.reduce((s,x)=>s+x,0),1));}
  console.log('  peak moved-with '+f(tot(best),1)+' at +'+best.off+'s (net '+f(best.net,1)+', lo '+f(best.lo,1)+', cover '+best.coverage.toFixed(1)+', '+best.grade+') · row peaks '+
    NAMES.map((n,j)=>n+' '+f(Math.max(...win.map(x=>(x.points[j]-b.points[j])*sg)),1)+'/'+f(Math.min(...win.map(x=>(x.points[j]-b.points[j])*sg)),1)).join(' · '));
  console.log('  grades (seconds of 121): '+[...g].map(([k,n])=>k+' '+n).join(' · ')+' · directional seconds at offsets '+(win.filter(x=>/supported/.test(x.grade)).map(x=>'+'+x.off).join(',')||'none'));
  return r;
}
const which=process.argv[2]||'all';
if(which==='worst'||which==='all'){
  console.log('######## E. Worst cases. "Clean" unless marked.');
  line('E1 clean +50 from a baseline whose AVWAP lines all sit just above price (row starts fully against the call)',{X:50,against:true});
  line('E2 clean +20, shock starts at the top of the range, under the tested resistance',{X:20,S:1335});
  line('E3 clean -20, shock starts at the top of the range',{X:-20,S:1335});
  line('E4 clean +20, shock starts at the bottom of the range, on the tested support',{X:20,S:1365});
  line('E5 NOT clean: +20, book leans 0.5 and STAYS leaned',{X:20,tilt:.5,tiltSecs:9999});
  line('E6 NOT clean: +20, book leans fully (1.0) and stays',{X:20,tilt:1,tiltSecs:9999});
  line('E7 NOT clean: armed call setup, +20, book leans 0.5 and stays',{X:20,armed:true,tilt:.5,tiltSecs:9999});
  line('E8 NOT clean: armed call setup, +20, book leans fully and stays',{X:20,armed:true,tilt:1,tiltSecs:9999});
  line('E9 NOT clean: NOT armed, +20, book leans fully and stays',{X:20,tilt:1,tiltSecs:9999});
  line('E10 NOT clean: armed call setup, +50 (ATM band moves), book leans fully and stays',{X:50,armed:true,tilt:1,tiltSecs:9999});
}
if(which==='lag'||which==='all'){
  console.log('\n######## D. Option quotes trail the futures (everything else clean). IV is backed out of premium and the published futures.');
  line('D1 options trail 2 s, +20',{X:20,optLag:2});
  line('D2 options trail 2 s, +50',{X:50,optLag:2});
  line('D3 options trail 5 s, +20',{X:20,optLag:5});
  line('D4 options trail 5 s, -20',{X:-20,optLag:5});
}
if(which==='detail'||which==='all'){
  console.log('\n######## F. Detail: what S/R, sellers and the queue say before and after a clean +20 and +100, and the put reading.');
  for(const X of [20,100]){
    const r=run({X},[-1,5,30],{trace:true});
    for(const off of [-1,5,30]){
      const a=r.at.get(off),sr=a.rows[4],fu=sr.reactions?.FUT;
      console.log(`X ${X} t${off>=0?'+':''}${off}s S/R value ${f(sr.value,1)} q ${sr.quality.toFixed(3)} scope "${sr.scope}" sup ${fu?.support?fu.support.level.toFixed(1)+' str '+fu.support.strength+' held '+fu.support.count+' failed '+fu.support.failed:'none'} | res ${fu?.resistance?fu.resistance.level.toFixed(1)+' str '+fu.resistance.strength+' held '+fu.resistance.count+' failed '+fu.resistance.failed:'none'}`);
      console.log('      S/R reason: '+sr.reason);
      console.log('      queue: q '+a.rows[2].quality.toFixed(2)+' '+a.rows[2].scope+' · '+String(a.rows[2].detail).slice(0,150));
      console.log('      sellers: q '+a.rows[5].quality.toFixed(2)+' '+(a.rows[5].scope||a.rows[5].reason)+' · '+String(a.rows[5].items?.[0]||'').slice(0,120));
      console.log('      grade '+a.grade+' score '+f(a.score,1)+' essential '+a.essential+' | PUT at ATM: points '+a.other.points.map(p=>f(p,1)).join(' ')+' net '+f(a.other.net,1)+' '+a.other.grade);
    }
  }
}
