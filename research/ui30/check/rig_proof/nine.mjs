// Is the test server true to 24 Dec? The page's OWN score module (insight-*.js, run here in node) is fed with what a rig
// publishes (its state and its side files), and every held second is printed beside what was recorded on the day.
//   node nine.mjs --rig ../../rig --scenario held_win --at 10:14:00 --secs 64 --label before_orb [--page old|new] [--tape DIR] [--warm 300] [--pace 24.8]
// Starts the server itself (port 8851, in lockstep: rigrun.mjs) and stops it. No browser. Writes <label>.json here.
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';
import {open,HERE,ROOT,DAY,hms,clock} from './rigrun.mjs';
const require=createRequire(import.meta.url),arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const RIG=path.resolve(HERE,arg('rig','../../rig')),PAGE=arg('page','old'),LABEL=arg('label','run');
const STATIC=PAGE==='old'?path.join(ROOT,'research/ui30/build/static_before'):path.join(ROOT,'apex/static');
const SC=arg('scenario','held_win'),AT=arg('at','10:14:00'),SECS=Number(arg('secs',64));
const T0=hms(AT),T1=T0+SECS,num=x=>typeof x==='number'&&Number.isFinite(x);

// ---- the page's own modules
global.window={evidenceObserver:true};
for(const n of ['levels','stocks','flows','model','research'])require(path.join(STATIC,'insight-'+n+'.js'));
const E=window.ApexEvidence,calc=E.create();window.niftyBreadth=[];

// ---- the record
const rec=JSON.parse(fs.readFileSync(path.join(HERE,'recorded_24dec.json'),'utf8'));
const recorded=t=>rec.rows.reduce((b,r)=>Math.abs(r[0]-t)<Math.abs((b?.[0]??1e12)-t)?r:b,null);
const minutes=fs.readFileSync(path.join(ROOT,'data/paper',`readings_${DAY}.jsonl`),'utf8').split('\n').filter(Boolean).map(JSON.parse);
const minuteAt=t=>{let m=null;for(const r of minutes)if(r.ts<=t)m=r;return m&&Math.floor(t-m.ts)<=60?m:null;};
// The five readings of the minute row, worked out here a second time (not with the page's readers).
function byRecord(t,p){
  const m=minuteAt(t),own=p.rr,other=own==='CE'?'PE':'CE',o={conditions:null,sidenow:null,sidewatch:null,premium:null,lab:null};
  if(!m)return o;
  if(m.held&&m.held.key===p.key&&Math.abs(m.held.t_in-p.t_in)<.001){const d=m.held.conditions.map(x=>x[1]);o.conditions=d.reduce((a,b)=>a+Math.sign(b),0)/d.length;}
  if(m.now)o.sidenow=m.now.side?(m.now.side===own?1:-1)*Math.min(4,Math.abs(m.now.score))/4:0;
  if(m.watch)o.sidewatch={clear:1,away:-1,unsettled:0}[m.watch[own]]??null;
  if(m.premium){const a=m.premium[own]>0,b=m.premium[other]>0;o.premium=a&&b?0:a?.5:b?-.5:null;}
  if(m.lab){const w=/(no lean)|(slight|clear) lean (up|down)/i.exec(m.lab);if(w)o.lab=w[1]?0:((w[3]==='up')===(own==='CE')?1:-1)*(w[2]==='clear'?1:.5);}
  return o;
}

