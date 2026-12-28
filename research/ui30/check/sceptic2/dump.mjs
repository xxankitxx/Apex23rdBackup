// Every publication of one tape as the installed minute.mjs gives it (same code path as the server: ../sceptic/feed.mjs, checked against the real server by raw40.py): one small line each.
//   node dump.mjs apex|orb|loss|ce   -> all_<tape>.jsonl
import fs from 'node:fs';import {feed,hms} from '../sceptic/feed.mjs';
const n=process.argv[2],o=[],b=Date.now();let k=0;
const [,,,A='00:00:00',B='23:59:59',tag='']=process.argv;for(const {t,s,raw,files:f} of feed(n,hms(A),hms(B))){k++;
  const p=s.pos,v=s.voice||{},F=s.forecast||{},g=x=>x?.trade?[x.trade.key??x.trade.name,x.trade.t_in]:null;
  o.push(JSON.stringify({t,pub:s.published_s,eng:s.engine_ok_s,now:s.now,spot:s.spot,fut:s.fut,
    p:p?{key:p.key,strike:p.strike,rr:p.rr,expiry:p.expiry,t_in:p.t_in,src:p.src,qty:p.qty,last:p.last,entry:p.entry,fe:p.fill_entry,best:p.best_prem,lock:p.lock_floor??null,armed:p.lock_armed??null,stale:p.mark_stale,wc:p.win_chance&&[p.win_chance.p_show,p.win_chance.book_won,p.win_chance.book_n],hold:p.hold_s}:null,
    pend:s.pos_pending??null,trades:(s.trades||[]).length,
    now5:v.now?[v.now.score,v.now.side,v.now.readings.map(r=>[r.key,r.dir])]:null,cond:v.hold?.cond?[v.hold.cond.score,v.hold.cond.state,v.hold.cond.readings.map(r=>[r.key,r.dir])]:null,vt:v.t,
    fc:{ok:F.ok,ready:F.ready,t:F.t,exp:F.expiry,rows:(F.rows||[]).map(r=>[r.strike,r.side,r.tag,r.up,r.down,r.ask??null]),near:(F.near||[]).map(r=>[r.strike,r.side,r.up,r.down])},
    ag:f.agree?.trade?[g(f.agree),f.agree.made,(f.agree.agree||[]).map(x=>x.book),(f.agree.disagree||[]).map(x=>x.book),f.agree.trade.open]:null,
    card:f.trade_card?.trade?[g(f.trade_card),f.trade_card.made,f.trade_card.tally??null,(f.trade_card.desks||[]).map(d=>[d.desk,(d.readings||[]).map(r=>[r.k??r.id??r.title,r.verdict??r.v??null])])]:f.trade_card?.ready??null,
    sw:f.side_watch?[f.side_watch.calls,f.side_watch.puts,f.side_watch.made,f.side_watch.t]:null,ph:f.premium_hold?[f.premium_hold.events.filter(e=>e.active&&e.side==='CE').length,f.premium_hold.events.filter(e=>e.active&&e.side==='PE').length,f.premium_hold.t]:null,
    lab:f.forecast_lab?[f.forecast_lab.plain.rows[0]?.text??null,f.forecast_lab.t]:null,
    bl:s.blackout?.on?s.blackout.why||'on':null,feed:s.feed,lag:s.health?.lag_s??null}));}
fs.writeFileSync(`all_${n}${tag}.jsonl`,o.join('\n'));console.log(n,k,'publications',((Date.now()-b)/1000).toFixed(1),'s');
