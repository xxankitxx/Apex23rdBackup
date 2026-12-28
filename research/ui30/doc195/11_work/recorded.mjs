// What the two days really saved: how often a tested level, a pair, a 30-second and a 5-minute difference stood in the row.
import fs from 'node:fs'; import readline from 'node:readline';
for(const dd of ['23','24']){
  const rl=readline.createInterface({input:fs.createReadStream(`D:/ApexOptions/data/evidence/2026-12-${dd}.jsonl`),crlfDelay:Infinity});
  const n={rows:0,sup:0,res:0,both:0,b30:0,b5:0};let last=null,change=0;
  for await(const line of rl){const i=line.indexOf('"balance_30s":');if(i<0)continue;n.rows++;
    const get=k=>{const m=line.match(new RegExp('"'+k+'":(null|-?[0-9.]+)'));return m&&m[1]!=='null'?+m[1]:null;};
    const s=get('sup_level'),r=get('res_level');if(s!==null)n.sup++;if(r!==null)n.res++;if(s!==null&&r!==null)n.both++;if(get('balance_30s')!==null)n.b30++;if(get('balance_5m')!==null)n.b5++;
    const pair=s!==null&&r!==null?s+'/'+r:null;if(pair!==last){change++;last=pair;}}
  console.log(dd,JSON.stringify(n),'pair as saved changed',change);
}