// ---- the page's freshness tests (panels.js matchesFill, app.js labStaleOf)
function accept(s,f){
  const p=s.pos,day=s.now.slice(0,10),book=p?.src||s.champion,t=s.published_s;
  const ours=(v,key,side)=>v?.ok===true&&v.trade&&key===p.key&&side===p.rr&&v.trade.t_in===p.t_in&&v.trade.strike===p.strike&&v.trade.book===book&&v.made>=p.t_in&&v.made<=t+3;
  return {side:f.side_watch,hold:f.premium_hold?.ok?f.premium_hold:null,
    agree:p&&f.agree?.trade?.open&&f.agree.day===day&&ours(f.agree,f.agree.trade.key,f.agree.trade.rr)?f.agree:null,
    card:p&&f.trade_card?.held&&t-f.trade_card.made<=12&&ours(f.trade_card,f.trade_card.trade.name,f.trade_card.trade.side)?f.trade_card:null,
    lab:f.forecast_lab?.ok&&num(f.forecast_lab.t)&&t-f.forecast_lab.t<=10&&f.forecast_lab.date===day?f.forecast_lab:null};
}
const out=[],seen={states:0,seconds:0,worst_step:0,last:0},spent={files:0,score:0,step:0};let sec=0,files={},finished=false,rig=null;
const began=Date.now(),lap=(k,t)=>{const n=performance.now();spent[k]+=n-t;return n;};
async function take(s){
  if(s.published_s<=seen.last)return;
  if(seen.last)seen.worst_step=Math.max(seen.worst_step,s.published_s-seen.last);seen.last=s.published_s;seen.states++;
  const q=Math.floor(s.published_s),fresh=q!==sec;let w=performance.now();
  if(fresh){
    sec=q;seen.seconds++;
    const near=s.published_s>=T0-3;                                    // before the measuring: only the stocks, from the copy the server writes to disk
    const names=near?['nifty_breadth','agree','trade_card','side_watch','premium_hold','forecast_lab']:['nifty_breadth'];
    const got=near?await Promise.all(names.map(rig.file)):names.map(rig.disk);names.forEach((n,i)=>{files[n]=got[i];});
    const b=files.nifty_breadth;
    if(b){const old=window.niftyBreadth;window.niftyBreadth=[b,...old.filter(x=>x.made!==b.made)].sort((x,y)=>y.made-x.made).slice(0,3);}
    window.apexSideWatch=files.side_watch;w=lap('files',w);
  }
  window.apexPanelData=accept(s,files);
  // before the measured window only the histories are carried on (the module's own light mode, as the observer uses it)
  const a=calc.next(s,'CE',null,undefined,undefined,s.published_s<T0-2).current;lap('score',w);
  if(s.published_s>=T1){finished=true;return;}
  if(!fresh||!s.pos||s.published_s<T0)return;
  const c=E.callTotal(s,a,window.apexPanelData),r=recorded(s.published_s),gap=r?r[0]-s.published_s:null;
  const x=Object.fromEntries(c.rows.filter(z=>z.weight>0).map(z=>[z.id,z.x])),want=byRecord(s.published_s,s.pos);
  // the call as the live page had it: the real observer's six-row evidence, the minute row's five, and this rig's forecast, books and desks
  const e=r&&Math.abs(gap)<=1.01&&r[1]===s.pos.key&&r[4]>=25?Math.max(-1,Math.min(1,r[3]/r[4])):null;
  const ref={evidence:e,forecast:x.forecast,...want,books:x.books,desks:x.desks},v=Object.values(ref).filter(num);
  out.push({at:s.published_s,key:s.pos.key,win:s.pos.win_chance,n:c.n,of:c.of,total:c.total,x,want,six:[a.net,a.coverage,a.score],rec:r&&Math.abs(gap)<=1.01?r.slice(3,6):null,ref:{n:v.length,total:v.length?100*v.reduce((p,q)=>p+q,0)/v.length:null},
    ages:{side:files.side_watch?.made==null?null:s.published_s-files.side_watch.made,lab:files.forecast_lab?.t==null?null:s.published_s-files.forecast_lab.t,agree:files.agree?.made==null?null:s.published_s-files.agree.made}});
}
function report(){
  out.printed=true;
  const f=(v,d=1)=>num(v)?(v>0?'+':'')+v.toFixed(d):'  – ',mid=(a,p=.5)=>{const b=a.filter(num).sort((x,y)=>x-y);return b.length?+b[Math.min(b.length-1,Math.floor(b.length*p))].toFixed(2):null;};
  const id=['evidence','forecast','conditions','sidenow','books','sidewatch','premium','desks','lab'],many=a=>Object.fromEntries([...new Set(a)].sort().map(n=>[n,a.filter(x=>x===n).length]));
  console.log(`${LABEL}: rig ${path.relative(ROOT,RIG)} · page ${PAGE} · ${SC} from ${AT} · call version ${E.CALL.version} · ${out.length} held seconds · ${seen.states} publications read, longest step ${seen.worst_step.toFixed(1)} s · ${((Date.now()-began)/1000).toFixed(0)} s of work`,JSON.stringify(Object.fromEntries(Object.entries(spent).map(([k,v])=>[k,+(v/1000).toFixed(1)]))));
  console.log('time      rig nine       record-built nine  | six-row total rig / recorded  | '+id.map(q=>q.slice(0,8)).join(' '));
  out.forEach((o,i)=>{if(i%Number(arg('print',8))===0||i===out.length-1)console.log(clock(o.at),` ${o.n}/${o.of} ${f(o.total).padStart(6)}   ${o.ref.n}/9 ${f(o.ref.total).padStart(6)}          |  ${f(o.six[2]).padStart(6)} / ${f(o.rec?.[2]).padStart(6)}            | `+id.map(q=>f(o.x[q],2).padStart(8)).join(' '));});
  // the only nine-reading totals the real observer kept: at a purchase, a decision and a sale. Same second, reading by reading.
  // (Its Lab was empty in all eleven, and its version 2 read the forecast only under the label "held".)
  const marks=[];
  for(const m of rec.marks){
    const o=out.filter(q=>q.key===JSON.parse(m.id)[0]&&Math.abs(q.at-m.at)<=1.01).sort((a,b)=>Math.abs(a.at-m.at)-Math.abs(b.at-m.at))[0];if(!o)continue;
    const both=id.filter(q=>num(m.call.x[q])&&num(o.x[q])),avg=x=>both.length?100*both.reduce((n,q)=>n+x[q],0)/both.length:null;
    marks.push({at:clock(m.at),stage:m.stage,recorded:m.call.x,rig:o.x,recorded_total:m.call.total,recorded_n:m.call.n,rig_total:o.total,rig_n:o.n,on_the_same_readings:{n:both.length,recorded:avg(m.call.x),rig:avg(o.x)}});
    console.log(`MARK ${clock(m.at)} ${m.stage.padEnd(8)} recorded ${m.call.n}/9 ${f(m.call.total)} | rig ${o.n}/9 ${f(o.total)} | same ${both.length} readings: recorded ${f(avg(m.call.x))} rig ${f(avg(o.x))}`);
    console.log('     recorded '+id.map(q=>`${q} ${f(m.call.x[q],2).trim()}`).join('  '));console.log('     rig      '+id.map(q=>`${q} ${f(o.x[q],2).trim()}`).join('  '));
  }
  const same=(a,b)=>a===b||num(a)&&num(b)&&Math.abs(a-b)<1e-9,both=(a,b)=>num(a)&&num(b)?Math.abs(a-b):null;
  const sum={label:LABEL,rig:path.relative(ROOT,RIG),page:PAGE,version:E.CALL.version,scenario:SC,from:AT,seconds:out.length,answered:many(out.map(o=>o.n)),
    answered_by:Object.fromEntries(id.map(q=>[q,out.filter(o=>num(o.x[q])).length])),
    seconds_unlike_the_minute_row:Object.fromEntries(['conditions','sidenow','sidewatch','premium','lab'].map(q=>[q,out.filter(o=>!same(o.x[q],o.want[q])).length])),
    total:{low:mid(out.map(o=>o.total),0),middle:mid(out.map(o=>o.total)),high:mid(out.map(o=>o.total),1)},
    record_built:{answered:many(out.map(o=>o.ref.n)),low:mid(out.map(o=>o.ref.total),0),middle:mid(out.map(o=>o.ref.total)),high:mid(out.map(o=>o.ref.total),1)},
    gap_to_record_built:{middle:mid(out.map(o=>both(o.total,o.ref.total))),worst:mid(out.map(o=>both(o.total,o.ref.total)),1)},
    six_row:{seconds_with_record:out.filter(o=>o.rec).length,both_have_a_total:out.filter(o=>num(o.rec?.[2])&&num(o.six[2])).length,gap_middle:mid(out.map(o=>both(o.rec?.[2],o.six[2]))),gap_worst:mid(out.map(o=>both(o.rec?.[2],o.six[2])),1),coverage_gap_middle:mid(out.map(o=>both(o.rec?.[1],o.six[1])))}};
  console.log(JSON.stringify(sum));
  fs.writeFileSync(path.join(HERE,LABEL+'.json'),JSON.stringify({sum,marks,rows:out}));
}
const quit=async code=>{await rig?.close();process.exit(code);};
setTimeout(()=>{if(!finished){finished=true;console.log('out of time',seen,out.length);report();quit(1);}},Number(arg('limit',57))*1000);
rig=await open({rig:RIG,label:LABEL,port:Number(arg('port','8851')),page:STATIC,tape:arg('tape')&&path.resolve(HERE,arg('tape')),query:{scenario:SC,at:AT,to:clock(T1+20),observer:'0',warm:arg('warm','300')},pace:Number(arg('pace','24.8'))});
while(!finished){
  const w=performance.now(),got=await rig.step();lap('step',w);
  for(const s of got)if(!finished)await take(s);
  if(rig.ended()!==null){console.log('the server ended',rig.log());break;}
}
if(!out.printed)report();await quit(0);
