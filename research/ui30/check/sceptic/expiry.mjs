import {feed,clock,hms} from './feed.mjs';import {expected} from '../oracle.mjs';
const D='2026-12-24';let r=null;for(const x of feed('ce',hms('12:14:49'),hms('12:14:51')))if(x.s.pos){r=x;break;}
const sw=f=>f&&({...f,expiry:D}),key=r.s.pos.key.replace('2026-12-29',D),s={...r.s,w0:D,forecast:sw(r.s.forecast),pos:{...r.s.pos,expiry:D,key}},files={...r.files,side_watch:sw(r.files.side_watch),premium_hold:sw(r.files.premium_hold)};
const a=expected(r.s,r.files,r.t*1000,null),b=expected(s,files,r.t*1000,null);console.log(clock(r.t),a.fields.answered.value,b.fields.answered.value);
a.rows.forEach((x,i)=>console.log(x.id.padEnd(10),x.value,x.state,x.why??'','|',b.rows[i].value,b.rows[i].state,b.rows[i].why??''));
console.log('trade in agree/card',r.files.agree?.trade?.key??Object.keys(r.files.agree?.trade||{}).join(),r.files.trade_card?.trade?.key??Object.keys(r.files.trade_card?.trade||{}).join());
