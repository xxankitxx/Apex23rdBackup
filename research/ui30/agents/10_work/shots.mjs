import fs from 'node:fs';import {execFileSync} from 'node:child_process';
const url='file:///D:/ApexOptions/research/ui30/agents/10_work/card.html',ids=['flat','wait','bought','pro','split','con','miss','old','lost','sold','closed'],r=process.argv[2]||'r1';
const probe=`(()=>{const c=document.getElementById('card'),o=[];c.querySelectorAll('*').forEach(e=>{if(e.closest('svg'))return;if(e.scrollWidth>e.clientWidth+1&&e.clientWidth>0)o.push((e.id||e.className)+' w'+e.scrollWidth+'>'+e.clientWidth);if(!e.className?.includes?.("track")&&!["total","pnl"].includes(e.id)&&e.scrollHeight>e.clientHeight+3&&e.clientHeight>0&&getComputedStyle(e).display!=='inline')o.push((e.id||e.className)+' h'+e.scrollHeight+'>'+e.clientHeight)});
const slots=['tag','book','leg','pnl','pct','f1','f2','last','total','word','chg','spark','rows','sum'].map(i=>{const b=document.getElementById(i).getBoundingClientRect();return Math.round(b.top)+'/'+Math.round(b.height)}).join(' ');
const pts=[...document.querySelectorAll('#rows .p')].map(e=>{const m=e.textContent.match(/([+−]?)(\\d+)$/);return m?(m[1]==='−'?-1:1)*m[2]:0}).reduce((a,b)=>a+b,0);
const t=document.getElementById('total').textContent.replace('−','-').replace('+','');
return {bottom:Math.round(c.getBoundingClientRect().bottom),slots,adds:pts===+t,t,over:o}})()`;
const jobs=[];for(const[w,h]of[[1366,768],[1920,1080]])for(const i of ids)jobs.push({url,w,h,load:900,js:`freeze();ltShow('${i}');new Promise(r=>setTimeout(r,650)).then(()=>${probe})`,wait:50,out:`shots/${r}_${w}_${i}.png`});
fs.writeFileSync('j.json',JSON.stringify(jobs));console.log(execFileSync('node',['cdp.mjs','j.json'],{encoding:'utf8'}));
