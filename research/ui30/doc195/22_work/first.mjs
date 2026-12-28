import {gz,at,ist} from '../11_work/lib.mjs';
const rows=gz('fut_24.jsonl.gz').map(JSON.parse),a=at('2026-12-24','09:15:00');
for(const r of rows.filter(r=>r[1]>=a-2&&r[1]<=a+24).filter((r,i)=>i%6===0))console.log(ist(r[1]).slice(11),'price',r[2],'trade stamp',ist(r[6]).slice(11));
