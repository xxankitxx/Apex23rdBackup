// Test server for the owner's screen. Serves the REAL static files, the same websockets and side files as
// apex/gateway.py, from a tape of recorded data (see README.md). Nothing here talks to the engine or the broker.
//   node server.mjs --port 8801 [--static DIR] [--scenario held_win] [--speed 1] [--warm 360] [--tape DIR]
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';
import crypto from 'node:crypto';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
import {SCENARIOS} from '../../rig/scenarios.mjs';import {patch} from '../../rig/patch.mjs';import {Minutes} from '../../rig/minute.mjs';
let downs=0; const PAGES=[], BUILD=()=>downs>=2?'bbbb2222 · 28 Dec 08:40':'aaaa1111 · 25 Dec 22:18';
const HERE=path.dirname(fileURLToPath(import.meta.url)),ROOT=path.resolve(HERE,'../../../..'),RIG=path.resolve(HERE,'../../rig');
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const PORT=Number(arg('port',8801)),STATIC=path.resolve(arg('static',path.join(ROOT,'apex/static'))),TAPES=path.resolve(arg('tape',path.join(RIG,'tape')));
if([8780,8788].includes(PORT)||!(PORT>1024)){console.error('refused: a live port');process.exit(2);}
const RUN=path.join(arg('work',path.join(HERE,'run')),String(PORT)),LIVE=path.join(RUN,'live'),EVID=path.join(RUN,'evidence');
fs.mkdirSync(LIVE,{recursive:true});fs.mkdirSync(EVID,{recursive:true});
const say=(...a)=>console.log(new Date().toISOString().slice(11,19),...a);

// ---- tape: one file a minute (see pack.mjs), read line by line as the clock reaches it
class Tape{
  constructor(name){this.dir=path.join(TAPES,name);const h=JSON.parse(fs.readFileSync(path.join(this.dir,'head.json'),'utf8'));this.items=h.items.items;this.itemsText=JSON.stringify(h.items);this.head=h;this.m=-1;this.row=null;this.next=null;}
  open(m){this.m=m;this.lines=zlib.gunzipSync(fs.readFileSync(path.join(this.dir,this.head.minutes[m][1]+'.gz'))).toString('utf8').split('\n');this.i=0;}
  step(){                                             // the next publication, or null at the end
    if(this.i>=this.lines.length){if(this.m+1>=this.head.minutes.length)return null;this.open(this.m+1);}
    const r=JSON.parse(this.lines[this.i++]),o=this.made||{s:null,f:{}};let f=o.f;
    if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}
    return this.made={t:r.t,s:r.s?patch(o.s,r.s):o.s,f};
  }
  at(t){                                              // the last publication not after t
    if(!this.row||t<this.row.t||this.head.minutes[this.m+1]&&t>=this.head.minutes[this.m+1][0]+60){
      let m=0;while(m+1<this.head.minutes.length&&this.head.minutes[m+1][0]<=t)m++;
      this.open(m);this.row=this.step();this.next=this.step();}
    while(this.next&&this.next.t<=t){this.row=this.next;this.next=this.step();}
    return this.row;
  }
}
// The day's closing files (15:44 on 24 Dec). Served as they are only by `closed`; every other scenario gets the readings of its own
// minute (minute.mjs) and takes from here only what stands for the whole day.
const LATE=['indicators','premium_hold','side_watch','forecast_lab','money_map'];
const late=Object.fromEntries(LATE.map(n=>{try{return [n,JSON.parse(fs.readFileSync(path.join(ROOT,'apex/static/live',n+'.json'),'utf8'))];}catch{return [n,null];}}));

// ---- the running scenario
let R=null;
const hms=(day,x)=>Date.parse(day+'T'+x+'+05:30')/1000;
const ist=t=>new Date((t+19800)*1000).toISOString();
const real=()=>performance.now()/1000;
// The minutes before the scenario run first at FAST times speed, so the page and the observer have the history a live one has.
const FAST=Number(arg('fast',6));
const clockNow=()=>{if(!R)return 0;const e=real()-R.r0,h=R.history/FAST;return e<h?R.t0-R.history+e*FAST:R.t0+(e-h)*R.speed;};   // the session clock (exchange time)
const laptop=()=>clockNow()+(R?.sc.skew||0)+(R?.sc.shift||0);                         // what the laptop, engine and browser call "now"

