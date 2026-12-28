// K3: the table of today's trades and the summary line in every recorded second against the account's own file
import fs from 'node:fs';import {load,hh} from './q.mjs';import {rupees} from '../../check/oracle.mjs';
const T=JSON.parse(fs.readFileSync('D:/ApexOptions/data/paper/2026-12-24.json','utf8')).conductor.trades,NAME={apex_edge:'Pullback after a strong Nifty move',spot_orb45:"Break of the first 45 minutes' range"},WHY={TARGET:'Target reached',LOCK:'Profit lock',STOP:'Stop',TIME:'Time limit'};
const how=t=>t.fill_in==='sweep'&&t.fill_out==='sweep'?'full-size prices':'best-price estimate',dur=s=>{s=Math.round(s);return s<3600?`${Math.floor(s/60)}m ${String(s%60).padStart(2,'0')}s`:'';};
const line=t=>[`${t.time_in.slice(0,5)} → ${t.time_out.slice(0,5)} ${dur(t.hold_s)}`,NAME[t.src],`${t.strike} ${t.rr==='CE'?'CALL':'PUT'}`,`${rupees(t.net_rs)} ${how(t)}`,WHY[(/^[A-Z]+/.exec(t.reason)||[])[0]]].join(' | ');
for(const f of process.argv.slice(2)){const {Q}=load(f);let n=0,bad=0,ex=[],sum=0,sbad=0,cap=0,cbad=0;
  for(const q of Q){const at=q.pub,done=T.filter(t=>t.t_out<=at+.01),late=T.filter(t=>t.t_out<=at-3);const want=x=>x.length?x.slice().reverse().map(line).join(' || '):'No trades yet today. Each trade appears here as soon as it is sold.';
    n++;const got=q.p.tt;if(got!==want(done)&&got!==want(late)){bad++;if(ex.length<2)ex.push([hh(q.T/1000),got?.slice(0,300),want(done).slice(0,300)]);}
    const s=x=>{const net=x.reduce((a,t)=>a+t.net_rs,0);return x.length?`${x.length} trade${x.length===1?'':'s'} · ${x.filter(t=>t.net_rs>0).length} won · ${x.filter(t=>t.net_rs<0).length} lost · ${rupees(net)} after charges`:'';};sum++;if(q.p['h.tstats']!==s(done)&&q.p['h.tstats']!==s(late)){sbad++;if(ex.length<4)ex.push([hh(q.T/1000),q.p['h.tstats'],s(done)]);}}
  console.log(f,'table rows',n,'seconds, wrong',bad,'| summary line wrong',sbad);for(const x of ex)console.log('   ',x[0],'\n      page',x[1],'\n      must',x[2]);}
