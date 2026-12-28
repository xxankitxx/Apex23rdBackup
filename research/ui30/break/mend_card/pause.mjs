// K2-8, K2-9 on the page: the feed sends nothing from second 15 to 35 (scenario gap20). Texts and a picture at 12 s (live), 31 s (pause) and 50 s (back).
import {open} from './cdp.mjs';
const p=await open([1366,768]),tag=process.argv[2]||'new';
await p.go('http://127.0.0.1:8871/?scenario=gap20');const t0=Date.now(),at=s=>p.sleep(Math.max(0,t0+s*1000-Date.now()));
for(const s of [12,31,50]){await at(s);const c=await p.card();console.log(s+' s',JSON.stringify({clock:c.clock,head:c.head,score:c.score,money:c.money,tiles:c.tiles.map(x=>x.replace(/^.*?([0-9]+ s old|waiting.*)?$/,'$1')).join('|'),small:c.small,paidTip:c.paidTip}));if(s===31)await p.pic(`pics/gap20_${tag}_31s.png`);}
console.log('errors',p.errors.slice(0,5));p.close();
