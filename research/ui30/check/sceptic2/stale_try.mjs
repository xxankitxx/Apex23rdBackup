// The held price's flag after the change, on every held publication of the two tapes that had the guard on.   node stale_try.mjs FOLDER
import path from 'node:path';import {pathToFileURL} from 'node:url';const dir=path.resolve(process.argv[2]);process.chdir('../sceptic');
const {raw,hms,clock}=await import(pathToFileURL(path.resolve('feed.mjs')).href),{Minutes}=await import(pathToFileURL(path.join(dir,'minute.mjs')).href),M=new Minutes('D:/ApexOptions','2026-12-24',{});
for(const [tape,a,b] of [['apex','09:44:30','09:46:00'],['ce','11:52:00','11:53:00']]){let n=0,bad=0,was='',line=[];
  for(const r of raw(tape,hms(a),hms(b))){if(!r.s.pos)continue;n++;const s=M.publication(r.s,r.t),p=s.pos,h=s.heroes.find(x=>x.id===p.id&&x.strike===p.strike&&x.rr===p.rr),want=!(h&&h.age_s>=0&&h.age_s<=5)||s.blackout.on&&!s.blackout.exits_ok;bad+=want!==!!p.mark_stale;
    const say=`guard ${s.blackout.on?'on':'off'}${s.blackout.on?s.blackout.exits_ok?', exits allowed':', exits held back':''}, price ${p.mark_stale?'OLD':'fresh'}, chance ${p.win_chance?.p_show??p.win_chance?.reason}`.replace(/chance [\d.]+/,'chance given');if(say!==was)line.push(clock(r.t)+(r.t%1?'.5 ':' ')+say),was=say;}
  console.log(tape,n,'held publications, unlike the engine rule:',bad,'\n   '+line.slice(0,8).join('\n   '));}
