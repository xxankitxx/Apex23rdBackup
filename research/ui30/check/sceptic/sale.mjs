// The last seconds of each trade: the calculator's result now, its "if everything is sold now", and what the account then booked. Then all eight closed trades, worked out again from their own prices.
import fs from 'node:fs';import {feed,clock,hms} from './feed.mjs';import {expected,charge,netAt,receipt} from '../oracle.mjs';
const paper=d=>JSON.parse(fs.readFileSync(`D:/ApexOptions/data/paper/${d}.json`,'utf8')).conductor;
for(const [tape,a,b,k] of [['apex','09:45:46','09:45:56',0],['orb','10:26:40','10:26:50',1],['loss','11:10:43','11:10:52',2],['ce','12:15:51','12:16:01',3]]){
  const T=paper('2026-12-24').trades[k];let mem=null,line=[],last=null;
  for(const {t,s,files} of feed(tape,hms(a),hms(b))){const e=expected(s,files,null,mem),f=e.fields;mem=e.memory;
    if(s.pos)last={t,net:f.netRs.value,sale:f.saleNet.value,units:f.saleUnits.value,fresh:f.saleFresh.value,avg:e.sale.depth?.average,at:e.sale.depth?.at,selling:f.selling.value};
    line.push(`${clock(t)}${t%1?'.5':''} ${e.status} now ${f.now.value} net ${f.netRs.value?.toFixed(0)} sale ${f.saleNet.value?.toFixed(0)??f.saleNet.why}${f.selling.value?' SELLING':''}`);
    if(!s.pos)break;}
  console.log(tape,`booked ${T.net_rs} at ${T.fill_exit} (${T.fill_out}) ${T.reason} t_out ${clock(T.t_out)} | last held second: sale ${last.sale?.toFixed(2)} at ${last.avg}, difference ${(last.sale-T.net_rs).toFixed(0)}`);console.log('   '+line.slice(-7).join('\n   '));
}
for(const d of ['2026-12-23','2026-12-24']){const c=paper(d);let cap=null,sum=0;for(const t of c.trades){const x=netAt(t.fill_exit,t.qty,t.fill_entry,t.buy_fee),fees=charge(t.qty,t.fill_entry*t.qty,true)+charge(t.qty,t.fill_exit*t.qty,false);sum+=t.net_rs;
  console.log(d,receipt(t,{}).text,'| again',x.toFixed(2),'diff',(x-t.net_rs).toFixed(3),'fees',fees.toFixed(2),t.fees_rs,'bases',t.fill_in,t.fill_out,'hold',t.hold_s,((t.t_out-t.t_in)).toFixed(0));}
  console.log(d,'sum',sum.toFixed(2),'capital',c.capital,'start+sum',(c.capital-sum).toFixed(2),Object.keys(c).slice(0,20).join());}
