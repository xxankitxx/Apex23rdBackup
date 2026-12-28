// The width document 195 (7.A) proposes, worked out for the futures on both days, beside the page's own (half a 15-second sigma, kept between 1.5 and 6).
import {gz,quant,at} from './lib.mjs';
for(const dd of ['23','24']){
  const P=gz(`fut_${dd}.jsonl.gz`).map(JSON.parse),open=at('2026-12-'+dd,'09:15:00'),mid=new Float64Array(23400).fill(NaN),spr=new Float64Array(23400).fill(NaN);let i=0,b=0,a=0;
  for(let s=0;s<23400;s++){while(i<P.length&&P[i][1]<=open+s+1){if(P[i][8]>0&&P[i][9]>0){b=P[i][8];a=P[i][9];}i++;}if(b&&a&&a>b){mid[s]=(a+b)/2;spr[s]=a-b;}}
  const move=[],w=[],sp=[];for(let s=125;s<23400;s++){if(!(spr[s]>0))continue;const m=[];for(let k=s-120;k<=s;k++){const d=Math.abs(mid[k]-mid[k-5]);if(d>=0)m.push(d);}const r=quant(m,.5);if(r===null)continue;move.push(r);sp.push(spr[s]);w.push(Math.max(.1,spr[s],r));}
  const q=(x)=>[.1,.25,.5,.75,.9].map(p=>quant(x,p).toFixed(2)).join(' ');
  console.log(dd,'seconds',w.length,'| spread 10/25/50/75/90 %',q(sp),'| usual 5-second move of the middle',q(move),'| proposed width',q(w),'| share of seconds narrower than 2.5',(100*w.filter(x=>x<2.5).length/w.length).toFixed(0)+'%','| above 6',(100*w.filter(x=>x>6).length/w.length).toFixed(1)+'%');
}
