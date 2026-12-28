import fs from 'node:fs';import {execFileSync} from 'node:child_process';
const url='file:///D:/ApexOptions/research/ui30/agents/10_work/card.html#x';
const run=`freeze();(async()=>{const ids=['tag','book','leg','pnl','total','word','chg','spark','rows','sum'],g=()=>ids.map(i=>{const r=document.getElementById(i).getBoundingClientRect();return Math.round(r.top)+'/'+Math.round(r.height)}).join(' ');
const slots=new Set(),bad=[],tot=[];let seen=0;const st=['flat','wait','bought','pro','split','con','miss','old','lost','sold','closed'];
for(let k=0;k<st.length;k++){ltShow(st[k],k>0);for(let t=0;t<7;t++){ltTick();seen++;slots.add(g());const T=+total.textContent.replace('−','-');let s=0;document.querySelectorAll('#rows .p').forEach(e=>{const m=e.textContent.match(/([+−]?)(\\d+)$/);if(m)s+=(m[1]==='−'?-1:1)*m[2]});if(s!==T)bad.push(st[k]+s+'/'+T);tot.push(T);if(document.querySelectorAll('#rows li').length!==9||!total.textContent)bad.push('gone')}}
const w=[];for(let i=0;i<6;i++){ltShow('pro');ltName(i);const b=document.getElementById('book');w.push(b.textContent+' '+b.scrollWidth+'/'+b.clientWidth)}ltName(3);
return {seen,layouts:slots.size,bad,tot:tot.join(' '),w}})()`;
const jobs=[[1366,768],[1920,1080]].map(([w,h])=>({url:url+w,w,h,js:run,wait:700,out:`shots/r3_${w}_longname.png`}));
// real clock: automatic run for 9 s
jobs.push({url:url+'auto',w:1366,h:768,js:`thaw();ltAuto();new Promise(r=>{const o=[];const i=setInterval(()=>{o.push(document.getElementById('tag').textContent+' '+document.getElementById('total').textContent);if(o.length>=16){clearInterval(i);r(o)}},1000)})`,out:'shots/r3_auto.png'});
fs.writeFileSync('j2.json',JSON.stringify(jobs));console.log(execFileSync('node',['cdp.mjs','j2.json'],{encoding:'utf8'}));
