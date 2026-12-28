// K6-10: the page opens while the engine has not spoken at all (no history, the engine silent from the first second).
import {open} from './cdp.mjs';
const p=await open([1366,768]);
await p.go('http://127.0.0.1:8871/?scenario=flat&warm=0&fault=engine&secs=120&after=0.1',{now:true});
for(const s of [3,5,5]){await p.sleep(s*1000);const c=await p.card();console.log(JSON.stringify({clock:c.clock,head:c.head,score:c.score,money:c.money,small:c.small,red:await p.js(`[...document.querySelectorAll('#staleBanner, .stale-banner, [id*=stale], [class*=stale]')].map(e=>e.textContent.trim()).filter(Boolean).slice(0,3)`),trade:await p.js('JSON.stringify((({status,at,state,why})=>({status,at,state,why}))(ApexTrade.view()))')}));}
await p.pic('pics/noengine_new.png');console.log('errors',p.errors.slice(0,4));p.close();
