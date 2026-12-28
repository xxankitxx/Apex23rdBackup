'use strict';
// Step 2: ONE price shock on the calm baseline. Usage: node shock.cjs [main|attrib|armed|all]
const {run,NAMES,f}=require('./fixture.cjs');
const OFF=[-1,5,30,60,120];
const which=process.argv[2]||'all';
const pad=(s,n)=>String(s).padStart(n);
function show(title,opts,extra={}){
  const r=run(opts,[...OFF,...(extra.more||[])],extra),X=opts.X||0,sg=Math.sign(X)||1,b=r.at.get(-1);
  console.log('\n== '+title+'  (X '+(X>0?'+':'')+X+')');
  console.log('  t      fut     atm  strike | '+NAMES.map(n=>pad(n,7)).join(' ')+' |   net   cover  score  grade                  | moved with the shock (sum of row changes x sign)');
  for(const [off,a] of r.at){
    const d=a.points.map((p,j)=>(p-b.points[j])*sg);
    console.log('  '+pad((off>=0?'+':'')+off+'s',5)+' '+a.fut.toFixed(1)+' '+a.atm+' '+pad(a.strike,6)+' | '+a.points.map(p=>pad(f(p),7)).join(' ')+' | '+pad(f(a.net),6)+' '+pad(a.coverage.toFixed(1),6)+' '+pad(f(a.score,1),6)+'  '+a.grade.padEnd(22)+' | '+
      (off<0?'(before)':d.map(x=>pad(f(x,1),6)).join(' ')+'  total '+f(d.reduce((s,x)=>s+x,0),1)));
    if(extra.why&&off>=0)console.log('         why: '+a.why.map((t,j)=>a.quality[j]<b.quality[j]-1e-9?NAMES[j]+' q '+b.quality[j].toFixed(2)+'→'+a.quality[j].toFixed(2)+' ['+String(t).slice(0,48)+']':null).filter(Boolean).join(' · '));
  }
  // Whole window, every second: extremes of the directional change, coverage and grade.
  const win=r.all.filter(x=>x.off>=0&&x.off<=Math.max(...OFF));
  const tot=x=>x.points.reduce((s,p,j)=>s+(p-b.points[j])*sg,0);
  const best=win.reduce((m,x)=>tot(x)>tot(m)?x:m,win[0]),worst=win.reduce((m,x)=>tot(x)<tot(m)?x:m,win[0]);
  const lowc=win.reduce((m,x)=>x.coverage<m.coverage?x:m,win[0]);
  const rowMax=NAMES.map((_,j)=>Math.max(...win.map(x=>(x.points[j]-b.points[j])*sg)));
  const rowMin=NAMES.map((_,j)=>Math.min(...win.map(x=>(x.points[j]-b.points[j])*sg)));
  console.log('  window 0..120s: largest move with the shock '+f(tot(best),1)+' at +'+best.off+'s · largest against '+f(tot(worst),1)+' at +'+worst.off+'s · lowest coverage '+lowc.coverage.toFixed(1)+' at +'+lowc.off+'s (before '+b.coverage.toFixed(1)+')');
  console.log('  per row max with / max against: '+NAMES.map((n,j)=>n+' '+f(rowMax[j],1)+'/'+f(rowMin[j],1)).join(' · '));
  const grades=new Map();for(const x of win)grades.set(x.grade,(grades.get(x.grade)||0)+1);
  console.log('  grades seen (seconds): '+[...grades].map(([g,n])=>g+' '+n).join(' · ')+' · seconds with no score '+win.filter(x=>x.score===null).length+' · pending always '+win.every(x=>x.pending));
  return {r,b,best,worst,lowc,rowMax,rowMin,totAt:new Map([...r.at].map(([o,a])=>[o,tot(a)])),grades};
}
const summary=[];
if(which==='main'||which==='all'){
  console.log('######## A. The clean shock as specified: futures, spot, premiums (delta-consistent, IV unchanged), stocks in proportion,');
  console.log('######## quotes re-centred with the same sizes, volume rate unchanged, OI unchanged. Call reading at the ATM strike.');
  for(const X of [20,50,100,-20,-50,-100]){
    const o=show('Clean shock',{X},{why:true});
    summary.push([X,o]);
  }
  console.log('\n######## Table: points moved WITH the shock at +30 s, by row (call reading; a down shock counts falling points as "with")');
  console.log('  X      '+NAMES.map(n=>pad(n,8)).join('')+'   total   | peak total in 0..120s | lowest coverage');
  for(const [X,o] of summary){
    const a=o.r.at.get(30),sg=Math.sign(X);
    const d=a.points.map((p,j)=>(p-o.b.points[j])*sg);
    console.log('  '+pad((X>0?'+':'')+X,5)+'  '+d.map(x=>pad(f(x,1),8)).join('')+'  '+pad(f(d.reduce((s,x)=>s+x,0),1),6)+'   | '+pad(f(o.totAt.get(5),1),5)+' at +5s, peak '+f(o.best.points.reduce((s,p,j)=>s+(p-o.b.points[j])*sg,0),1)+' at +'+o.best.off+'s | '+o.lowc.coverage.toFixed(1));
  }
}
if(which==='attrib'||which==='all'){
  console.log('\n######## B. Attribution: which input carries which row. X = +50 unless said.');
  show('B1 only futures and spot move (premiums, stocks, ATM band as the futures dictate)',{X:50,opt:false,stk:false});
  show('B1b only futures and spot move, ATM band frozen',{X:50,opt:false,stk:false,atm:false});
  show('B2 only option premiums move (futures, spot, stocks still)',{X:50,fut:false,stk:false});
  show('B3 only the stocks move',{X:50,fut:false,opt:false});
  show('B4 clean shock, stocks trail by 60 s',{X:50,stkLag:60},{more:[180]});
  show('B5 clean shock, ATM band frozen at 25000',{X:50,atm:false});
  show('B6 clean shock, AVWAP lines far from price (futures 80 pts, options Rs 60)',{X:50,lineD:80,optD:60});
  show('B7 clean shock, skewed smile fixed on the strike',{X:50,smile:'strike'});
  show('B8 clean shock, skewed smile travelling with the futures',{X:50,smile:'money'});
  show('B8b +20, skewed smile travelling with the futures',{X:20,smile:'money'});
  show('B9 clean shock, user keeps the 25000 strike selected',{X:50},{selected:25000});
  show('B10 clean shock +20, stocks with larger own drift (usual move larger)',{X:20,noise:.15});
  show('B11 NOT clean: book also leans with the shock for 3 s (imbalance +0.5 calls and futures, -0.5 puts)',{X:50,tilt:.5});
  show('B11b NOT clean: same lean, +20 (ATM does not move)',{X:20,tilt:.5});
  show('B11c NOT clean: lean only, no price move at all',{X:0,tilt:.5});
  show('B12 +50 arriving over 30 s instead of 3 s',{X:50,ramp:30});
}
if(which==='armed'||which==='all'){
  console.log('\n######## C. Can one shock make a directional grade? A chart-confirmed call setup (15m/5m/1m) already stands at 10:21.');
  show('C0 armed, no shock',{X:0,armed:true});
  for(const X of [20,50,100,-50])show('C1 armed + clean shock',{X,armed:true});
  show('C2 armed + shock + book lean (NOT clean)',{X:20,armed:true,tilt:.5});
  show('C3 armed + shock + book lean (NOT clean)',{X:50,armed:true,tilt:.5});
  show('C4 NOT armed + shock + book lean (NOT clean)',{X:50,tilt:.5});
}
if(which==='lag'||which==='all'){
  console.log('\n######## D. Option quotes trail the futures by 2 s (everything else clean). IV is backed out of premium and published futures.');
  show('D1 options trail 2 s',{X:20,optLag:2},{why:true});
  show('D2 options trail 2 s',{X:50,optLag:2},{why:true});
  show('D3 options trail 5 s',{X:20,optLag:5},{why:true});
}
