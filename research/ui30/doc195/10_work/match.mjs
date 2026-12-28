// How many of the tests that a perfect feed would have shown did each version record? Same level (within one zone width), same side, same
// result, within 5 s. And the other way round: how many of its tests does the perfect feed know?
import fs from 'node:fs';
const T=t=>new Date(t*1000).toISOString().slice(11,19);
for(const dd of ['23','24']){
  const y=JSON.parse(fs.readFileSync(`d${dd}_tidy.json`)).E.filter(e=>['held','break','timeout'].includes(e.kind));
  console.log(`\n${dd} Dec · perfect feed: ${y.length} tests (${y.filter(e=>e.kind==='held').length} held)`);
  for(const v of ['orig_off','orig_on','s1_on','s2_on']){
    const f=`d${dd}_${v}.json`; if(!fs.existsSync(f))continue; const x=JSON.parse(fs.readFileSync(f)).E.filter(e=>['held','break','timeout'].includes(e.kind)), used=new Set();
    let same=0,other=0; for(const e of y){let k=x.findIndex((z,i)=>!used.has(i)&&z.kind===e.kind&&z.side===e.side&&Math.abs(z.p-e.p)<=Math.max(z.w,e.w)&&Math.abs(z.t-e.t)<=5); if(k>=0){used.add(k);same++;}
      else if(x.some(z=>z.side===e.side&&z.kind!==e.kind&&Math.abs(z.p-e.p)<=Math.max(z.w,e.w)&&Math.abs(z.t-e.t)<=30))other++;}
    console.log('  '+v.padEnd(9),'records',String(x.length).padStart(4),'| of the perfect feed’s tests found',(100*same/y.length).toFixed(0)+' %','| other result within 30 s',other,'| of its own tests known to the perfect feed',(100*same/x.length).toFixed(0)+' %');
  }
}