function inFault(kind,t=clockNow()){
  const c=R?.sc;if(!c||c.fault!==kind)return null;
  let x=t-R.t0-c.after;if(x<0)return null;
  if(c.every>0)x%=c.every;
  return x;
}

// A publication as this scenario would have it. Everything added here is MADE UP and listed in README.md.
function dress(row,t){
  const c=R.sc;let s=c.closed?row.s:R.minutes.publication(row.s,row.t);      // which side now, market conditions, the forecast's labels
  if(c.src&&s.pos){
    const p={...s.pos,src:c.src,source_instance:c.src,exit_plan:'source'};
    if(!p.rules&&c.src!=='apex_edge'&&c.src!=='spot_orb45')p.rules={book:'council',sl_pct:15,sl_px:+(p.entry*.85).toFixed(2),hold_s:1800,
      clock_left_s:Math.max(0,1800-(p.hold_s||0)),peak_pct:p.gain_peak_pct??null};
    const al=s.conductor?.alignment;
    s={...s,pos:p,conductor:{...s.conductor,src:s.conductor?.src!=null?c.src:s.conductor?.src,
      alignment:al?{...al,src:c.src,source_instance:c.src}:al}};
  }
  if(c.pending&&!s.pos){
    const tr=R.tape.head.trades.find(x=>x.t_in>row.t&&x.t_in-row.t<=c.pending);
    if(tr)s={...s,pos_pending:{key:tr.key,time:ist(tr.t_in-c.pending).slice(11,19),why:tr.why,book:tr.src}};
  }
  const g=inFault('gap',t);
  if(g!=null){
    const n=1+(c.every>0?Math.floor((t-R.t0-c.after)/c.every):0),silent=g<c.secs?g:0;
    if(silent){                                     // the last quotes stay, every age grows
      const older=x=>x==null?x:+(x+silent).toFixed(3);
      s={...s,heroes:s.heroes.map(h=>({...h,age_s:older(h.age_s),depth_age_s:older(h.depth_age_s)})),
        eq:s.eq.map(e=>({...e,age_s:older(e.age_s)})),fut_age:older(s.fut_age),fut_trade_age_s:older(s.fut_trade_age_s),
        fut_depth_age_s:older(s.fut_depth_age_s),greek_age_s:older(s.greek_age_s)};
      if(s.pos&&silent>5)s={...s,pos:{...s.pos,mark_stale:true}};      // config.EXIT_QUOTE_STALE_S
    }
    const last=c.secs>3&&g>3&&g<c.secs+20,b=s.blackout||{};             // apex/engine/guard.py: silent 3 s -> on; 20 s clean -> off
    if(last){
      const why=`feed silent: no quote on any instrument for ${Math.max(3,Math.min(g,c.secs)).toFixed(0)} s`;
      s={...s,blackout:{...b,on:true,why,for_s:+(g-3).toFixed(1),exits_ok:g>=c.secs,resume_in:g>=c.secs?+(20-(g-c.secs)).toFixed(1):null,gaps_today:(b.gaps_today||0)+n-1}};
      s.pos&&=({...s.pos,mark_stale:true});
      if(s.conductor?.inputs)s={...s,conductor:{...s.conductor,inputs:{...s.conductor.inputs,paused:true}}};
    }else if(c.secs>3)s={...s,blackout:{...b,gaps_today:(b.gaps_today||0)+(g>=c.secs+20?n:n-1)}};
  }
  if(c.skew){                                       // laptop time moves, exchange stamps do not
    const k=c.skew,ahead=x=>x==null||x+k<0?null:+(x+k).toFixed(3);
    s={...s,health:{...s.health,lag_s:s.health?.lag_s==null?null:+(s.health.lag_s+k).toFixed(1)},
      fut_trade_age_s:ahead(s.fut_trade_age_s),eq:s.eq.map(e=>({...e,age_s:ahead(e.age_s)}))};
    s=stamps(s,k,s.pos);
  }
  if(c.closed)s={...s,phase:'CLOSED',now:s.now.slice(0,11)+ist(t+c.shift).slice(11,19),published_s:row.t+c.shift,pos:null,pos_pending:null};
  return s;
}
function stamps(s,k){
  const move=(o,ks)=>{if(!o)return o;const x={...o};for(const q of ks)if(Number.isFinite(x[q]))x[q]+=k;return x;};
  const out={...s,published_s:s.published_s+k,engine_ok_s:s.engine_ok_s+k,now:ist(s.published_s+k).slice(0,19).replace('T',' '),
    chain_stamp_s:s.chain_stamp_s==null?null:s.chain_stamp_s+k,pos:move(s.pos,['t_in','trigger_t','pressure_at']),
    trades:(s.trades||[]).map(t=>move(t,['t_in','t_out','trigger_t','exit_trigger_t']))};
  if(s.conductor?.alignment)out.conductor={...s.conductor,alignment:move(s.conductor.alignment,['t_in','trigger_t'])};
  if(s.forecast?.t)out.forecast={...s.forecast,t:s.forecast.t+k};
  if(s.voice?.t)out.voice={...s.voice,t:s.voice.t+k,time:ist(s.voice.t+k).slice(11,19)};
  return out;
}
const exacts=new WeakMap(),exact=(v,t)=>{let x=exacts.get(v);if(!x)exacts.set(v,x={...v,trade:{...v.trade,t_in:t}});return x;};
// The tape has 18 of the 50 stocks. The live basket had about 45 from a second stream that was not taped. MADE UP here: each
// missing one moves with Nifty from its recorded closing price. ?stocks=18 leaves them out.
const CLOSE=(()=>{try{const d=JSON.parse(fs.readFileSync(path.join(ROOT,'apex/static/live/nifty_breadth.json'),'utf8'));return new Map(d.stocks.filter(x=>x[4]>0).map(x=>[x[0],x[4]]));}catch{return new Map();}})();
const fills=new WeakMap();
function basket(v,spot,t){
  if(R.sc.stocks===18||!(spot>0))return v;
  let x=fills.get(v);if(x)return x;
  let fresh=0,w=0;const at=Math.floor(v.made);
  const stocks=v.stocks.map((r,i)=>{const c=CLOSE.get(r[0]);
    const n=r[4]==null&&c&&i%9?[r[0],r[1],r[2],at-1-i%3,+(c*(1+(spot/R.spot0-1)*(.6+(i%5)*.2))).toFixed(2)]:r;
    if(n[4]!=null&&v.made-n[3]<=10){fresh++;w+=n[1];}return n;});
  fills.set(v,x={...v,stocks,fresh,receiving:fresh,fresh_weight:+w.toFixed(6),status:fresh>=50?'Streaming':'Partial cash coverage'});return x;
}
function file(name,row,t){
  if(R.sc.files===false)return null;
  const k=R.sc.skew||0,shift=(R.sc.closed?R.sc.shift:0)+k,day=R.tape.head.day,hm=ist(t+shift).slice(11,19);
  let v=row.f[name];
  if(name==='nifty_breadth'&&v){R.spot0??=row.s.spot;v=basket(v,row.s.spot,t);}
  const held=row.s.pos;                               // the tape rounds file numbers; the panels compare the fill time exactly
  if(v?.trade&&held&&Math.abs(v.trade.t_in-held.t_in)<.001&&v.trade.t_in!==held.t_in)v=exact(v,held.t_in);
  if(v&&(name!=='money_map'||v.ok)){
    if(!shift&&!R.sc.src)return v;
    v={...v};if(Number.isFinite(v.made))v.made+=shift;
    if(v.trade)v.trade={...v.trade,...(Number.isFinite(v.trade.t_in)?{t_in:v.trade.t_in+shift}:{}),...(R.sc.src?{book:R.sc.src}:{})};
    return v;
  }
  if(!R.sc.closed){                                   // the readings of this minute; the indicators were not written down, so there are none
    const m=R.minutes;return name==='side_watch'?m.side_watch(row.t,shift):name==='premium_hold'?m.premium_hold(row.t,shift):name==='forecast_lab'?m.forecast_lab(t,shift):null;
  }
  v=late[name];if(!v)return null;                     // after the close: the closing files, given the scenario's own time
  const min=Math.floor((t+shift)/60)*60;
  if(name==='indicators')return {...v,day,t:hm.slice(0,5),made:min};
  if(name==='premium_hold')return {...v,day,t:hm.slice(0,5)};
  if(name==='side_watch')return {...v,day,t:hm.slice(0,5),made:min};
  if(name==='money_map')return {...v,day,t:hm.slice(0,5)};
  if(name==='forecast_lab')return v.ok===false?{...v,t:t+shift,now:hm,date:day}:{...v,t:t+shift,now:hm,day};
  return null;
}

