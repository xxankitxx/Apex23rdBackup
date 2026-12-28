// K3: node compare3.mjs FILE...  every printed place against the calculator and the account's record, for every second (or N= random held, M= random flat/sold)
import fs from 'node:fs';import {load,hh,n,rsn} from './q.mjs';import {rupees,charge} from '../../check/oracle.mjs';
const REC=JSON.parse(fs.readFileSync('D:/ApexOptions/data/paper/2026-12-24.json','utf8')).conductor.trades;
const NAMES={apex_edge:'Pullback after a strong Nifty move',spot_orb45:"Break of the first 45 minutes' range"};
const WHY={TARGET:'target reached',LOCK:'profit lock',STOP:'stop',TIME:'time limit'},BASIS={sweep:'full-size prices',touch:'best-price estimate'};
const START={now_loss:Date.parse('2026-12-24T11:06:55+05:30')/1000,now_apex:Date.parse('2026-12-24T09:43:35+05:30')/1000,fixloss:Date.parse("2026-12-24T11:06:55+05:30")/1000,loss:1798090585,apex:1798084705,orb:1798086580,ce:1798093440},SKIP={apex:[[1798085415,1798085431.5]]};     // my own second tab hid the page 09:40:15-09:40:31
const sg=x=>x>0?'+'+x:x<0?'−'+-x:'0',f2=x=>x.toFixed(2),arrow=p=>p>0?'▲ +'+p:p<0?'▼ −'+-p:'● 0',num=Number.isFinite;
const MON='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' '),ex=s=>{const m=/^(\d+)-(\d\d)-(\d\d)/.exec(s);return +m[3]+' '+MON[m[2]-1];};
const inr1=new Intl.NumberFormat('en-IN',{maximumFractionDigits:1}),px=v=>Math.abs(v)>=2000?inr1.format(v):v.toFixed(2);
const both=x=>{const c=x*100,a=x.toFixed(2);return Math.abs(Math.abs(c-Math.round(c))-.5)<.011?[...new Set([a,(Math.ceil(c)/100).toFixed(2),(Math.floor(c)/100).toFixed(2)])]:[a];};
const min=s=>{s=Math.max(0,Math.floor(s));return s<60?s+'s':s<3600?Math.floor(s/60)+'m '+String(s%60).padStart(2,'0')+'s':Math.floor(s/3600)+'h '+String(Math.floor(s/60)%60).padStart(2,'0')+'m';};
const D0=Date.parse('2026-12-24T00:00:00+05:30')/1000,clk=x=>{const m=/^(\d+):(\d+)/.exec(x||'');return m?D0+m[1]*3600+m[2]*60:null;};
const day=T=>{const t=REC.filter(r=>r.t_out<=T);return {t,rs:t.reduce((a,r)=>a+r.net_rs,0),w:t.filter(r=>r.net_rs>0).length,l:t.filter(r=>r.net_rs<=0).length};};
const dayb=(d,word)=>{let a=0,top=0;for(const t of d.t){a+=t.net_rs;top=Math.max(top,a);}const b=top-a;return top>0&&Math.round(b)>0?`${word} ${rupees(top)} ▼ ${Math.round(b)>=Math.round(top)?'ALL':rupees(b).replace('+','')}`:'';};
const uns=(h,k)=>h.uns.filter(u=>u.field===k).flatMap(u=>u.choices);
const tk=(h,q,f)=>num(q.x.tick)&&h.s.pos?[f((q.x.tick-h.s.pos.fill_entry)*h.s.pos.qty-h.s.pos.buy_fee)]:[];
const sellFee=(p,px)=>charge(p.qty,p.qty*px,false),debit=p=>p.fill_entry*p.qty+p.buy_fee;
// the lowest price in paise at which selling everything leaves nothing or more, found by trying, not by the page's formula
const evens=new Map(),even=p=>{const k=p.t_in+'|'+p.qty;if(!evens.has(k)){let c=Math.floor(p.fill_entry*100);while(c/100*p.qty-sellFee(p,c/100)<debit(p)-.01)c++;evens.set(k,(c/100).toFixed(2));}return evens.get(k);};
const bidsOf=h=>[...(h.s.heroes||[]).filter(x=>x.strike===h.s.pos.strike&&x.rr===h.s.pos.rr).flatMap(x=>[x.bid]),h.s.pos.bid,h.s.pos.last].filter(num);
const fees2=(h,q)=>{const c=q.near.flatMap(bidsOf),lo=Math.min(...c)-1.5,hi=Math.max(...c)+.5,out=['not known yet'];for(let x=Math.floor(lo*20)/20;x<=hi;x+=.05)out.push('₹'+rupees(h.s.pos.buy_fee+sellFee(h.s.pos,x),false).slice(1));return [...new Set(out)];};
const back=(h,q)=>{const best=h.f.bestRs,d=debit(h.s.pos),one=now=>!(best>.005*d)||Math.round(Math.max(0,best-now))<=0?'':Math.round(best-now)>=Math.round(best)?'ALL':rupees(best-now).replace('+','');return [one(h.f.netRs),...(num(q.x.tick)?[one((q.x.tick-h.s.pos.fill_entry)*h.s.pos.qty-h.s.pos.buy_fee)]:[])];};
const HELD={
  'book name':['c.name',(h)=>[NAMES[h.s.pos.src]]],'option':['c.leg',h=>[h.s.pos.strike+' '+(h.s.pos.rr==='CE'?'CALL':'PUT')]],'lots, expiry':['c.lots',h=>[`${h.s.pos.qty/65} lots · expires ${ex(h.s.w0)}`]],'HOLDING':['c.own',()=>['● HOLDING']],
  'total':['c.total',h=>[sg(h.f.printed),...uns(h,'printed').map(c=>num(c)?sg(c):c)]],'answered':['c.count',h=>[`${h.f.answered} of ${h.f.possible} answered`]],'word':['c.wtext',h=>[h.f.word]],
  'FOR':['c.plus',h=>['▲ FOR '+h.rows.reduce((a,r)=>a+Math.max(0,r[0]??0),0)]],'AGAINST':['c.minus',h=>['▼ AGAINST '+-h.rows.reduce((a,r)=>a+Math.min(0,r[0]??0),0)]],
  'profit rupees':['c.rs',(h,q)=>[rupees(h.f.netRs),...tk(h,q,x=>rupees(x))]],'profit per cent':['c.ma',(h,q)=>[sg(+h.f.netPct.toFixed(1))+' %',...tk(h,q,x=>sg(+(100*x/(h.s.pos.fill_entry*h.s.pos.qty)).toFixed(1))+' %')]],'best':['c.mb',h=>['best '+rupees(h.f.bestRs)],t=>t.replace(/ ▼.*$/,'')],
  'if sold now':['c.mc',h=>[h.f.saleNet==null?'If sold now: waiting for bids':`If sold now, after charges ${h.f.saleApprox?'about ':''}${rupees(h.f.saleNet)}`],t=>t.replace(/ · \d+ s old$/,'')],
  'charges in and out':['c.md',(h,q)=>fees2(h,q),t=>(/harges in and out (.*)$|charges (.*)$/.exec(t)||[]).slice(1).find(x=>x)],
  'break-even price':['c.md',h=>[even(h.s.pos)],t=>(/^Break-even (?:about )?([\d.]+)/.exec(t)||[])[1]??t],
  'about, by the fill':['c.md',h=>[h.s.pos.fill_in==='sweep'?'':'about '],t=>/^Break-even/.test(t)?(/^Break-even (about )?/.exec(t)[1]||''):undefined],
  'given back of the best':['c.mb',(h,q)=>back(h,q),t=>(/▼ (.*)$/.exec(t)||[,''])[1]],
  'price now':['c.now',(h,q)=>['NOW '+f2(h.f.now),...(num(q.x.tick)?['NOW '+f2(q.x.tick)]:[])]],'price paid':['c.labels',h=>[h.f.paid].flatMap(p=>h.f.floor==null?['PAID '+f2(p)+' | ',' | PAID '+f2(p)]:both(h.f.floor).flatMap(x=>['PAID '+f2(p)+' | FLOOR '+x,'FLOOR '+x+' | PAID '+f2(p),'PAID '+f2(p)+' | PROFIT LOCK '+x,'PROFIT LOCK '+x+' | PAID '+f2(p)]))],
  'stop':['c.stop',h=>{const st=h.stops.filter(x=>x.role==='stop').sort((a,b)=>a.rupees-b.rupees)[0];if(!st)return ['STOP not set yet',''];return st.kind==='nifty'?both(st.price).map(x=>`STOP about ${x} · NIFTY ${px(st.level)}`):both(st.price).map(x=>'STOP '+x);}],
  'target':['c.target',h=>h.f.targetLevel!=null?[`TARGET NIFTY ${px(h.f.targetLevel)} · ${Math.round(h.stops.find(x=>x.role==='target').points)} points away`]:h.f.target!=null?both(h.f.target).map(x=>'TARGET '+x):['NO FIXED TARGET']],
  'time held':['c.time',(h,q)=>[-1,0,1].map(d=>min(q.T/1000-h.s.pos.t_in+d)),t=>(/^Held (.*?) · /.exec(t)||[])[1]],
  'leaves in':['c.time',(h,q)=>{const p=h.s.pos,e=Math.min(p.max_hold_s?p.t_in+p.max_hold_s:1/0,clk(p.time_exit)??1/0,clk('15:40'));return [-1,0,1,2].map(d=>min(e-q.T/1000+d));},t=>(/leaves in (.*)$/.exec(t)||[])[1]],
  'capital':['h.cap',(h,q)=>{const d=day(h.s.published_s);return [rupees(1e5+d.rs+(h.f.netRs??0),false),...tk(h,q,x=>rupees(1e5+d.rs+x,false))];}],'header profit':['h.daypnl',(h,q)=>[rupees(day(h.s.published_s).rs+(h.f.netRs??0))+' with this trade',...tk(h,q,x=>rupees(day(h.s.published_s).rs+x)+' with this trade')]],
  'today card':['s.0',h=>{const d=day(h.s.published_s);return [`TODAY${dayb(d,' · BEST')} | ${rupees(d.rs)} | ${d.w} won · ${d.l} lost`];}],
};
for(let i=0;i<9;i++)HELD['tile '+['evidence','forecast','push','direction','books','chart','holding up','past','2 minutes'][i]]=['n.'+i,h=>[h.rows[i][0]==null?'(none)':arrow(h.rows[i][0])],t=>{const [,b,,c]=t.split(' | ');return /k-wait/.test(c)||b==='–'?'(none)':b;}];
const last=(d)=>d.t.at(-1);
const REST={
  'header profit':['h.daypnl',h=>[rupees(day(h.s.published_s).rs)+' today']],'capital':['h.cap',h=>[rupees(1e5+day(h.s.published_s).rs,false)]],
};
const SOLD={...REST,
  'book name':['c.name',(h,q)=>[NAMES[last(q.d).src]]],'option':['c.leg',(h,q)=>[last(q.d).strike+' '+(last(q.d).rr==='CE'?'CALL':'PUT')]],'lots, expiry':['c.lots',(h,q)=>[`${last(q.d).qty/65} lots · expires ${ex(h.s.w0)}`]],'SOLD':['c.own',()=>['■ SOLD']],
  'result rupees':['c.rs',(h,q)=>[rupees(last(q.d).net_rs)]],'result per cent':['c.ma',(h,q)=>{const t=last(q.d);return [sg(+(100*t.net_rs/(t.fill_entry*t.qty)).toFixed(1))+' %'];}],
  'best after both charges':['c.mb',(h,q)=>{const t=last(q.d),b=((q.top??0)-t.fill_entry)*t.qty-t.fees_rs;return ['best '+rupees(b)];},t=>t.replace(/ ▼.*$/,'')],
  'given back of the best':['c.mb',(h,q)=>{const t=last(q.d),b=((q.top??0)-t.fill_entry)*t.qty-t.fees_rs,g=b-t.net_rs;return [!(b>0)||Math.round(g)<=0?'':Math.round(g)>=Math.round(b)?'ALL':rupees(g).replace('+','')];},t=>(/▼ (.*)$/.exec(t)||[,''])[1]],
  "the day's best":['c.md',(h,q)=>[dayb(q.d,'Day best')]],
  'receipt':['c.receipt',(h,q)=>{const t=last(q.d),b=[t.fill_in,t.fill_out].every(x=>x==='sweep')?'full-size prices':'best-price estimate';return [`SOLD ${rupees(t.net_rs)} · ${t.strike} ${t.rr==='CE'?'CALL':'PUT'} · ${WHY[/^[A-Z]+/.exec(t.reason)[0]]} · ${Math.round((t.t_out-t.t_in)/60)} min · ${b}`];}],
  'times':['c.time',(h,q)=>[`Bought ${hh(last(q.d).t_in).slice(0,5)} · sold ${hh(last(q.d).t_out).slice(0,5)}`]],'today line':['c.mc',(h,q)=>[`Today ${rupees(q.d.rs)} · ${q.d.w} won · ${q.d.l} lost`]],
  'price paid':['c.labels',(h,q)=>['PAID '+f2(last(q.d).fill_entry)],t=>(/PAID [\d.]+/.exec(t)||[])[0]],'price at the sale':['c.now',(h,q)=>['NOW '+f2(last(q.d).fill_exit)]],
  'total at the sale':['c.total',(h,q)=>q.lastHeld?[q.lastHeld]:null],
};
const FLAT={...REST,'NOT BOUGHT':['c.own',()=>['○ NOT BOUGHT','○ WATCHING, NOT BOUGHT','◔ SIGNAL, NOT BOUGHT YET']],
  'total':['c.total',h=>[h.f.printed==null?'–':sg(h.f.printed),...uns(h,'printed').map(c=>num(c)?sg(c):c)]],'word':['c.wtext',h=>[h.f.word??'']]};
