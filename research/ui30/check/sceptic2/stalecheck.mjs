// With the data guard off: is the taped mark_stale exactly the engine's rule "quote older than 5 s", worked out from the option's own row? Raw tape, before minute.mjs.
import path from 'node:path';import {pathToFileURL} from 'node:url';process.chdir('../sceptic');
const {raw,hms}=await import(pathToFileURL(path.resolve('feed.mjs')).href),SPAN={apex:['09:25:00','09:48:00'],orb:['09:47:00','10:29:00'],loss:['11:03:00','11:13:00'],ce:['11:52:00','12:18:00']};
for(const tape of process.argv.slice(2)){let n=0,same=0,none=0,on=0,ok=0,ex=[];const [a,b]=SPAN[tape];
  for(const r of raw(tape,hms(a),hms(b))){const s=r.s,p=s.pos;if(!p)continue;const h=s.heroes?.find(x=>x.id===p.id&&x.strike===p.strike&&x.rr===p.rr),fresh=!!h&&Number.isFinite(h.age_s)&&h.age_s>=0&&h.age_s<=5;
    if(s.blackout?.on){on++;ok+=s.blackout.exits_ok&&fresh;if(!p.mark_stale)ex.push('guard on but fresh '+s.now);continue;}if(!h){none++;continue;}n++;if(fresh===!p.mark_stale)same++;else if(ex.length<3)ex.push([s.now,h.age_s,p.mark_stale].join(' '));}
  console.log(tape,'held, guard off',n,'flag as by the 5 s rule',same,'| option missing in the list',none,'| guard on',on,'of them with exits allowed and a fresh quote',ok,ex.join(' ; '));}
