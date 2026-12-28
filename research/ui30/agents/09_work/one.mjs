import {chrome,sleep} from './cdp.mjs';
const W='D:/ApexOptions/research/ui30/agents/09_work';
const c=await chrome(9809,W+'/prof'); 
await fetch('http://127.0.0.1:8809/mode/held');
await c.send('Runtime.enable'); await c.size(1366,768);
await c.send('Page.navigate',{url:'http://127.0.0.1:8809/'}); await sleep(9000);
await c.shot(W+'/h1366.png');
console.log(await c.ev(`JSON.stringify({h:document.documentElement.scrollHeight,hd:document.getElementById('insHeadline').textContent,call:document.getElementById('posCall').textContent,stale:document.getElementById('stale').textContent,secs:[...document.querySelectorAll('main > section')].filter(e=>e.offsetHeight).map(e=>[e.id||e.className,Math.round(e.getBoundingClientRect().top),e.offsetHeight,Math.round(e.getBoundingClientRect().left),e.offsetWidth])})`));
await c.close();
