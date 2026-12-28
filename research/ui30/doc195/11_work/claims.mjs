// Small proofs on the present page file, through its own function.
import fs from 'node:fs'; import path from 'node:path'; import {load,ist,at,HERE,put,quant} from './lib.mjs'; import {input,play} from './lean.mjs';
const day='2026-12-24',W0='2026-12-29',T0=at(day,'10:30:00');
const make=(code=null)=>{const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};new Function('window',code||fs.readFileSync(path.join(HERE,'orig/insight-levels.js'),'utf8'))(w);let t=T0;
  return {see:(px,lines=[],s={})=>{t+=1;const made=t+.35,p=t+.4;w.niftyBreadth=[{day,made,stream:'cash',anchors:{day,made,generation:0,expiry:W0,previous:'2026-12-23',second:'2026-12-22',marks:{FUT:[px,t]},options:{},future:{expiry:W0,today:null,previous:null,second:null,
    pivots:lines.map((line,i)=>({kind:i%2?'low':'high',line,start:'09:'+(20+i),known:'09:'+(23+i)}))}}}];
    return w.ApexLevels({mode:'live',feed:'LIVE',now:ist(p),published_s:p,w0:W0,reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],fut_ltp:px,fut:px,fut_age:.1,fut_trade_stamp_s:t,fut_trade_age_s:p-t,atm:25150,fo_close:'15:45',...s},'CE',{}).structure;},now:()=>t-T0};};
// 1. a turn is a level only when two whole 15-second bars stand behind it
{const p=make();let low=null,known=null;for(let i=0;i<180;i++){const px=25160+Math.abs(i-68)*.6,r=p.see(+px.toFixed(1));if(i===68)low=p.now();if(!known&&r.facts.tables[0].rows.some(x=>/swing low/.test(x[2])))known=p.now();}console.log('1. turn at second',low,'· shown as a level at second',known,'· later by',known-low,'s');}
// 2. more names on one price do not make it stronger
{const out=[];for(const extra of [{},{fut_lo:25130.5,fut_prev:25129.5}]){const p=make();let r;for(const x of [25160,25150,25140,25131,25140,25150,25160])r=p.see(x,extra.fut_lo?[25130,25130.4,25129.8]:[25130],extra);const q=r.facts.record;out.push([q.sup_source,q.sup_strength,q.sup_depth,(.15*r.quality*r.value).toFixed(3)].join(' | '));}console.log('2. one name / five names on the level:',out.join('   ·   '));}
// 3. the 30 / 180 / 300 / 900 second changes never enter the points
{const src=fs.readFileSync(path.join(HERE,'orig/insight-levels.js'),'utf8'),hook=c=>put(c,'levels.interrupt = pause;','levels.interrupt = pause; levels.__structure=structure;'),cut=put(src,'d.diff.push([now,d.sup.strength - d.res.strength]);','');
  const mk=c=>{const w={niftyBreadth:[],ApexSwitches:{LEVEL_HISTORY_REPAIR:true}};new Function('window',hook(c))(w);return {w,L:w.ApexLevels,desk:()=>null};};let B,n=0,bad=0,had=0;const I=input('24');
  play(I,()=>{const b=B=mk(cut),a=mk(src),stop=a.L.interrupt;a.L.interrupt=()=>{stop();b.L.interrupt();};return a;},(r,p,t,w,row,x)=>{if(w)return;n++;const q=B.L.__structure(x.s,'CE',x.now,x.src,x.more);if(r.value!==q.value||r.quality!==q.quality)bad++;if(r.facts.record.balance_30s!=null)had++;},{from:at(day,'10:10:00'),to:at(day,'10:25:00')});
  console.log('3. history of the difference taken out: publications',n,'with a 30 s change',had,'points different',bad);}
// 4. the life of a pair is wiped when price only crosses one level
{const p=make(),two=[25120,25150,25180];const go=(...a)=>{let r;for(const x of a)r=p.see(x,two);return r;};
  go(25165,25165,25151,25165,25172,25179,25165);let r;for(let i=0;i<40;i++)r=go(25165);const a=r.facts.record;r=go(25158,25149,25141,25141);const b=r.facts.record;
  console.log('4. pair',a.sup_level,'/',a.res_level,'30 s change',a.balance_30s,'· price falls through',a.sup_level,'· now',b.sup_level,'/',b.res_level,'30 s change',b.balance_30s);}
