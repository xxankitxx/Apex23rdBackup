// Forecast lines and data guard of the corrected minute module in the stretches that were wrong, and in quiet ones.   node silent_check.mjs FOLDER
import path from 'node:path';import {pathToFileURL} from 'node:url';import {raw,hms,clock,ROOT,DAY} from '../sceptic/feed.mjs';
const {Minutes}=await import(pathToFileURL(path.resolve(process.argv[2]||'../../rig','minute.mjs')).href),b=Date.now(),M=new Minutes(ROOT,DAY,{});console.log('module ready in',Date.now()-b,'ms');
for(const [tape,a,z] of [['apex','09:44:58','09:46:03'],['orb','09:50:12','09:50:34'],['ce','11:52:00','11:52:23']]){
  let last=null;for(const {t,s} of raw(tape,hms(a),hms(z))){const x=M.publication(s,t),h=x.pos&&x.forecast.rows.find(r=>r.strike===x.pos.strike&&r.side===x.pos.rr),k=[x.forecast.rows.length+x.forecast.near.length,x.forecast.ready,h?+((h.up-h.down)/.25).toFixed(3):null,x.blackout.on,x.pos?.win_chance?.reason||x.pos?.win_chance?.p_show||null].join(' | ');
    if(k!==last)console.log(tape,clock(t)+(t%1?'.5':''),'lines | ready | reading of the held one | guard | chance:',k);last=k;}
}
