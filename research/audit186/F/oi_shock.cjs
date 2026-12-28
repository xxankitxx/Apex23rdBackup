'use strict';
// Step 2: ONE price shock on the calm baseline. Usage: node shock.cjs [main|attrib|armed|all]
const {run,NAMES,f}=require('./fixture_oi.cjs');
const OFF=[-1,5,30,60,120,200,290];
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

// Follow-up: the same clean +50 shock, with open interest ALSO changing after it (the one case the first run left out).
show('Clean +50, OI unchanged (control, larger base OI)',{X:50},{});
show('Clean +50, call OI falls 2% a poll (short covering with a rising premium)',{X:50,oiCE:-.02},{});
show('Clean +50, call OI rises 2% a poll (new call positions with a rising premium)',{X:50,oiCE:.02},{});
show('Clean +50, put OI rises 2% a poll, call OI falls 2%',{X:50,oiCE:-.02,oiPE:.02},{});
show('No shock, call OI falls 2% a poll',{X:0,oiCE:-.02},{});
