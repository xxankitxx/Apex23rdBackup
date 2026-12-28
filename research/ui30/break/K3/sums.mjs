// K3: last count for the report: how long the false totals stood after a silence, by recording (printed totals only)
import fs from 'node:fs';import zlib from 'node:zlib';
for(const f of process.argv.slice(2)){const L=zlib.gunzipSync(fs.readFileSync(`${process.env.K3OUT}/${f}.jsonl.gz`)).toString().trim().split('\n').filter(l=>l.startsWith('["P"')).map(x=>JSON.parse(x));const P={};let prev=null,out=[];
 for(const r of L){Object.assign(P,r[2]);const t=new Date(r[1]+19800000).toISOString().slice(11,21),k=(P['c.total']||'')+'|'+(P['c.count']||'')+'|'+(P['c.ends']||P['c.hilo']||'');const q=/HOLDING/.test(P['c.own']||'');if(q&&k!==prev){out.push([r[1],t,P['c.total'],/^(\d+) of/.exec(P['c.count']||'')?.[1]]);prev=k;}}
 for(let i=1;i<out.length-1;i++){const a=+String(out[i-1][2]).replace('−','-'),b=+String(out[i][2]).replace('−','-');if(+out[i][3]<+out[i-1][3]&&Math.abs(b-a)>=8){const n=out.slice(i-1,i+6).map(x=>`${x[1].slice(0,10)} ${x[2]} (${x[3]})`).join('  ');console.log(f,n);}}}
