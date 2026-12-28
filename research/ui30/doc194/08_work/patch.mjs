import fs from 'node:fs';
const D='D:/ApexOptions/research/ui30/doc194/08_work/fix/apex/static/';
function ed(f,list){let s=fs.readFileSync(D+f,'utf8');const crlf=s.includes('\r\n');for(let [a,b] of list){if(crlf){a=a.replace(/\n/g,'\r\n');b=b.replace(/\n/g,'\r\n');}if(s.split(a).length!==2)throw Error(f+' '+a.slice(0,60));s=s.replace(a,()=>b);}fs.writeFileSync(D+f,s);}
ed('insight-stocks.js',[
["    return {value,quality,detail:detail+split+' '+direction.trim(),reason,items,observer,attribution,scope:",
`    // docs/194 idea 2. One short line for the card: who drives it, for or against THIS option,
    // and how much of the index by WEIGHT was seen. A missing top-ten name comes first.
    const gone=frame.listed.slice().sort((a,b)=>b.w-a.w).slice(0,10).filter(n=>!scored.has(n.sym)).map(n=>n.sym);
    const seen=' · '+5*Math.floor(horizons[0]/5)+'% of Nifty seen', share=total?100*top/total:0, points=.20*(support-opposition);
    const face=(gone.length ? gone[0]+(gone.length>1?' +'+(gone.length-1):'')+' missing' :
      Math.abs(points)<.5 ? 'Stocks balanced' : (share>50?'Three':'Many')+' stocks '+(points>0?'help':'hurt'))+seen;
    return {value,quality,face,top3:share,gone,detail:detail+split+' '+direction.trim(),reason,items,observer,attribution,scope:`]]);
ed('insight-flows.js',[
["      if(left) return {...out,kind:'withdrawal'};",
`      // docs/194 idea 3. The same 25% test on this window's own sizes: a queue that shrank
      // four times more than everything traded was cancelled, whatever the averaged rate says.
      const drop=size ? -(force>0?size[1]:size[0]) : 0;
      if(left || drop>0 && dv<.25*drop) return {...out,kind:'withdrawal'};`],
["    const why = Math.round(v) > 0 ? 'Supportive queues'",
`    const x=now.changes.get(leg);
    const face=own===null ? 'Waiting for queue history' : {aggression:x>0?'Buyers lifting the ask':x<0?'Sellers hitting the bid':'Call and put moved together',
      unverified:'Price followed the queue, trades unproven',withdrawal:'Orders cancelled, not traded',build:'New orders, nothing traded',
      quiet:'No trades in ten seconds',absorption:kind?.against==='ask'?'Buying absorbed at the ask':'Selling absorbed at the bid'}[kind?.kind]||'No clear buyer or seller';
    const why = Math.round(v) > 0 ? 'Supportive queues'`],
["    return {...reading(v,q,why,detail,items), ...meta,scope,","    return {...reading(v,q,why,detail,items), ...meta,face,scope,"]]);
ed('insight-model.js',[["scope:r?.scope || '', matrix:","scope:r?.scope || '', face:r?.face || '', matrix:"]]);
ed('insights.js',[["      const scope=r.scope ? r.scope+' · ' : '';","      const scope=r.face||r.scope ? (r.face||r.scope)+' · ' : '';"]]);
