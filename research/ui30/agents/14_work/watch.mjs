import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/14_work';const kill=setTimeout(()=>process.exit(1),100000);
const c=await chrome(9815,W+'/prof_s'); await c.size(1366,768); await c.send('Page.navigate',{url:'http://127.0.0.1:8814/snap/held'}); await sleep(3000);
await c.ev(`document.querySelector('#insWatch').scrollIntoView();1`); await sleep(1500);
console.log(await c.ev(`JSON.stringify(['#insWatch','#sessionWatch','#insAnchors','#insPositioning'].map(q=>{const e=document.querySelector(q),t=e.innerText;return [q,t.split(/\\s+/).filter(x=>/[A-Za-z]/.test(x)).length,(t.match(/\\d[\\d,.]*/g)||[]).length,e.offsetHeight,t.slice(0,700)]}))`));
await c.shot(W+'/shots/held_insWatch.png');await c.close();clearTimeout(kill);process.exit(0);
