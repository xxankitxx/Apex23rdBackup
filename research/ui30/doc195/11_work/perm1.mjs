// Same inputs, other order. Only the page's own function and its own printed table are used here.
import {load,ist,at} from './lib.mjs';
const file=process.argv[2]||'orig/insight-levels.js', sw=JSON.parse(process.argv[3]||'{}');
const day='2026-12-24', T=at(day,'10:30:00');
const {w,L}=load(file,{sw});
const perms=a=>a.length<2?[a]:a.flatMap((x,i)=>perms([...a.slice(0,i),...a.slice(i+1)]).map(r=>[x,...r]));
const state=(t,px,over={})=>({mode:'live',feed:'LIVE',now:ist(t),published_s:t,w0:'2026-12-29',reconnects:0,blackout:{on:false,gaps_today:0},health:{lag_s:.1},eq:[],
  fut_ltp:px,fut:px,fut_age:.1,fut_trade_stamp_s:Math.floor(t),fut_trade_age_s:t-Math.floor(t),atm:25100,fo_close:'15:45',...over});
const packet=(t,px,lines)=>[{day,made:t-.05,stream:'cash',anchors:{day,made:t-.05,generation:0,expiry:'2026-12-29',previous:'2026-12-23',second:'2026-12-22',marks:{FUT:[px,Math.floor(t)-.0]},options:{},
  future:{expiry:'2026-12-29',today:null,previous:null,second:null,pivots:lines.map((line,i)=>({kind:i%2?'low':'high',line,start:'09:'+(20+i),known:'09:'+(23+i)}))}}}];
const table=r=>r.facts.tables.find(x=>x.title==='Nifty futures levels').rows.map(x=>x[0]).sort((a,b)=>a-b);
// 1. three AVWAP lines 5 points apart, all arriving in the same second. Width 3, so two lines within 6 points are one zone.
console.log('A. The same three lines (25120, 25125, 25130) in the same second, six orders. Price 25150.');
const seen=new Map();
for(const p of perms([25120,25125,25130])){L.reset();w.niftyBreadth=packet(T+.4,25150,p);const lv=table(L(state(T+.4,25150),'CE',{}).structure).filter(x=>x>25105&&x<25145);seen.set(lv.join(' + '),[...(seen.get(lv.join(' + '))||[]),p.join(',')]);}
for(const [k,v] of seen)console.log('   zones',k,'  from',v.length,'orders:',v.join(' | '));
// 2. the same three lines, one new line a second. Afterwards all three stand together.
console.log('B. The same three lines, one more each second.');
const seen2=new Map();
for(const p of perms([25120,25125,25130])){L.reset();let r;for(let k=1;k<=4;k++){const t=T+k+.4;w.niftyBreadth=packet(t,25150,p.slice(0,k));r=L(state(t,25150),'CE',{}).structure;}const lv=table(r).filter(x=>x>25105&&x<25145);seen2.set(lv.join(' + '),[...(seen2.get(lv.join(' + '))||[]),p.join(',')]);}
for(const [k,v] of seen2)console.log('   zones',k,'  from',v.length,'orders:',v.join(' | '));
// 3. the same lines, the same prices: does the TEST depend on the order?
console.log('C. The same three lines in two orders, then one and the same price path: down to 25126, back up to 25150.');
const path=[25150,25150,25140,25131,25127,25126,25127,25134,25142,25150];
for(const p of [[25125,25120,25130],[25130,25120,25125],[25120,25125,25130]]){L.reset();let r;path.forEach((px,i)=>{const t=T+i+.4;w.niftyBreadth=packet(t,px,p);r=L(state(t,px),'CE',{}).structure;});
  const q=r.facts.record;console.log('   order',p.join(','),'-> support',q.sup_level??'none tested','held',q.sup_held??0,'strength',q.sup_strength??'-','points',(.15*r.quality*(r.value||0)).toFixed(2));}
