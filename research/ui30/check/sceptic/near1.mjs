import fs from 'node:fs';const clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
for(const c of JSON.parse(fs.readFileSync('hold_cases.json','utf8'))){const i=c.steps.findIndex(x=>clock(x.t)==='09:28:47'&&x.level==='NEAR');if(i<0)continue;const dl=c.delta==null?.5:Math.abs(c.delta),g=q=>q.away_px??(q.away_spot==null?null:q.away_spot*dl);
  const rows=c.steps.slice(Math.max(0,i-14),i+3).map(x=>clock(x.t)+' '+x.level+' px '+x.px+' '+x.exits.map(q=>[q.kind,g(q)?.toFixed?.(2)]).filter(q=>q[1]).map(q=>q.join(' ')).join(', '));
  if(c.steps[i].exits.some(q=>Math.abs((g(q)??99)-1.43)<.02))console.log(c.pos.src,'entry',c.pos.entry,'limit',(.04*c.pos.entry).toFixed(2),'\n '+rows.join('\n  '));}