// ---- the observer: the project's own worker, on the session clock
class Observer{
  constructor(){
    fs.rmSync(EVID,{recursive:true,force:true});fs.mkdirSync(EVID,{recursive:true});
    const script=[path.join(path.dirname(STATIC),'session_evidence.cjs'),path.join(ROOT,'apex/session_evidence.cjs')];
    // the worker loads ./static/insight-*.js beside itself: with --static DIR it must read DIR's copies
    const box=path.join(RUN,'apex');fs.rmSync(box,{recursive:true,force:true});fs.mkdirSync(path.join(box,'static'),{recursive:true});
    fs.copyFileSync(script.find(p=>fs.existsSync(p)),path.join(box,'session_evidence.cjs'));
    for(const f of fs.readdirSync(STATIC))if(/^insight-.*\.js$/.test(f))fs.copyFileSync(path.join(STATIC,f),path.join(box,'static',f));
    this.tag=String(Date.now())+'000000';this.waiting=[];this.seq=0;this.busy=false;this.dead=false;
    this.p=spawn(process.execPath,['--require',path.join(RIG,'observer_shim.cjs'),path.join(box,'session_evidence.cjs'),EVID,LIVE,'_'+PORT],
      {stdio:['pipe','pipe',fs.openSync(path.join(RUN,'observer.log'),'w')],env:{SystemRoot:process.env.SystemRoot,PATH:process.env.PATH,TEMP:process.env.TEMP,APEX_OBSERVER_NS:this.tag}});
    let buf='';this.p.stdout.on('data',d=>{buf+=d;let i;while((i=buf.indexOf('\n'))>=0){buf=buf.slice(i+1);this.waiting.shift()?.();}});
    this.p.on('exit',()=>{this.dead=true;for(const w of this.waiting.splice(0))w();});this.p.stdin.on('error',()=>{});
  }
  clock(t,v){if(!this.dead)this.p.stdin.write(`clock\t${t}\t${v}\n`);}
  send(s){if(this.dead)return Promise.resolve();this.seq+=2;return new Promise(done=>{this.waiting.push(done);this.p.stdin.write(this.seq+'\t'+JSON.stringify(s)+'\n');});}
  stop(){this.dead=true;this.p.kill();}
}
// For the observer, which reads the disk. The Lab hands its page copy over every second but writes the disk every 15 (live.py DISK_EVERY_S).
function writeFiles(row,t){
  for(const n of ['nifty_breadth','agree','trade_card',...LATE]){
    const v=file(n,row,t),p=path.join(LIVE,n+'_'+PORT+'.json');
    if(v==null){if(R.wrote[n]!==null)fs.rmSync(p,{force:true});R.wrote[n]=null;}
    else if(R.wrote[n]!==v&&(n!=='forecast_lab'||t-(R.labAt||0)>=15)){R.wrote[n]=v;if(n==='forecast_lab')R.labAt=t;fs.writeFileSync(p,JSON.stringify(v));}
  }
}
let starting=null;
function start(q){return starting=(starting||Promise.resolve()).then(()=>begin(q)).catch(e=>{say('start failed',e.stack);R=null;});}
async function begin(q){
  const base=SCENARIOS[q.scenario]||SCENARIOS.held_win,c={...base,name:q.scenario in SCENARIOS?q.scenario:'held_win'};
  for(const k of ['src','fault','at','to'])if(q[k])c[k]=q[k];
  for(const k of ['skew','secs','after','every','pending'])if(q[k]!=null&&q[k]!=='')c[k]=Number(q[k]);
  if(c.at.length===5)c.at+=':00';if(c.to.length===5)c.to+=':00';
  if(c.fault){c.secs??=12;c.after??=15;}
  if(q.stocks)c.stocks=Number(q.stocks);if(q.observer==='0')c.observer=false;if(q.files==='0')c.files=false;
  const T=new Tape(c.tape),day=T.head.day,t0=hms(day,c.at),was=R;
  if(c.closed)c.shift=hms(day,'15:46:00')-t0;
  was?.obs?.stop();clearTimeout(was?.timer);
  const run={sc:c,tape:T,speed:Number(q.speed||arg('speed',1))||1,t0,t1:Math.min(hms(day,c.to),T.head.last),r0:real(),wrote:{},obs:null,last:null,sent:null,minutes:new Minutes(ROOT,day,late)};
  if(!run.minutes.rows.length)say(`no minute rows for ${day} (data/paper): which side now, market conditions, side watch, premium and Lab stay empty`);
  R=run;R.ready=false;
  run.history=Math.min(Math.max(0,Number(q.warm??arg('warm',360))),t0-T.head.first);
  if(c.observer!==false)run.obs=new Observer();
  run.r0=real();run.ready=true;
  run.obs?.clock(laptop(),run.history?FAST:run.speed);
  if(run.history)setTimeout(()=>{if(R===run)run.obs?.clock(laptop(),run.speed);},run.history/FAST*1000+20);
  say(`scenario ${c.name}: ${c.say} · ${c.tape} from ${c.at} at ${run.speed}x · ${run.history} s of history first, ${(run.history/FAST).toFixed(0)} s to wait`);
  pump(run);
}
function ages(){
  const t=laptop(),e=inFault('engine'),g=inFault('gap'),c=R.sc;
  return {gateway_time_s:t,engine_age_ms:Math.round(((e!=null&&e<c.secs)?e*1000:0)+60),feed_age_ms:Math.round(((g!=null&&g<c.secs)?g*1000:0)+90)};
}
let k2hang=0;const quiet=()=>{if(real()<k2hang)return true;const x=inFault('stall');return x!=null&&x<R.sc.secs;};
function pump(run){
  if(R!==run)return;
  const t=Math.min(clockNow(),run.t1),row=run.tape.at(t),e=inFault('engine'),stopped=e!=null&&e<run.sc.secs;
  const over=clockNow()>run.t1+2;
  if(!quiet()&&!stopped&&!over&&row!==run.last){
    const g=inFault('gap'),frozen=g!=null&&g<run.sc.secs;            // the engine still publishes, on old quotes
    if(!frozen)run.keep=row;
    const src=frozen&&run.keep?{t:row.t,f:run.keep.f,s:{...run.keep.s,now:row.s.now,published_s:row.s.published_s,engine_ok_s:row.s.engine_ok_s,
      pos:run.keep.s.pos?{...run.keep.s.pos,hold_s:row.s.pos?.hold_s??run.keep.s.pos.hold_s}:null}}:row;
    run.last=row;run.state=dress(src,t);run.row=src;
    writeFiles(src,t);
    const o=run.obs;
    if(o&&!o.busy){o.busy=true;o.send(run.state).then(()=>{o.busy=false;});}
    run.sent=real();
    broadcast('state',JSON.stringify({...run.state,...ages()}));
    ticks(run);
  }else if(!quiet()&&real()-(run.sent||0)>=1){run.sent=real();broadcast('state',JSON.stringify({hb:1,...ages(),engine_ok_s:run.state?.engine_ok_s}));}
  run.timer=setTimeout(()=>pump(run),40);
}
// price ticks: the heroes, the future, Nifty and the stocks, as the gateway's compact rows
function ticks(run,all=false){
  const s=run.state,now=[],seen=run.ticks||=new Map(),items=run.items||=run.tape.items;
  const add=(id,...v)=>{const k=JSON.stringify(v);if(all||seen.get(id)!==k){seen.set(id,k);now.push([id,...v,90]);}};
  for(const h of s.heroes||[])add(h.id,mid(h),h.bid,h.ask,h.bqty,h.aqty,h.ttq,null);
  for(const e of s.eq||[])if(e.ltp)add(e.id,e.ltp,e.ltp,e.ltp,0,0,0,null);
  const id=k=>items.find(x=>x.key===k)?.id;
  if(s.fut_ltp)add(id('NIFTY|FUT'),s.fut_ltp,s.fut_bid,s.fut_ask,0,0,s.fut_book?.ttq??0,null);
  if(s.spot)add(id('NIFTY|SPOT'),s.spot,s.spot,s.spot,0,0,0,null);
  if(s.pos&&!(s.heroes||[]).some(h=>h.id===s.pos.id))add(s.pos.id,s.pos.last,s.pos.last-.1,s.pos.last+.1,0,0,0,null);
  if(now.length)broadcast('ticks',JSON.stringify({r:now,v:1}));
  return now;
}
const mid=h=>h.bid&&h.ask?Math.round((h.bid+h.ask)*10)/20:null;

