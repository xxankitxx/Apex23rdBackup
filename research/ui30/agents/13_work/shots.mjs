import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/13_work'; fs.mkdirSync(W+'/shots',{recursive:true});
const c=await chrome(9813,W+'/prof'); await c.size(1366,768);
const J=(m,x='')=>fetch(`http://127.0.0.1:8813/mode/${m}?x=${x}`);
const T=`JSON.stringify({head:document.querySelector('header.bar').innerText.replace(/\\s*\\n\\s*/g,' | '),pos:document.getElementById('pos').innerText.replace(/\\s*\\n\\s*/g,' | '),acc:document.getElementById('liveAccounts').innerText.replace(/\\s*\\n\\s*/g,' | '),stale:document.getElementById('stale').textContent,tag:document.getElementById('posband').dataset.state,h:[...document.querySelectorAll('header.bar,#pos,.pb-id,.pb-pnl,.pb-rail,.pb-path,.pb-hud,.pb-expl,.pb-size,.pb-greeks,.pb-clock,#liveAccounts,#posband')].map(e=>[e.id||e.className,Math.round(e.getBoundingClientRect().top+scrollY),Math.round(e.offsetHeight)])})`;
const out={}; const list=process.argv[2]?process.argv[2].split(',').map(s=>s.split('/')):[['pre'],['flat0'],['pending'],['fresh'],['held'],['heldloss'],['near'],['orb'],['orblock'],['held','mark'],['held','pend'],['held','nofee'],['held','login'],['flat'],['flat','paused'],['flat','battery'],['flat','frozen'],['closed']];
for(const [m,x] of list){await J(m,x||''); await c.send('Page.navigate',{url:'http://127.0.0.1:8813/'}); await sleep(6000); const k=m+(x?'_'+x:''); await c.shot(`${W}/shots/${k}.png`); out[k]=JSON.parse(await c.ev(T)); console.log(k,JSON.stringify(out[k]));}
if(!process.argv[2]){ // transitions: receipt and entry flash
 for(const [a,b] of [['held','receiptwin'],['near','receiptloss'],['flat0','fresh']]){await J(a);await c.send('Page.navigate',{url:'http://127.0.0.1:8813/'});await sleep(5000);await J(b);await sleep(2500);await c.shot(`${W}/shots/to_${b}.png`);out['to_'+b]=JSON.parse(await c.ev(T));console.log('to_'+b,JSON.stringify(out['to_'+b]),await c.ev("document.getElementById('tradeflash').innerText+'|'+document.getElementById('tradeflash').hidden"));}
 await J('held');await c.send('Page.navigate',{url:'http://127.0.0.1:8813/'});await sleep(6000);
 fs.writeFileSync(W+'/measure_1366.json',await c.ev(fs.readFileSync(W+'/measure.js','utf8')));
 await c.size(1366,1800);await sleep(1500);await c.shot(W+'/shots/held_tall.png');
 await c.size(1920,1000);await sleep(1500);await c.shot(W+'/shots/held_1920.png');}
fs.writeFileSync(W+'/texts.json',JSON.stringify(out,null,1)); await c.close();
