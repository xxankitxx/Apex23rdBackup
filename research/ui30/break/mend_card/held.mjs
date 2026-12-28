// 151 on the installed page: the words under the pointer on PAID, once the cost of the trade is known.
import {open} from './cdp.mjs';
const p=await open([1366,768]);await p.go('http://127.0.0.1:8871/?scenario=held_win');
for(let i=0;i<14;i++){await p.sleep(2000);const c=await p.card();if(c.paidTip||i===13){console.log(JSON.stringify({clock:c.clock,head:c.head,money:c.money,low:c.low,paidTip:c.paidTip,cost:await p.js('JSON.stringify(ApexInsights.view().cost)')}));break;}}
console.log('errors',p.errors.slice(0,4));p.close();