// ---- sockets
const sockets={state:new Set(),ticks:new Set()};
function frame(text,op=1){
  const b=Buffer.from(text),n=b.length;let h;
  if(n<126)h=Buffer.from([0x80|op,n]);
  else if(n<65536){h=Buffer.alloc(4);h[0]=0x80|op;h[1]=126;h.writeUInt16BE(n,2);}
  else{h=Buffer.alloc(10);h[0]=0x80|op;h[1]=127;h.writeBigUInt64BE(BigInt(n),2);}
  return Buffer.concat([h,b]);
}
function broadcast(name,text){if(!sockets[name].size)return;const f=frame(text);for(const x of sockets[name])x.write(f);}

const TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.json':'application/json','.mp3':'audio/mpeg','.wav':'audio/wav','.png':'image/png','.svg':'image/svg+xml'};
// The browser's calendar clock is moved to the session (performance.now is left alone, so every age check is real).
const inject=()=>{const left=Math.max(0,R.t0-clockNow());return `<script>/* rig */(()=>{const R=Date,p=performance.now(),b=${Math.round(laptop()*1000)},v=${R.speed},left=${Math.round(left*1000)},F=${FAST};
const now=()=>{const e=performance.now()-p;return e*F<left?b+e*F:b+left+(e-left/F)*v;};window.Date=class extends R{constructor(...a){a.length?super(...a):super(now());}static now(){return Math.floor(now());}};
window.__rig={scenario:${JSON.stringify(R.sc.name)},say:${JSON.stringify(R.sc.say)},speed:v,catchUp:left/F/1000,get ready(){return performance.now()-p>left/F;},endsIn:${(left/FAST+Math.max(1,(R.t1-Math.max(R.t0,clockNow()))/R.speed)).toFixed(1)}};
${R.loop===false?'':"setTimeout(()=>location.reload(),window.__rig.endsIn*1000+1500);"}})();</script>`;};
const server=http.createServer(async(req,res)=>{
  const u=new URL(req.url,'http://x'),p=decodeURIComponent(u.pathname),q=Object.fromEntries(u.searchParams);
  const send=(code,body,type='application/json',more={})=>{res.writeHead(code,{'Content-Type':type,'Cache-Control':'no-store, max-age=0',Date:new Date(laptop()*1000||Date.now()).toUTCString(),...more});res.end(body);};
  try{
    if(p==='/'){
      if(q.scenario||!R||clockNow()>R.t1){if(!q.scenario&&R)Object.assign(q,R.query||{});await start(q);if(!R)return send(500,'the scenario could not be opened: see the server window','text/plain');R.query=q;R.loop=q.loop!=='0';}
      else if(starting)await starting;
      let html=fs.readFileSync(path.join(STATIC,'index.html'),'utf8');
      html=html.replace(/(<span id="buildStamp"[^>]*>)[^<]*/,'$1build '+BUILD()).replace(/<head>/i,m=>m+inject()); PAGES.push(new Date().toISOString().slice(14,23));
      return send(200,html,TYPES['.html']);
    }
    if(p==='/k2/pages')return send(200,JSON.stringify({pages:PAGES,build:BUILD()}));
    if(p==='/k2/down'){downs++;const secs=Number(q.secs||8),obs=Number(q.obs||1.5);send(200,'{}');setTimeout(()=>k2down(secs,obs),50);return;}
    if(p==='/k2/hang'){k2hang=real()+Number(q.secs||12);return send(200,'{}');}
    if(p==='/k2/clock')return send(200,String(laptop()));
    if(p==='/rig')return send(200,JSON.stringify({scenarios:Object.fromEntries(Object.entries(SCENARIOS).map(([k,v])=>[k,v.say])),running:R&&{...R.sc,speed:R.speed,clock:ist(clockNow()).slice(11,19),ready:R.ready}},null,1));
    if(!R)await start({scenario:arg('scenario','held_win')});
    if(!R.ready)await starting;
    while(quiet())await new Promise(r=>setTimeout(r,100));           // a stalled gateway answers nothing
    if(p==='/api/instruments')return send(200,R.tape.itemsText);
    if(p==='/api/build')return send(200,JSON.stringify({label:BUILD()}));
    if(p==='/api/state')return send(200,JSON.stringify({...R.state,...ages()}));
    if(p==='/api/evidence'){
      const h={'X-Apex-Build':'171.1','X-Apex-Observer':R.obs&&!R.obs.dead?'running':'unavailable'};
      if(!R.obs||R.obs.dead)return send(503,'','application/json',h);
      try{return send(200,fs.readFileSync(path.join(EVID,'current.json')),'application/json',h);}catch{h['X-Apex-Observer']='starting';return send(404,'','application/json',h);}
    }
    let m=/^\/static\/live\/([a-z_]+?)(_\d+)?\.json$/.exec(p);
    if(m){const v=file(m[1],R.row||R.tape.at(clockNow()),clockNow());return v==null?send(404,''):send(200,JSON.stringify(v));}
    if(p.startsWith('/static/')){
      const f=path.resolve(STATIC,'.'+p.slice(7));
      if(!f.startsWith(STATIC)||!fs.existsSync(f)||!fs.statSync(f).isFile())return send(404,'');
      return send(200,fs.readFileSync(f),TYPES[path.extname(f)]||'application/octet-stream');
    }
    send(404,'');
  }catch(e){say(p,e.stack);try{send(500,'');}catch{}}
});
server.on('upgrade',(req,sock)=>{
  const name=/^\/ws\/(state|ticks)/.exec(req.url)?.[1];if(!name){sock.destroy();return;}
  const key=crypto.createHash('sha1').update(req.headers['sec-websocket-key']+'258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: '+key+'\r\n\r\n');
  sock.setNoDelay(true);sockets[name].add(sock);
  sock.on('data',d=>{const op=d[0]&15;if(op===8)sock.end();else if(op===9)sock.write(frame('',10));});
  const bye=()=>sockets[name].delete(sock);sock.on('close',bye);sock.on('error',bye);
  if(R?.state&&!quiet()){
    if(name==='state')sock.write(frame(JSON.stringify({...R.state,...ages()})));
    else{const old=R.ticks;R.ticks=new Map();const r=ticks({...R,ticks:R.ticks},true);R.ticks=old;if(r.length)sock.write(frame(JSON.stringify({r,v:1})));}
  }
});
process.on('uncaughtException',e=>say('error',e.stack));
const stop=()=>{R?.obs?.stop();process.exit(0);};
process.on('SIGINT',stop);process.on('SIGTERM',stop);process.on('exit',()=>R?.obs?.stop());
if(arg('minutes'))setTimeout(stop,Number(arg('minutes'))*60000);
server.listen(PORT,'127.0.0.1',()=>{say(`http://127.0.0.1:${PORT}/?scenario=held_win   (list: /rig)   static ${STATIC}`);if(arg('scenario'))start({scenario:arg('scenario')});});

// K2: the gateway goes away and comes back under the open page: nobody listens, every connection is cut, the observer starts again. The session clock runs on.
const open=new Set();server.on('connection',x=>{open.add(x);x.on('close',()=>open.delete(x));});
function k2down(secs,obs){say('gateway down for',secs,'s');R?.obs?.stop();if(R)R.obs=null;server.close();for(const x of open)x.destroy();sockets.state.clear();sockets.ticks.clear();
  setTimeout(()=>{const go=()=>server.listen(PORT,'127.0.0.1');server.once('error',()=>setTimeout(go,200));go();say('gateway up again');setTimeout(()=>{if(R&&R.sc.observer!==false){R.obs=new Observer();R.obs.clock(laptop(),R.speed);}},obs*1000);},secs*1000);}