let a0=20261225;const rnd=()=>{a0|=0;a0=a0+0x6D2B79F5|0;let t=Math.imul(a0^a0>>>15,1|a0);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;},take=(a,k)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(rnd()*(i+1));[a[i],a[j]]=[a[j],a[i]];}return a.slice(0,k).sort((x,y)=>x.T-y.T);};
const pool={held:[],sold:[],flat:[]};
for(const f of process.argv.slice(2)){let lastHeld=null,top=null;for(const q of load(f).Q){q.file=f;const T=q.T/1000,h=q.near.at(-1),st=q.x.t?.status;if(st==='held'&&/\d/.test(q.p['c.total']||''))lastHeld=q.p['c.total'];q.lastHeld=lastHeld;if(h?.s?.pos)q.top0=Math.max(...q.near.map(g=>g.s?.pos?.best_prem??0));top=q.top0??top;q.top=top;if(T<START[f]-200||!h)continue;if((SKIP[f]||[]).some(([a,b])=>T>=a&&T<=b))continue;q.d=day(h.s.published_s);
  const steady=q.near.every(g=>g.status===h.status);if(!steady)continue;
  if(h.status==='held'&&st==='held'&&T>=START[f])pool.held.push(q);else if(st==='sold'&&h.status==='sold')pool.sold.push(q);else if(h.status==='flat'||h.status==='pending')pool.flat.push(q);}}
