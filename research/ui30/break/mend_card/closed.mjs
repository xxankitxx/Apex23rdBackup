// K5-8 on the page: after the close. 151: the words under the pointer on PAID while held.
import {open} from './cdp.mjs';
const p=await open([1366,768]),tag=process.argv[2]||'new';
await p.go('http://127.0.0.1:8871/?scenario=closed');await p.sleep(9000);let c=await p.card();
console.log('closed',JSON.stringify({clock:c.clock,status:c.status,head:c.head,line:c.line,score:c.score,money:c.money,low:c.low,small:c.small}));await p.pic(`pics/closed_${tag}.png`);
await p.go('http://127.0.0.1:8871/?scenario=held_win');await p.sleep(7000);c=await p.card();
console.log('held',JSON.stringify({clock:c.clock,head:c.head,money:c.money,low:c.low,paidTip:c.paidTip,cost:await p.js('JSON.stringify(ApexInsights.view().cost)')}));
console.log('errors',p.errors.slice(0,5));p.close();
