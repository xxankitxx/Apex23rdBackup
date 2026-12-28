// The nine printed tiles: the page being built (callTotal, callShares) against the calculator, over a stretch of a tape.   node tiles.mjs CALCULATOR TAPE FROM TO STEP
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {pathToFileURL} from 'node:url';
process.chdir('../sceptic');const {feed,clock,hms}=await import(pathToFileURL(path.resolve('feed.mjs')).href),[calc,name,a,b,step]=process.argv.slice(2),{expected}=await import(pathToFileURL(path.resolve('../sceptic2',calc)).href),require=createRequire(import.meta.url),R='D:/ApexOptions';
globalThis.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model','research'])require(path.join(R,'apex/static','insight-'+n+'.js'));const E=window.ApexEvidence;
const secs=new Map();for(const r of JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')).secs)secs.set(Math.floor(r[0])+'|'+r[1],r);
let n=0,tile=0,tot=0,val=0;const ex=[];
for(const {t,s,files} of feed(name,hms(a),hms(b))){const p=s.pos;if(!p||t%1||Math.floor(t)%+step)continue;const o=secs.get(Math.floor(t)+'|'+p.key)||secs.get(Math.floor(t)-1+'|'+p.key),net=o?.[4][0]??null,coverage=o?.[4][1]??null,mine=v=>v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.001?v:null;
  const e=expected(s,{...files,six:o?{net,coverage,at:t,strike:p.strike,side:p.rr}:undefined},null,null);if(e.state!=='LIVE')continue;n++;
  const c=E.callTotal(s,{side:p.rr,strike:p.strike,net,coverage},{side:files.side_watch,hold:files.premium_hold,agree:mine(files.agree),card:mine(files.trade_card),lab:files.forecast_lab}),q=E.callShares(c);
  if(q.total!==e.fields.printed.value&&(tot++,ex.length<6))ex.push(`${clock(t)} printed ${q.total} / ${e.fields.printed.value} of ${c.total}`);
  for(const r of e.rows){const x=c.rows.find(z=>z.id===r.id)?.x??null,k=q.by[r.id]??null;if((x??null)!==(r.value??null)&&(x===null||r.value===null||Math.abs(x-r.value)>1e-12)&&(val++,ex.length<6))ex.push(`${clock(t)} ${r.id} value ${x} / ${r.value}`);if(k!==(r.points??null)&&(tile++,ex.length<6))ex.push(`${clock(t)} ${r.id} tile ${k} / ${r.points}`);}}
console.log(calc,name,a,b,n,'held seconds; printed total differs',tot,'; readings',val,'; tiles',tile,ex.join(' ; '));
