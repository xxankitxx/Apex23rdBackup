// K3: exact totals, small tiles, eight and three answers, gaps, the eight account trades and results of zero, through the page's own socket and files. node edge3.mjs [part]
import fs from 'node:fs';import {row,openEdge,ist} from './edge.mjs';import {charge,rupees,expected} from '../../check/oracle.mjs';
const r=row('orb','10:14:00'),part=process.argv[2]||'ABCD',f0=structuredClone(r.files);
const e=await openEdge({t:r.t,items:r.items,files:{...f0,agree:null,trade_card:null,premium_hold:null,forecast_lab:null}});
const b=r.s,D='2026-12-24';let last='';
const show=(name,p,more='')=>{console.log(`\n--- ${name}${more}`);console.log(` ${p.name} | ${p.own} | ${p.leg} | ${p.lots} | ${p.time} | ${p.freshw}`);console.log(` score ${p.total} ${p.wtext||p.alt} | ${p.count} | ${p.note} | ${p.plus} ${p.minus} | ${p.since} | ${p.back} | ${p.ends}`);console.log(` tiles ${p.tiles}`);console.log(` money ${p.mlabel} ${p.rs} ${p.ma} ${p.mb} | ${p.mc} | ${p.md} | ${p.now} | ${p.labels} | ${p.stop} | ${p.target} | ${p.receipt}`);console.log(` head ${p.head} | ${p.small[0]} | ${p.strip}`);console.log(` table ${p.tt.slice(0,2).join(' || ')}`);};
if(part.includes('A')){                          // ---- the score from exact answers
  const mk=async(name,{cond,now,books,chart,desks,lab,prem,fc},must)=>{
    const at=await e.now(),t_in=Math.round(at-200)+Math.random()*.4,key='NIFTY|OPT|2026-12-29|25450|PE',s=structuredClone(b);s.pos={...s.pos,t_in,time_in:ist(t_in).slice(11),hold_s:200};
    s.voice.hold={...s.voice.hold,cond:cond?{...(s.voice.hold?.cond||{}),readings:cond.map((d,i)=>({key:'k'+i,name:'n'+i,dir:d,text:''}))}:null};s.voice.now=now==null?null:{...s.voice.now,side:now<0?'CE':'PE',score:-Math.abs(now)*4};
    s.forecast=fc==null?{...s.forecast,rows:[],near:[]}:{...s.forecast,near:[],rows:[{strike:25450,side:'PE',tag:'exe',up:.4+fc*.25,down:.4,flat:.2}]};
    const F=e.files;F.agree=books?{...f0.agree,made:Math.floor(at),day:D,trade:{...f0.agree.trade,t_in,open:true},agree:Array.from({length:books[0]},(_,i)=>({book:'b'+i,how:'',held:true})),disagree:Array.from({length:books[1]},(_,i)=>({book:'d'+i,how:'',held:true}))}:null;
    F.trade_card=desks==null?null:{...f0.trade_card,made:Math.floor(at),t:ist(at).slice(11,16),trade:{...f0.trade_card.trade,t_in,key:key+'|'+t_in},desks:[{desk:'stat',title:'x',readings:[...Array(3)].map((_,i)=>({...f0.trade_card.desks[0].readings[0],id:'r'+i,verdict:i<Math.abs(desks)?(desks>0?'fewer':'more'):'same'}))}]};
    F.side_watch=chart==null?null:{...f0.side_watch,made:Math.floor(at)-5,puts:chart>0?'clear':chart<0?'away':'unsettled'};
    F.premium_hold=prem==null?null:{...f0.premium_hold,t:ist(at).slice(11,16),events:prem?[{active:true,side:prem>0?'PE':'CE',strike:25450}]:[{active:true,side:'PE'},{active:true,side:'CE'}]};
    F.forecast_lab=lab==null?null:{ok:true,t:at,now:ist(at).slice(11),date:D,path:[{h:120,mu:-lab*.4,sd:Math.abs(lab)===.5?2:1},{h:60,mu:0,sd:1}],plain:{head:'',rows:[]}};
    const end=Date.now()+(must.slow||2600);let p;while(Date.now()<end){F.trade_card&&(F.trade_card.made=Math.floor(await e.now()));F.agree&&(F.agree.made=Math.floor(await e.now()));F.forecast_lab&&(F.forecast_lab.t=await e.now());await e.feed(s,{ticks:[[28,156,155.9,156.1,65,65,1,null,90]]});await e.sleep(300);p=await e.print();if(p.count===must.count)break;}
    await e.feed(s,{ticks:[[28,156,155.9,156.1,65,65,1,null,90]]});await e.sleep(200);p=await e.print();
    const x=expected({...s,now:ist(await e.now()),published_s:await e.now()},{observer:null,agree:F.agree,trade_card:F.trade_card,side_watch:F.side_watch,premium_hold:F.premium_hold,forecast_lab:F.forecast_lab,six:[]},await e.now(),null);
    show(name,p,`   MUST ${must.t} ${must.w} on ${must.count} | calculator ${x.fields.printed.value} ${x.fields.word.value} raw ${x.fields.total.value} tiles ${x.rows.map(q=>q.points??'–').join(' ')}`);await e.pic('score_'+name.slice(0,2));};
  await mk('a1 total exactly +20',{cond:[1,-1,0,0,0],now:1,books:[2,2],chart:0,desks:0},{t:'+20',w:'HOLD',count:'5 of 9 answered'});
  await mk('a2 total exactly -20',{cond:[1,-1,0,0,0],now:-1,books:[2,2],chart:0,desks:0},{t:'−20',w:'AGAINST',count:'5 of 9 answered'});
  await mk('a3 total exactly 0',{cond:[1,-1,0,0,0],now:0.0001,books:[2,2],chart:0,desks:0},{t:'0',w:'SPLIT',count:'5 of 9 answered'});
  await mk('a4 a tile at 0.4 and one at -0.4',{cond:[1,-1,0,0,0],now:.5,books:[25,24],chart:0,desks:0,fc:-.02},{t:'+8 or so',w:'SPLIT',count:'6 of 9 answered'});
  await mk('a5 eight answers',{cond:[1,1,1,-1,0],now:.75,books:[9,3],chart:1,desks:1,lab:.5,prem:1,fc:.3},{t:'?',w:'HOLD',count:'8 of 9 answered'});
  await mk('a6 three answers',{cond:[1,1,-1,-1,-1],now:-.25,chart:-1},{t:'−48',w:'AGAINST',count:'3 of 9 answered'});
  await mk('a7 two answers',{cond:[1,1,1,1,1],now:1},{t:'+100',w:'TOO FEW ANSWERS',count:'2 of 9 answered'});
  await mk('a8 all full for',{cond:[1,1,1,1,1],now:1,books:[9,0],chart:1,desks:3,lab:1,fc:1},{t:'+100',w:'HOLD',count:'7 of 9 answered'});
}
const PUBK=['time_in','time_out','t_in','trigger_t','key','adjustment','rr','strike','lots','entry','exit','pnl_pts','pnl_rs','reason','capital_after','ep_type','qty','hold_s','ret_pct','src','lock_armed','true_fill','fill_in','fill_out','fill_entry','fill_exit','buy_fee','fees_rs','net_rs','unpriced'];
const pub=t=>Object.fromEntries(PUBK.filter(k=>t[k]!==undefined).map(k=>[k,t[k]]));
const bookOf=(ts,cap0=1e5)=>{const net=ts.reduce((a,t)=>a+t.net_rs,0),w=ts.filter(t=>t.net_rs>0).length;return {name:'conductor',trades:ts.length,wins:w,pnl_rs:ts.reduce((a,t)=>a+(t.pnl_rs||0),0),pnl_pts:0,capital:Math.round(cap0+net),capital_exact:cap0+net,open:false,acct:{trades:ts.length,wins:w,losses:ts.filter(t=>t.net_rs<0).length,flat:ts.filter(t=>t.net_rs===0).length,unknown:0,net_rs:net,ref_rs:net,fees_rs:0,legs:{sweep:0,touch:0,ltp:0},incomplete:0,estimated:true,unpriced:0,adj_n:0,adj_rs:0,legacy_n:0,open_rs:cap0,close_rs:cap0+net,day_rs:net,residual_rs:0,reconciled:true}};};
if(part.includes('B')){                          // ---- the eight account trades, held and then sold, against the record
  for(const day of ['2026-12-23','2026-12-24']){const T=JSON.parse(fs.readFileSync(`D:/ApexOptions/data/paper/${day}.json`,'utf8')).conductor.trades;
    for(let i=0;i<T.length;i++){const t=T[i],at=await e.now(),shift=at-t.t_out,s=structuredClone(b),k=t.key,id=1000+i+(day.endsWith('23')?0:10);
      const tt=x=>({...pub(x),t_in:x.t_in+shift,time_in:x.time_in,time_out:x.time_out});
      s.pos={...s.pos,...Object.fromEntries(Object.entries(t).filter(([q])=>q in s.pos)),id,key:k,src:t.src,strike:t.strike,rr:t.rr,expiry:k.split('|')[2],lots:t.lots,qty:t.qty,entry:t.entry,fill_entry:t.fill_entry,buy_fee:t.buy_fee,fill_in:t.fill_in,true_fill:true,t_in:t.t_in+shift,time_in:t.time_in,hold_s:t.hold_s,last:t.exit,best_prem:t.best_prem,lock_armed:t.lock_armed||false};s.w0=k.split('|')[2];
      s.trades=T.slice(0,i).reverse().map(tt);s.conductor={...s.conductor,trades:s.trades};s.book={...bookOf(T.slice(0,i)),open:true};
      for(let n=0;n<3;n++){await e.feed(s,{ticks:[[id,t.exit,t.exit-.1,t.exit+.1,65,65,1,null,90]]});await e.sleep(300);}
      const h=await e.print(),q=structuredClone(b);q.pos=null;q.w0=s.w0;q.trades=T.slice(0,i+1).reverse().map(tt);q.conductor={...q.conductor,trades:q.trades};q.book=bookOf(T.slice(0,i+1));
      for(let n=0;n<3;n++){await e.feed(q);await e.sleep(300);}
      const p=await e.print(),pct=100*t.net_rs/(t.fill_entry*t.qty),day0=T.slice(0,i+1).reduce((a,x)=>a+x.net_rs,0);
      console.log(`\n${day} ${t.time_in}-${t.time_out} ${t.src} ${t.strike} ${t.rr}\n  RECORD ${rupees(t.net_rs)} ${pct.toFixed(1)} % | day ${rupees(day0)} | ${T.slice(0,i+1).filter(x=>x.net_rs>0).length} won\n  PAGE   ${p.rs} ${p.ma||'(no per cent)'} | ${p.mc} | ${p.head}\n  card   ${p.name} | ${p.own} | ${p.leg} | ${p.lots} | ${p.time} | ${p.now} ${p.labels} ${p.stop} ${p.target} | ${p.mb}\n  sold   ${p.receipt}\n  table  ${p.tt[0]}\n  before ${h.rs} ${h.ma} ${h.now}`);
      if(i===T.length-1)await e.pic('eight_'+day);}}
}
if(part.includes('C')){                          // ---- results of zero, of a few paise, and of an unpriced fill
  for(const [name,net,extra] of [['c1 a result of exactly zero',0,{}],['c2 a result of -0.4 rupees',-.4,{}],['c3 a result of +0.4 rupees',.4,{}],['c4 a loss of 1,23,456.78',-123456.78,{}],['c5 unpriced sale',-1500,{fill_out:'ltp',unpriced:true}],['c6 recovery adjustment',-500,{adjustment:'opening correction'}]]){
    const T0=JSON.parse(fs.readFileSync('D:/ApexOptions/data/paper/2026-12-24.json','utf8')).conductor.trades[0],t={...T0,net_rs:net,pnl_rs:net,...extra,t_in:T0.t_in+Math.random()},s=structuredClone(b);s.pos=null;s.trades=[pub(t)];s.conductor={...s.conductor,trades:s.trades};s.book=bookOf([t]);
    if(name.startsWith('c1')){const h=structuredClone(b);h.trades=[];h.book={...bookOf([]),open:true};h.pos={...h.pos,t_in:t.t_in,src:t.src,key:t.key,strike:t.strike,rr:t.rr};await e.feed(h);await e.sleep(300);}
    for(let n=0;n<3;n++){await e.feed(s);await e.sleep(300);}show(name,await e.print(),`   MUST ${rupees(net)}`);await e.pic('zero_'+name.slice(0,2));}
}
if(part.includes('D')){                          // ---- a trade carried over a gap; and one sold and another bought inside it
  const s=structuredClone(b),t_in=(await e.now())-300.2;s.pos={...s.pos,t_in,time_in:ist(t_in).slice(11),hold_s:300};Object.assign(e.files,{side_watch:{...f0.side_watch,puts:'clear',made:await e.now()}});
  for(let n=0;n<6;n++){await e.feed(s,{ticks:[[28,156,155.9,156.1,65,65,1,null,90]]});await e.sleep(400);}show('d1 before the gap',await e.print());
  for(const w of [3,6,12]){await e.sleep(w===3?3000:w===6?3000:6000);show(`d2 ${w} s without a publication`,await e.print());}await e.pic('gap_12s');
  await e.js('__jump(60)');await e.sleep(1500);show('d3 72 s without a publication',await e.print());await e.pic('gap_72s');
  for(let n=0;n<4;n++){await e.feed(s,{ticks:[[28,158,157.9,158.1,65,65,1,null,90]]});await e.sleep(400);}show('d4 the feed is back, same trade',await e.print());
  await e.sleep(6000);const T0=JSON.parse(fs.readFileSync('D:/ApexOptions/data/paper/2026-12-24.json','utf8')).conductor.trades,now=await e.now(),sold={...T0[1],t_in,time_in:ist(t_in).slice(11),t_out:now-4,time_out:ist(now-4).slice(11),hold_s:now-4-t_in},q=structuredClone(b);
  q.trades=[pub(sold),pub(T0[0])];q.conductor={...q.conductor,trades:q.trades};q.book={...bookOf([T0[0],sold]),open:true};q.pos={...q.pos,src:'apex_edge',key:'NIFTY|OPT|2026-12-29|25400|PE',strike:25400,id:30,t_in:now-2,time_in:ist(now-2).slice(11),hold_s:2,entry:154.05,fill_entry:154.0615,buy_fee:70,qty:845,lots:13,last:153.9,best_prem:154.05,on_spot:false,stop_spot:null,target_spot:null,premium_stop_pct:10,premium_target_pct:20,hard_stop_pct:null,lock_pct:0,max_hold_s:1800,lock_armed:false,lock_floor:null};
  for(let n=0;n<4;n++){await e.feed(q,{ticks:[[30,153.9,153.8,154,65,65,1,null,90]]});await e.sleep(400);}show('d5 back after 6 s: that trade was sold and another bought meanwhile',await e.print());await e.pic('gap_new');
}
console.log('\nerrors',JSON.stringify([...new Set(e.errors)].slice(0,8)));await e.close();process.exit(0);
