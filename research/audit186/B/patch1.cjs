const fs=require('fs');const f=__dirname+'/fix/apex/static/insight-model.js';let js=fs.readFileSync(f,'utf8');const rep=(a,b)=>{if(!js.includes(a))throw Error('missing: '+a.slice(0,60));js=js.replace(a,b);};
// P1: a cut carries the last publication the stream can vouch for; an event at or before it is not behind the break
rep("last=0; frames=[]; stream=''; recovery.soft++; recovery.why=why;","const edge=last; last=0; frames=[]; stream=''; recovery.soft++; recovery.why=why;");
rep("const cut=h=>{if(h?.seen.length)h.seen.at(-1).cut=true;};","const cut=h=>{const x=h?.seen.at(-1);if(x && x.cut==null)x.cut=Math.max(edge,x.at);};");
rep("if(!now && held.seen.length)held.seen.at(-1).cut=true;","if(!now && held.seen.length && held.seen.at(-1).cut==null)held.seen.at(-1).cut=held.seen.at(-1).at;");
rep("const cut=x?.cut && age>0;","const cut=x!=null && x.cut!=null && t>x.cut;");
rep("st.close=x && age<=EVENT_AGE && !(x.cut && age>0) ?","st.close=x && age<=EVENT_AGE && !(x.cut!=null && t.t_out>x.cut) ?");
rep("note:x?.cut && age<=EVENT_AGE?'publication break before sale'","note:x?.cut!=null && t.t_out>x.cut && age<=EVENT_AGE?'publication break before sale'");
// P2: legacy (no split) stages: a grade must at least be possible for the stored balance and coverage
rep("(qualified ? x.score!==null && ['Mixed','Poorly supported','Well supported'].includes(x.grade) :","(qualified ? x.score!==null && (x.grade==='Mixed' || x.grade==='Well supported' && x.net-(100-x.coverage)>=35 || x.grade==='Poorly supported' && x.net+(100-x.coverage)<=-35) :");
fs.writeFileSync(f,js);console.log('patched');
