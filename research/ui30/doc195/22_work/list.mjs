// every half minute of the three long trades, and every wall broken while they were held
import {walk,file,hms} from './frames.mjs';
const o=file('on'),f=T=>new Date(T*1000).toISOString().slice(11,19),w=x=>!x?'none':x.at.toFixed(0)+(x.broken?' BROKEN':' ['+x.tests.join('')+']');
const spans=[['put 25500','09:28:57','09:45:54'],['put 25450','10:00:13','10:26:48'],['put 25400','11:06:54','11:10:50'],['call 25350','11:45:59','12:15:59']];
let next=0,was=null;const rows=[],breaks=[];
walk(o,hms('12:20:00'),(d,row,T,k)=>{
  const s=spans.find(([,a,b])=>T>=hms(a)&&T<=hms(b));
  if(k.broken&&k.broken!==was){if(s)breaks.push([s[0],f(T),d.price,'broke',k.broken.side,k.broken.at.toFixed(1)].join(' '));}was=k.broken;
  if(s&&T>=next){next=T+60;rows.push([s[0],f(T),d.price,'below',w(d.below),d.below&&(d.below.at-d.price).toFixed(1),'above',w(d.above),d.above&&(d.above.at-d.price).toFixed(1),'chance',d.chance&&[d.chance.below,d.chance.above].map(x=>x===null?null:Math.round(x)).join('/')].join(' '));}});
console.log(rows.join('\n'));console.log('\n'+breaks.join('\n'));