const N=Number(process.env.N||0),MM=Number(process.env.M||0),SHOW=Number(process.env.SHOW||4);
const use={held:N?take(pool.held,N):pool.held,rest:MM?take([...pool.sold,...pool.flat],MM):[...pool.sold,...pool.flat]};
const res={};let figures=0;
const run=(kind,list,C)=>{for(const q of list)for(const k in C){const [key,fn,cut]=C[k];const raw=q.p[key];if(raw==null)continue;const got=cut?cut(raw):raw;let hit=-1,exp=null;
  for(let i=q.near.length-1;i>=0;i--){let w;try{w=fn(q.near[i],q);}catch(e){w=['! '+e.message];}if(w==null){hit=-2;break;}if(i===q.near.length-1)exp=w;if(w.includes(got)){hit=q.near.length-1-i;break;}}
  if(hit===-2)continue;figures++;const r=res[kind+' '+k]??={n:0,bad:[],lag:0,late:0};r.n++;if(hit<0){const quiet=q.p['c.freshw']!=='Live'&&q.x.t?.status==='held'||!!q.p['h.stale'],fewer=q.x.t?.status==='held'&&+/^(\d+) of/.exec(q.p['c.count']||'')?.[1]<(q.near.at(-1).f.answered??0);r.why??={quiet:0,fewer:0,other:0};const w=quiet?'quiet':fewer?'fewer':'other';r.why[w]++;(r[w]??=[]).push([q.file+' '+hh(q.T/1000),raw,exp,q.x.gap]);r.bad.push(1);}else if(hit>0)r.lag++;}};
run('held',use.held,HELD);run('sold',use.rest.filter(q=>q.x.t?.status==='sold'),SOLD);run('flat',use.rest.filter(q=>q.x.t?.status!=='sold'),FLAT);
console.log('held seconds',use.held.length,'of',pool.held.length,'| sold',use.rest.filter(q=>q.x.t?.status==='sold').length,'| not bought',use.rest.filter(q=>q.x.t?.status!=='sold').length,'| figures compared',figures);
for(const k in res){const r=res[k];console.log((r.bad.length?' >> ':' ok ')+k.padEnd(28),String(r.n).padStart(5),'compared',String(r.bad.length).padStart(5),'differ',String(r.lag).padStart(5),'one or two publications behind');if(r.why)console.log('        while silent or paused '+r.why.quiet+', answers missing after a silence '+r.why.fewer+', other '+r.why.other);for(const b of (r.other||[]).filter((_,i)=>i%Math.ceil((r.other||[]).length/SHOW)===0))console.log('       ',b[0],JSON.stringify(b[1]).slice(0,110),'must',JSON.stringify(b[2]).slice(0,110),'gap',b[3]);}
