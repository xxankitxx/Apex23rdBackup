// K3: node compare2.mjs FILE...  -> the places compare.mjs did not cover, from the cached answers
import fs from 'node:fs';import {load,hh,n,rsn} from './q.mjs';
const T0=Number(process.env.FROM||0),SHOW=Number(process.env.SHOW||4);
const span=s=>{s=Math.max(0,Math.floor(s));return s<60?s+'s':s<3600?Math.floor(s/60)+'m '+String(s%60).padStart(2,'0')+'s':Math.floor(s/3600)+'h '+String(Math.floor(s/60)%60).padStart(2,'0')+'m';};
const DAY0=Date.parse('2026-12-24T00:00:00+05:30')/1000,clk=x=>{const m=/^(\d+):(\d+)/.exec(x||'');return m?DAY0+m[1]*3600+m[2]*60:null;};
const f2i=x=>x.toLocaleString('en-IN',{minimumFractionDigits:2,maximumFractionDigits:2});
for(const file of process.argv.slice(2)){
  const {Q}=load(file),R={};const chk=(k,ok,t,why)=>{const r=R[k]??={n:0,bad:[]};r.n++;if(!ok)r.bad.push([hh(t),why]);};let same1=0,lvN=0,held=0,over=0;
  for(const q of Q){const T=q.T/1000,p=q.p;if(T<T0)continue;const h=q.near.at(-1);if(!h)continue;const s=h.s,live=q.x.t?.status;
    // header, any state
    const some=(k,f,why)=>{let ok=false,exp;for(let i=q.near.length-1;i>=0;i--){const w=f(q.near[i]);if(w===null)return;if(i===q.near.length-1)exp=w;if([].concat(w).includes(p[k])){ok=true;break;}}chk(k,ok,T,[p[k],exp]);};
    chk('h.clock (within 1.5 s of the page clock)',Math.abs(clk(p['h.clock'])+Number(p['h.clock']?.slice(6))-T)<=1.6,T,[p['h.clock']]);
    some('h.spotsub',g=>{const c=g.f.spotMove;if(c==null)return null;const pc=100*c/(g.s.spot-c),t=(c>0?'+':c<0?'−':'')+Math.abs(c).toFixed(2)+' ('+(pc>0?'+':pc<0?'−':'')+Math.abs(pc).toFixed(2)+'%)vs close';return (p['h.spotsub']||'').startsWith(t)?p['h.spotsub']:t;});
    if(live==='held'&&h.status==='held'){held++;const e=h.f,po=s.pos;
      // time held and time left, from the record: bought at t_in, 30 minutes for the Pullback book, the book's own time_exit, flatten
      const m=/^Held (.*?) · leaves in (.*)$/.exec(p['c.time']||''),hs=T-po.t_in,end=Math.min(po.max_hold_s?po.t_in+po.max_hold_s:Infinity,clk(po.time_exit)??Infinity,DAY0+(15*60+40)*60);
      chk('time held',!!m&&[-1,0,1].some(d=>span(hs+d)===m[1]),T,[p['c.time'],span(hs)]);chk('leaves in',!!m&&[-1,0,1].some(d=>span(end-T+d)===m[2]),T,[p['c.time'],span(end-T)]);
      const near=!!(p['c.near']&&p['c.nearv']!==0);chk('NEAR STOP as the calculator (4 % of entry)',near===!!e.near||near===!!e.nearSteady,T,[p['c.near'],p['c.stop'],p['c.now'],'calc',e.near,e.nearSteady]);
    }
    // levels: NOW is the futures price; each distance is right to within rounding
    const lv=/FUTURES LEVELS · NOW ([\d,]+) \| (.*?) \| (.*)/.exec(p['s.1']||'');
    if(lv&&!lv[3]){const now=n(lv[1]);const futs=[q.x.fut,...q.near.map(g=>g.v?.levels?.price)].filter(Number.isFinite);chk('levels NOW = futures price',futs.some(x=>Math.round(x)===now),T,[p['s.1'],futs]);
      const L=h.v?.levels;for(const z of lv[2].split(' · ')){const a=/([▲▼]) (?:(\d+) to|at) ([\d,]+)/.exec(z);if(!a)continue;lvN++;const at=n(a[3]),aw=+a[2]||0;if(now+(a[1]==='▲'?aw:-aw)!==at)over++;if(at===now&&aw)same1++;}}
    // trades table and today
  }
  console.log('\n== '+file,Q.length,'samples,',held,'held; level numbers',lvN,'not adding up',over,'"N to the very NOW"',same1);
  for(const k in R){const r=R[k];console.log((r.bad.length?'  >> ':'  ok ')+k.padEnd(52),String(r.n).padStart(5),String(r.bad.length).padStart(5),'wrong');for(const b of r.bad.filter((_,i)=>i%Math.ceil(r.bad.length/SHOW)===0))console.log('        ',b[0],JSON.stringify(b[1]));}
}
