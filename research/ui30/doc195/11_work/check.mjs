// Does my rebuild give what the page recorded? Repair off, every saved row with a breakdown.
import {Day} from './day.mjs'; import {load,quant} from './lib.mjs';
const dd=process.argv[2], D=new Day(dd), t0=Date.now(); let n=0,q=0; const c={}; const add=(k,ok)=>{(c[k]??=[0,0])[0]+=ok?1:0;c[k][1]++;}; const dc=[],pts=[],ex=[];
D.play(()=>load('orig/insight-levels.js'),(r,s,page,t,ev)=>{
  if(!r)return;n++;const v=ev?.[13];if(!v||ev[8])return;q++;const f=r.facts?.record||{};
  add('future usable',Number.isFinite(f.watch_s)===Number.isFinite(v.watch_s));
  if(Number.isFinite(f.watch_s)&&Number.isFinite(v.watch_s)){add('watch',f.watch_s===v.watch_s);add('gaps',f.gaps===v.gaps);dc.push(f.candidates-v.candidates);add('candidates equal',f.candidates===v.candidates);
    add('next level within 0.5',v.room_level==null?f.room_level==null:f.room_level!=null&&Math.abs(f.room_level-v.room_level)<=.5);add('next level within 3',v.room_level==null?f.room_level==null:f.room_level!=null&&Math.abs(f.room_level-v.room_level)<=3);
    if(v.sup_level!=null||v.res_level!=null){add('tested support same',(f.sup_level==null)===(v.sup_level==null)&&(v.sup_level==null||Math.abs(f.sup_level-v.sup_level)<=.5));add('tested resistance same',(f.res_level==null)===(v.res_level==null)&&(v.res_level==null||Math.abs(f.res_level-v.res_level)<=.5));}
    else add('neither tested, both agree',f.sup_level==null&&f.res_level==null);}
  dc;add('premiums tested equal',(f.premiums_tested??null)===(v.premiums_tested??null));if((f.premiums_tested??null)!==(v.premiums_tested??null)&&ex.length<6)ex.push([s.now,f.premiums_tested,v.premiums_tested]);
  if(ev[12]&&Number.isFinite(ev[12][3]))pts.push([.15*r.quality*(r.value||0)*(ev[11][1]==='PE'?-1:1),ev[12][3]]);
});
console.log(dd,'publications',n,'compared rows',q,((Date.now()-t0)/1000).toFixed(1)+'s');
for(const [k,[a,b]] of Object.entries(c))console.log('  ',k.padEnd(30),a,'of',b,(100*a/b).toFixed(1)+'%');
console.log('   candidates, mine minus recorded: 10/50/90 %',[.1,.5,.9].map(p=>quant(dc,p)),ex.slice(0,4));
const m=a=>a.reduce((x,y)=>x+y,0)/a.length,X=pts.map(p=>p[0]),Y=pts.map(p=>p[1]),mx=m(X),my=m(Y);console.log('   points: correlation',(m(pts.map(([a,b])=>(a-mx)*(b-my)))/Math.sqrt(m(X.map(a=>(a-mx)**2))*m(Y.map(b=>(b-my)**2)))).toFixed(3),'middle size mine',quant(X.map(Math.abs),.5).toFixed(3),'recorded',quant(Y.map(Math.abs),.5).toFixed(3));
