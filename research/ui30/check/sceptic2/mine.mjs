// My forty seconds as the SERVER sent them -> the calculator, the ORIGINAL score module (static_before) and the page being built (apex/static), side by side.
// The six-row score is the one the real observer recorded in that second (../sceptic/marks_2026-12-24.json, taken from data/evidence); flat: a made-up one, the same for all three.
import fs from 'node:fs';import path from 'node:path';import {createRequire} from 'node:module';import {pathToFileURL} from 'node:url';
const R='D:/ApexOptions',{expected}=await import(pathToFileURL(R+'/research/ui30/check/oracle.mjs').href),require=createRequire(import.meta.url),clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
const load=dir=>{globalThis.window={evidenceObserver:true};for(const n of ['levels','stocks','flows','model','research']){const f=path.join(dir,'insight-'+n+'.js');delete require.cache[require.resolve(f)];require(f);}return globalThis.window.ApexEvidence;};
const OLD=load(R+'/research/ui30/build/static_before'),NEW=load(R+'/apex/static');
const M=JSON.parse(fs.readFileSync('../sceptic/marks_2026-12-24.json','utf8')),secs=new Map(M.secs.map(r=>[Math.floor(r[0])+'|'+r[1],r]));
const got=fs.readdirSync('.').filter(f=>/^got_\d+\.json$/.test(f)).sort((a,b)=>parseInt(a.slice(4))-parseInt(b.slice(4))).flatMap(f=>JSON.parse(fs.readFileSync(f,'utf8'))),out=[];let bad=0,badn=0,k=0,worst=0;
for(const o of got){const s=o.s,f=o.files,t=s.published_s,p=s.pos,rec=p&&(secs.get(Math.floor(t)+'|'+p.key)||secs.get(Math.floor(t)-1+'|'+p.key)),mine=v=>p&&v?.trade&&Math.abs(v.trade.t_in-p.t_in)<.001?v:null;
  const sides=p?[[p.rr,p.strike,rec?rec[4][0]:null,rec?rec[4][1]:null]]:[['CE',s.atm,13,71],['PE',s.atm,-21,71]];
  for(const [side,strike,net,coverage] of sides){k++;
    const six=net===null?null:p?{net,coverage,at:t,strike,side}:sides.map(z=>({net:z[2],coverage:z[3],at:t,strike,side:z[0]})),e=expected(s,{...f,six,selected:{strike,side}},null,null),x={side:f.side_watch,hold:f.premium_hold,agree:mine(f.agree),card:mine(f.trade_card),lab:f.forecast_lab};
    const who={side,strike,net,coverage},a=OLD.callTotal(s,who,x);let b=null;try{b=NEW.callTotal(s,who,x);}catch(err){b={total:'fails: '+err.message,rows:[],n:0};}
    const opt=p||!e.options.length?null:e.options.find(z=>z.side===side),tot=opt?opt.total:e.fields.total.value,n=opt?opt.answered:e.fields.answered.value,row=Object.fromEntries((opt?.rows||e.rows).map(z=>[z.id,z.value??null]));
    const d=[];for(const id in row){const u=a.rows.find(z=>z.id===id)?.x??null;if(id!=='lab'&&((u===null)!==(row[id]===null)||u!==null&&Math.abs(u-row[id])>1e-9))d.push(`${id} original ${u} calculator ${row[id]}`);}
    const g=Math.abs((a.total??-999)-(tot??-999));worst=Math.max(worst,g);bad+=g>1e-6;
    const gn=typeof b.total==='number'?Math.abs(b.total-(tot??-999)):b.total===null&&tot===null?0:999;badn+=gn>1e-6;
    out.push({tape:o.tape,at:clock(t),t,held:!!p,side,strike,status:e.status,state:e.state,total:tot,n,row,original:a.total,page:b.total,word:e.fields.wordRaw?.value,net:e.fields.netRs?.value,qty:p?.qty});
    console.log(o.tape.padEnd(4),clock(t),e.status,e.state,String(strike)+side,'calculator',tot?.toFixed(2),'on',n,'| original',a.total?.toFixed(2),'on',a.n,'| page now',typeof b.total==='number'?b.total.toFixed(2):b.total,'on',b.n,gn>1e-6?'<- PAGE DIFFERS '+(b.rows||[]).filter(z=>row[z.id]!==undefined&&(z.x??null)!==row[z.id]).map(z=>z.id+' '+(z.x??null)+' / '+row[z.id]).join(', '):'',d.length?'<- '+d.join(' ; '):'',e.checks.length?'checks: '+e.checks.join(' ; '):'');}
}
fs.writeFileSync('mine.json',JSON.stringify(out));console.log(k,'totals; calculator unlike the original',bad,'worst',worst.toFixed(4),'; unlike the page being built',badn);
