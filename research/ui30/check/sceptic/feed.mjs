// What the installed server sends for a stretch of a tape, without the server: tape + minute.mjs + the made-up stock basket (server.mjs `basket`,
// copied by hand). `proof.mjs` checks this against what the real server really sent (served.json).
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';
import {patch} from '../../rig/patch.mjs';import {Minutes} from '../../rig/minute.mjs';
export const ROOT='D:/ApexOptions',TAPE=path.join(ROOT,'research/ui30/rig/tape'),DAY='2026-12-24';
export const clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19),hms=x=>Date.parse(DAY+'T'+x+'+05:30')/1000;
const live=n=>JSON.parse(fs.readFileSync(path.join(ROOT,'apex/static/live',n+'.json'),'utf8'));
const late={};for(const n of ['indicators','premium_hold','side_watch','forecast_lab','money_map'])try{late[n]=live(n);}catch{late[n]=null;}
export const minutes=new Minutes(ROOT,DAY,late);
const CLOSE=new Map(live('nifty_breadth').stocks.filter(x=>x[4]>0).map(x=>[x[0],x[4]]));
export function basket(v,spot,spot0){
  let fresh=0,w=0;const at=Math.floor(v.made);
  const stocks=v.stocks.map((r,i)=>{const c=CLOSE.get(r[0]);const n=r[4]==null&&c&&i%9?[r[0],r[1],r[2],at-1-i%3,+(c*(1+(spot/spot0-1)*(.6+(i%5)*.2))).toFixed(2)]:r;
    if(n[4]!=null&&v.made-n[3]<=10){fresh++;w+=n[1];}return n;});
  return {...v,stocks,fresh,receiving:fresh,fresh_weight:+w.toFixed(6),status:fresh>=50?'Streaming':'Partial cash coverage'};
}
export function* raw(name,from,to){
  const dir=path.join(TAPE,name),head=JSON.parse(fs.readFileSync(path.join(dir,'head.json'),'utf8'));let s=null,f={};
  for(const [m0,m] of head.minutes){if(m0+60<=from)continue;if(m0>to)return;
    for(const l of zlib.gunzipSync(fs.readFileSync(path.join(dir,m+'.gz'))).toString('utf8').split('\n')){const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}if(r.t>=from&&r.t<=to)yield {t:r.t,s,f};}}
}
export function* feed(name,from,to){
  let spot0=null,last=null,made=null;
  for(const r of raw(name,from,to)){
    const s=minutes.publication(r.s,r.t);spot0??=r.s.spot;
    if(r.f.nifty_breadth&&r.f.nifty_breadth!==last){last=r.f.nifty_breadth;made=basket(last,r.s.spot,spot0);}
    let fix=v=>v?.trade&&r.s.pos&&Math.abs(v.trade.t_in-r.s.pos.t_in)<.001&&v.trade.t_in!==r.s.pos.t_in?{...v,trade:{...v.trade,t_in:r.s.pos.t_in}}:v;
    yield {t:r.t,s,raw:r.s,files:{nifty_breadth:made,agree:fix(r.f.agree)||null,trade_card:fix(r.f.trade_card)||null,side_watch:minutes.side_watch(r.t,0),premium_hold:minutes.premium_hold(r.t,0),forecast_lab:minutes.forecast_lab(r.t,0)}};
  }
}
