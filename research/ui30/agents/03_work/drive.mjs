import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/03_work',B='http://127.0.0.1:8803',PT=process.argv[2]||'0';
await fetch(B+'/patch/'+PT); const mode=m=>fetch(B+'/mode/'+m); await mode('held');
const c=await chrome(9803,W+'/prof'+PT); await c.size(1366,768);
await c.send('Page.navigate',{url:B+'/'}); await sleep(20000);
await c.ev(`(()=>{
 const ids=['stale','posCall','pos','liveAccounts','peerBooks','heldcard','insContent','insCall','insDetails','sessionEvidence','insWatch','tcard','agree','phold','voicecard','swatch','posband','netForecast'];
 const R=window.__r={log:[]}; const h=id=>{const e=document.getElementById(id);return e&&e.getClientRects().length?Math.round(e.getBoundingClientRect().height):0;};
 const top=id=>{const e=document.getElementById(id);return e&&e.getClientRects().length?Math.round(e.getBoundingClientRect().top+scrollY):null;};
 let last=null;
 const f=()=>{const o={header:Math.round(document.querySelector('header.bar').getBoundingClientRect().height)};for(const i of ids)o[i]=h(i);o.top_LIVE=top('marketEvidence');o.top_decision=top('voicecard');o.top_trades=top('sessionTrades');
  if(last)for(const k in o)if(Math.abs((o[k]??0)-(last[k]??0))>2)R.log.push([k,last[k],o[k]]);last=o;requestAnimationFrame(f);};f();})()`);
const all={};
for(const [m,t,s] of [['held',4000,'held'],['guard',5000,'guard'],['held',8000,'back'],['stale',10000,'stale'],['held',8000],['lag',3000,'lag'],['held',8000],['thin',8000,'thin'],['held',5000],['flat',5000],['held',8000]]){
 const n=await c.ev('__r.log.length');await mode(m);await sleep(t);if(s)await c.shot(W+'/p'+PT+'_'+s+'.png');
 const r=JSON.parse(await c.ev(`JSON.stringify({log:__r.log.slice(${n}),head:document.getElementById('insHeadline').textContent})`));
 const vis=r.log.filter(x=>!x[0].startsWith('top_')&&(x[1]===0)!==(x[2]===0));
 console.log('##',m,'|',r.head.slice(0,110),'\n   on/off',vis.length,vis.map(x=>x[0]+(x[2]?'+':'-')).join(' '),'\n   moves',r.log.filter(x=>x[0].startsWith('top_')||x[0]==='header').map(x=>x[0]+':'+x[1]+'>'+x[2]).join(' '));
}
await c.close();process.exit(0);
