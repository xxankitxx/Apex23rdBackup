// K3: node look.mjs TAPE FILE HH:MM:SS [seconds]  -> the page's rows beside the calculator's around one second
const [,,tape,file,at,span='2']=process.argv;process.argv=[process.argv[0],process.argv[1],tape,file,tape,'keep'];
process.env.N='1';const log=console.log;console.log=()=>{};const m=await import('./compare.mjs');console.log=log;
const t0=Date.parse('2026-12-24T'+at+'+05:30')/1000;
for(const q of m.samples){const t=q.T/1000;if(Math.abs(t-t0)>+span)continue;
  log('\nP',m.hh(t),'gap',q.x.gap,'total',q.p['c.total'],q.p['c.plus'],q.p['c.minus'],'|',q.p['c.rs'],q.p['c.now'],'|',q.p['c.mc'],'|',q.p['h.spot'],'tick',q.x.tick,'spot',q.x.spot,'pub',m.hh(q.pub));
  log('  tiles',[...Array(9).keys()].map(i=>q.p['n.'+i].split(' | ')[1]).join('  '));
  for(const h of q.near)log('  S',m.hh(h.s.published_s)+(h.s.published_s%1?'.5':''),'came',((h.T/1000)-h.s.published_s).toFixed(2),'raw',h.e.fields.total.value?.toFixed(3),'points',h.e.rows.map(r=>r.points).join(' '),'values',h.e.rows.map(r=>r.value==null?'-':+r.value.toFixed(3)).join(' '),'| last',h.s.pos?.last,'sale',h.e.fields.saleNet.value?.toFixed(1),'age',((h.e.nowS-(h.e.sale.observer?.at??NaN))).toFixed(1),'spot',h.s.spot,
    '| view',h.v?JSON.stringify([h.v.total,h.v.shown,h.v.rows.map(r=>r[1]).join(' '),h.v.rows.map(r=>r[2]).join(' '),h.v.sale]):'');
}
process.exit(0);
