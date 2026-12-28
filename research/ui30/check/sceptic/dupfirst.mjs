import fs from 'node:fs';import readline from 'node:readline';import {raw,clock,hms} from './feed.mjs';
const rec=new Map();for await(const l of readline.createInterface({input:fs.createReadStream('D:/ApexOptions/data/paper/forecasts_2026-12-24.jsonl')})){
  const r=JSON.parse(l);if(!r.forecast?.pT)continue;const p=r.instrument.split('|'),k=(p.length===5?'L':'S')+p.slice(-2).join('|');(rec.get(k)||rec.set(k,[]).get(k)).push([r.issued_t,r.forecast.pT['300'],r.forecast.pA['300']]);}
const last=(k,t)=>{let g=null;for(const x of rec.get(k)||[])if(x[0]<=t)g=x;return g;};
let n=0,firstShort=0,secondLong=0,other=0,newerFirst=0;
for(const [name,a,b] of [['apex','09:36:30','09:46:00'],['orb','09:57:55','10:00:30'],['loss','11:05:35','11:09:30'],['ce','12:05:55','12:08:30']])for(const {t,s} of raw(name,hms(a),hms(b))){
  const c=new Map();for(const x of s.forecast?.rows||[]){const k=x.strike+'|'+x.side;(c.get(k)||c.set(k,[]).get(k)).push(x);}
  for(const [k,v] of c)if(v.length>1){n++;const S=last('S'+k,t),L=last('L'+k,t),is=(x,r)=>r&&x.up===r[1]&&x.down===r[2];
    if(is(v[0],S))firstShort++;if(is(v[1],L))secondLong++;if(!is(v[0],S)&&!is(v[0],L))other++;if(S&&L&&S[0]>=L[0])newerFirst++;}
}
console.log({pairs:n,firstIsRegular:firstShort,secondIsP01:secondLong,firstIsNeither:other,firstIsAlsoTheNewer:newerFirst});
