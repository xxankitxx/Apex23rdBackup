// K3: the break-even price by trying paise after paise, against the page's formula, for the made-up and the real purchases
import {charge} from '../../check/oracle.mjs';import fs from 'node:fs';
const even=(q,paid,fee)=>{let c=Math.floor(paid*100);while(c/100*q-charge(q,c/100*q,false)<paid*q+fee-1e-9)c++;return (c/100).toFixed(2);};
for(const [q,p] of [[780,150],[7800,150],[78000,150],[2015,150],[65,150],[13000,3.35],[65,1250],[65,2050],[780,149.9],[780,169.9],[800,150]])console.log(q,p,even(q,p,charge(q,q*p,true)));
for(const d of ['2026-12-23','2026-12-24'])for(const t of JSON.parse(fs.readFileSync(`D:/ApexOptions/data/paper/${d}.json`,'utf8')).conductor.trades)console.log(d,t.time_in,t.qty,t.fill_entry.toFixed(4),t.fill_in,'even',even(t.qty,t.fill_entry,t.buy_fee),'| best after both',((t.entry+t.peak_pts-t.fill_entry)*t.qty-t.fees_rs).toFixed(0),'net',t.net_rs);
