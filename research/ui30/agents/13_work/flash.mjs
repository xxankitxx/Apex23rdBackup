import {chrome,sleep} from './cdp.mjs';
const W='D:/ApexOptions/research/ui30/agents/13_work';
const c=await chrome(9813,W+'/prof4'); await c.size(1366,768);
const J=(m,x='')=>fetch(`http://127.0.0.1:8813/mode/${m}?x=${x}`);
await J('near');await c.send('Page.navigate',{url:'http://127.0.0.1:8813/'});
for(let i=0;i<150;i++){await sleep(400);if(await c.ev("typeof S!=='undefined'&&!!S&&!!S.pos"))break;}
await sleep(3000);await J('receiptloss');
for(let i=0;i<60;i++){if(await c.ev("!tradeflash.hidden"))break;await sleep(150);}
console.log(await c.ev("JSON.stringify({hidden:tradeflash.hidden,rect:tradeflash.getBoundingClientRect().toJSON(),area:getComputedStyle(tradeflash).gridArea,doc:document.documentElement.scrollHeight,scroll:scrollY,vh:innerHeight})"));
await c.shot(W+'/shots/C_flash.png');
await c.ev("tradeflash.scrollIntoView({block:'center'})");await sleep(300);await c.shot(W+'/shots/C_flash_scrolled.png');
await c.close();
