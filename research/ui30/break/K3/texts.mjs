// K3: odd texts in the raw recordings: same words twice, "1 points", "-", "0 to"
import fs from 'node:fs';import zlib from 'node:zlib';
for(const f of process.argv.slice(2)){const L=zlib.gunzipSync(fs.readFileSync(`${process.env.K3OUT}/${f}.jsonl.gz`)).toString().trim().split('\n').filter(l=>l.startsWith('["P"')).map(x=>JSON.parse(x));const P={},c={};let n=0;
  const add=(k,t,v)=>{(c[k]??=[0,t,v])[0]++;};for(const r of L){Object.assign(P,r[2]);n++;const t=new Date(r[1]+19800000).toISOString().slice(11,19);
    if(P['c.note']&&P['c.note']===P['c.count'])add('count and note the same',t,P['c.own']+' '+P['c.total']+' '+(P['c.wtext']||P['c.alt'])+' '+P['c.note']);
    if(/ 1 points|-\d+ points/.test(P['c.target']||''))add('target wording',t,P['c.target']);if(/▲ (\d+) to ([\d,]+)/.test(P['s.1']||'')){const m=/NOW ([\d,]+).*▲ (\d+) to ([\d,]+)/.exec(P['s.1']);if(m&&m[1]===m[3])add('distance to the same number',t,P['s.1']);}
    if(/−₹0|\+₹0/.test(JSON.stringify(P)))add('signed zero',t,'');if(/NaN|undefined|null|Infinity|\[object/.test(Object.values(P).join(' ')))add('broken text',t,Object.entries(P).find(([,v])=>/NaN|undefined|null|Infinity|\[object/.test(String(v)))?.join(' ').slice(0,160));
    if(/TOO FEW/.test(P['c.wtext']||P['c.alt']||''))add('too few answers',t,P['c.own']+' '+P['c.total']+' | '+P['c.count']);}
  console.log('\n'+f,n,'samples');for(const k in c)console.log('  ',k,c[k].join(' | '));}
