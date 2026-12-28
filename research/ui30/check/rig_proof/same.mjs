// Did anything else change? The same scenario on two versions of the rig, in lockstep, every message and file compared.
//   node same.mjs --old ../../rig --new ../../WORK_COPY --only flat,pending [--secs 30]   (the copy uses the tapes of ../../rig)
// Allowed to differ: voice.now, voice.hold.cond, forecast.rows/near (and voice.t/time with a skewed clock); of the files side_watch,
// premium_hold, forecast_lab, indicators. Everything else must be the same to the last character.
import path from 'node:path';import fs from 'node:fs';import {createHash} from 'node:crypto';
import {open,HERE,ROOT,clock} from './rigrun.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const OLD=path.resolve(HERE,arg('old','../../rig')),NEW=path.resolve(HERE,arg('new','../../rig_next')),TAPE=path.join(ROOT,'research/ui30/rig/tape'),PAGE=path.join(ROOT,'research/ui30/build/static_before');
const sha=x=>createHash('sha1').update(x).digest('hex').slice(0,12);
const SAME=['nifty_breadth','agree','trade_card','shadow_books','money_map'],MINE=['side_watch','premium_hold','forecast_lab','indicators'];
async function play(rig,label,q,secs){
  const isNew=rig===NEW,r=await open({rig,label,page:PAGE,tape:isNew?TAPE:undefined,query:q}),out=[],files=[];let sec=0,last=null;
  for(let i=0;i*.496<secs;i++){
    const got=await r.step(40,true);
    for(const s of got){
      if(s.hb){out.push({hb:sha(JSON.stringify(s))});continue;}
      const mine={now:s.voice?.now??null,cond:s.voice?.hold?.cond??null,rows:s.forecast?.rows,near:s.forecast?.near,vt:s.voice?.t,vtime:s.voice?.time};
      if(s.voice){delete s.voice.now;delete s.voice.t;delete s.voice.time;if(s.voice.hold)delete s.voice.hold.cond;}
      if(s.forecast){delete s.forecast.rows;delete s.forecast.near;}
      out.push({t:s.published_s,phase:s.phase,pos:!!s.pos,rest:sha(JSON.stringify(s)),mine});last=s;
    }
    const st=got.find(s=>!s.hb);
    if(st&&Math.floor(st.published_s)!==sec&&!q.stall){sec=Math.floor(st.published_s);const row={t:st.published_s};
      for(const n of [...SAME,...MINE]){const v=await r.file(n);row[n]=v==null?null:SAME.includes(n)?sha(JSON.stringify(v)):v;}files.push(row);}
  }
  let more={};for(const p of ['/api/instruments','/api/build','/rig','/static/app.js','/static/live/nothing_8851.json','/nothing']){const x=await fetch(r.base+p);let body=await x.text();if(p==='/rig')body=body.replace(/"at": .*/g,'');more[p]=x.status+' '+sha(body);}
  const html=sha(r.html.replace(/window\.__rig=.*?;/s,'').replace(/b=\d+/,''));const log=r.log();await r.close();
  return {out,files,more,html,errors:(log.match(/error|failed|stack/gi)||[]).length,log};
}
const {SCENARIOS}=await import('file:///'+path.join(NEW,'scenarios.mjs').replaceAll('\\','/')),names=(arg('only')||Object.keys(SCENARIOS).join()).split(','),SECS=Number(arg('secs',30));
let bad=0;const began=Date.now();
for(const item of names){
  const [name,...more]=item.split('&'),extra=Object.fromEntries(more.map(x=>x.split('=')));
  const c=SCENARIOS[name],long=/gap20/.test(name)?62:/pending|full_orb|full_apex|full_loss/.test(name)?45:/sale/.test(name)?46:SECS;
  // observer=0: that worker runs on the real clock. stall: the gateway answers nothing, so no file is asked for.
  const q={scenario:name,warm:'4',observer:'0',...extra},secs=(Number(extra.secs_run)||long)+4;delete q.secs_run;
  if(c?.fault==='stall'||extra.fault==='stall')q.stall='1';
  const a=await play(OLD,'same_old',q,secs),b=await play(NEW,'same_new',q,secs);
  const bits=[];if(a.out.length!==b.out.length)bits.push(`messages ${a.out.length} / ${b.out.length}`);
  let rest=0,beats=0,time=0;for(let i=0;i<Math.min(a.out.length,b.out.length);i++){const x=a.out[i],y=b.out[i];if(x.hb||y.hb){if(x.hb!==y.hb)beats++;continue;}if(x.t!==y.t||x.rest!==y.rest)rest++;if(x.mine.vt!==y.mine.vt||x.mine.vtime!==y.mine.vtime)time++;}
  if(rest)bits.push(`${rest} publications differ`);if(beats)bits.push(`${beats} heartbeats differ`);
  let f=0;for(let i=0;i<Math.max(a.files.length,b.files.length);i++)for(const n of SAME)if(a.files[i]?.[n]!==b.files[i]?.[n])f++;if(f)bits.push(`${f} files differ`);
  for(const p in a.more)if(a.more[p]!==b.more[p])bits.push(`${p}: ${a.more[p]} / ${b.more[p]}`);if(a.html!==b.html)bits.push('the page itself differs');if(a.errors||b.errors)bits.push(`errors in the log ${a.errors} / ${b.errors}: ${b.log.slice(-500)}`);
  const pubs=b.out.filter(x=>!x.hb),held=pubs.filter(x=>x.pos),n=k=>pubs.filter(x=>x.mine[k]).length,have=k=>b.files.filter(x=>x[k]).length,had=k=>a.files.filter(x=>x[k]).length;
  const skew=Number(extra.skew??c?.skew??0),lag=pubs.filter(x=>x.mine.vt!=null).map(x=>Math.abs(x.t-x.mine.vt));if(time&&!skew)bits.push(`${time} voice times differ`);
  if(bits.length)bad++;
  console.log(`${bits.length?'DIFFERENT':'same     '} ${item.padEnd(13)} ${pubs.length?clock(pubs[0].t)+'-'+clock(pubs.at(-1).t):'no publication'} ${String(b.out.length).padStart(3)} messages (${b.out.length-pubs.length} beats), ${held.length} held | side now ${n('now')}, conditions ${held.filter(x=>x.mine.cond).length} | files old/new of ${b.files.length}: `+MINE.map(k=>`${k} ${had(k)}/${have(k)}`).join(' ')+(skew?` | voice time off by at most ${Math.max(...lag).toFixed(1)} s (was ${Math.max(...a.out.filter(x=>x.mine?.vt!=null).map(x=>Math.abs(x.t-x.mine.vt))).toFixed(1)})`:'')+(bits.length?'\n    '+bits.join('\n    '):''));
}
console.log(`${names.length} scenarios, ${bad} different, ${((Date.now()-began)/1000).toFixed(0)} s`);process.exit(bad?1:0);
