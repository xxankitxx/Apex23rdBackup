// 137 on the page: flat, a candidate in view. What the score's view carries and what the card says.
import {open} from './cdp.mjs';
const size=(process.argv[3]||'1366x768').split('x').map(Number),p=await open(size),tag=process.argv[2]||'new';
await p.go('http://127.0.0.1:8871/?scenario='+(process.argv[4]||'flat'));
for(const s of [6,12,20]){await p.sleep(s===6?6000:s===12?6000:8000);const c=await p.card();
  console.log(s+' s',JSON.stringify({clock:c.clock,head:c.head,line:c.line,score:c.score,money:c.money,cost:await p.js('JSON.stringify(ApexInsights.view().cost)'),small:c.small}));}
await p.pic(`pics/flat_${tag}_${size[0]}.png`);await p.pic(`pics/flat_${tag}_${size[0]}_card.png`,'#liveCard');
console.log('errors',p.errors.slice(0,5));p.close();
