// The first held seconds of each trade on the test server beside the call the live page saved at that purchase (data/evidence). How long until both agree?
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
process.chdir('../sceptic');const {feed,clock,hms}=await import(pathToFileURL(path.resolve('feed.mjs')).href),{expected}=await import(pathToFileURL(path.resolve('../oracle.mjs')).href);
const M=JSON.parse(fs.readFileSync('marks_2026-12-24.json','utf8')),secs=new Map(M.secs.map(r=>[Math.floor(r[0])+'|'+r[1],r]));
for(const [tape,a,b] of [['apex','09:28:55','09:30:02'],['orb','10:00:11','10:01:02'],['loss','11:06:52','11:08:02']]){let was='',first=null;
  for(const {t,s,files} of feed(tape,hms(a),hms(b))){const p=s.pos;if(!p||t%1)continue;const o=secs.get(Math.floor(t)+'|'+p.key)||secs.get(Math.floor(t)-1+'|'+p.key);
    if(!first){first=M.marks.find(x=>x.stage==='fill'&&Math.abs(x.at-p.t_in)<3);console.log(tape,'live at the purchase',first?.call.total,'on',first?.call.n,JSON.stringify(first?.call.x));}
    const e=expected(s,{...files,six:o?{net:o[4][0],coverage:o[4][1],at:t,strike:p.strike,side:p.rr}:undefined},null,null),x=JSON.stringify(Object.fromEntries(e.rows.filter(r=>r.id!=='evidence'&&r.id!=='forecast').map(r=>[r.id,r.value])));
    if(x!==was){was=x;console.log('  ',clock(t),'total',e.fields.total.value?.toFixed(1),'on',e.fields.answered.value,'printed',e.fields.printed.value,JSON.stringify(Object.fromEntries(e.rows.map(r=>[r.id,r.value===null?null:+r.value.toFixed(3)]))));}}}
