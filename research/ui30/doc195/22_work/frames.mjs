// Recorded seconds of 24 December as the picture's input. node frames.mjs [on|off] -> frames.json, frames.js
// Prices, quotes, Greeks, fills: the rig's tapes (broker tape). Levels: the page's own level code over the same day (dump.mjs).
import fs from 'node:fs';import zlib from 'node:zlib';import {createRequire} from 'node:module';
import {second,ist} from './second.mjs';
const require=createRequire(import.meta.url),L=require('./level-scene.js'),C=require('../17_work/chance_reached.js');
const M=JSON.parse(fs.readFileSync('minutes.json','utf8')).days['2026-12-24'];
const sod=t=>(t+19800)%86400,hms=x=>{const [h,m,s]=x.split(':').map(Number);return h*3600+m*60+s;};
const file=m=>JSON.parse(zlib.gunzipSync(fs.readFileSync(`lv24_${m}.json.gz`)));
const fees=(n,value,buy,slice)=>1.18*(20*Math.ceil(n/slice)+value*.0003563)+value*(buy?.00003:.0015);      // insight-research.js
export const usual=M.usual20;
export const minuteAt=T=>{const n=Math.floor((T-33300)/60);return C.averageMinuteMove(M.minute.slice(Math.max(0,n-31),n).filter(x=>x!==null));};      // closed minutes only
export function levelsAt(o,row){return row[2].map(id=>{const z=o.zones[id];return {id,at:z.p,w:z.w,tests:[...z.r.map(x=>[x[0],x[1],'held']),...z.f]};});}
export function tradeOf(x){const s=x.s,p=s.pos,h=p&&s.heroes.find(h=>h.strike===p.strike&&h.rr===p.rr);if(!p)return null;
  const bid=h?.bid??null,v=bid*p.qty,net=bid===null?null:v-fees(p.qty,v,false,s.slice_limit)-p.fill_entry*p.qty-p.buy_fee;
  const last=p.last,stops=[p.entry*(1-(Number.isFinite(p.premium_stop_pct)?Math.abs(p.premium_stop_pct):p.hard_stop_pct)/100)];if(p.lock_armed&&p.lock_floor)stops.push(p.lock_floor);
  const onNifty=p.on_spot&&!(p.premium_target_pct>0);
  return {now:last,stop:Math.max(...stops),target:p.premium_target_pct>0?p.entry*(1+p.premium_target_pct/100):null,targetPoints:onNifty&&p.target_spot?(p.target_spot-s.spot)*(p.rr==='PE'?-1:1):null,
    side:p.rr,strike:p.strike,units:p.qty,bid,delta:h?.delta??null,gamma:h?.gamma??null,net,paid:p.fill_entry,book:p.src,tin:p.t_in};}
// plays the chooser from the open to `until`; look(data, row, T, kept) at every step. The last step is `until` itself, with the trade.
export function walk(o,until,look,trade=null,minutesLeft,price=null){let kept=null,last=null;
  const step=(row,T,t)=>{const minute=minuteAt(T),inC=T>=hms('09:20:00')&&T<=hms('14:50:00');
    const r=L.prepare({price:row[1],age:0,now:T,usual,minutesLeft,levels:levelsAt(o,row),trade:t},kept,inC&&minute!==null?p=>C.chanceReached(p,minute,10,usual):null);kept=r.kept;return r;};
  for(const row of o.secs){const T=sod(row[0]);if(T>until)break;const r=step(row,T,null);last=row;look?.(r.data,row,T,kept);}
  return step(price===null?last:[last[0],price,last[2]],until,trade);}      // the price of the same publication as the option's quote
export {sod,hms,file};
if(process.argv[1].endsWith('frames.mjs')){
  const mode=process.argv[2]||'on',o=file(mode),F={};
  // The seconds are chosen by rule, not by look: the middle of the trade, the middle of the longest pause, the first five seconds, the first break after the middle.
  const mid=(a,b)=>{const t=Math.round((hms(a)+hms(b))/2);return new Date(t*1000).toISOString().slice(11,19);};
  const want=[['held_put','orb',mid('10:00:13','10:26:48')],['held_call','ce',mid('11:45:59','12:15:59')],['flat',null,mid('10:26:48','11:06:54')],['broken','orb','10:15:25']];
  for(const [name,tape,at] of want){const x=tape&&second(tape,at),t=x?tradeOf(x):null,T=hms(at);const r=walk(o,T,null,t,undefined,x?.s.fut_ltp??null);F[name]={at,data:r.data,trade:t,fut:x?.s.fut_ltp??r.data.price,spot:x?.s.spot??null};}
  F.no_levels={at:'09:15:05',data:L.prepare({price:25466,age:1,now:hms('09:15:05'),usual,levels:[],trade:null},null,null).data,trade:null,fut:25466,spot:null};      // first.mjs: the last trade then
  for(const [k,f] of Object.entries(F))console.log(k,f.at,JSON.stringify(f.data),'| tape future',f.fut,'index',f.spot,'| net now',f.trade&&Math.round(f.trade.net),f.trade&&[f.trade.side,f.trade.strike,f.trade.units,f.trade.bid,f.trade.delta,f.trade.gamma].join(' '));
  fs.writeFileSync('frames_'+mode+'.json',JSON.stringify(F));
  // five more states made up from the recorded ones: what the picture says when a part is missing
  const from=(k,why,f)=>{const d=JSON.parse(JSON.stringify(F[k].data));f(d);return {...F[k],data:d,made:why};};
  Object.assign(F,{old_price:from('held_put','no trade of the future for 12 seconds',d=>{d.age=12;}),value_unknown:from('held_put','no price for the option',d=>{d.trade.below=d.trade.above=null;}),
    no_table:from('held_put','no counted chance',d=>{d.chance=null;}),one_side:from('held_call','no level below',d=>{d.below=null;d.trade.below=null;d.trade.sooner.below=null;d.chance.below=null;}),no_price:from('held_put','no price of the future',d=>{Object.assign(d,{price:null,age:null,below:null,above:null,chance:null});d.trade.below=d.trade.above=null;})});
  fs.writeFileSync('frames.js','window.FRAMES='+JSON.stringify(F)+';');
}
