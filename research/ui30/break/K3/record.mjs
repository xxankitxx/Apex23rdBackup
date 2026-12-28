// K3: node record.mjs NAME scenario at to speed [warm] -> the page's inputs and printed texts, in the scratch folder
import fs from 'node:fs';import zlib from 'node:zlib';import {open} from './cdp.mjs';
const [name,scenario,at,to,speed='1',warm='360',size='1366x768']=process.argv.slice(2),OUT=process.env.K3OUT;
const c=await open(size.split('x').map(Number)),src=fs.readFileSync('D:/ApexOptions/research/ui30/break/K3/inject.js','utf8');
const {identifier}=await c.send('Page.addScriptToEvaluateOnNewDocument',{source:src});
const file=`${OUT}/${name}.jsonl.gz`,gz=zlib.createGzip(),w=fs.createWriteStream(file);gz.pipe(w);let n=0,kinds={};
const url=`http://127.0.0.1:8863/?scenario=${scenario}&at=${at}&to=${to}&speed=${speed}&warm=${warm}&loop=0${process.env.EXTRA||""}`;
await c.send('Page.navigate',{url});for(let i=0;i<900;i++){await c.sleep(100);try{if(await c.js('document.readyState==="complete"&&location.href!=="about:blank"&&!!window.__rig&&!!window.__k3'))break;}catch{}}
const t0=Date.now(),ends=await c.js('window.__rig.endsIn');console.log(new Date().toTimeString().slice(0,8),name,'opened, ends in',ends,'s');
let idle=0;
for(;;){
  await c.sleep(2000);let rows;
  try{rows=JSON.parse(await c.js('JSON.stringify(window.__k3.log.splice(0))'));}catch(e){console.log('lost the page',e.message);break;}
  for(const r of rows){gz.write(JSON.stringify(r)+'\n');n++;kinds[r[0]]=(kinds[r[0]]||0)+1;}
  if((Date.now()-t0)/1000>ends+4)break;
}
console.log(new Date().toTimeString().slice(0,8),name,'done',n,JSON.stringify(kinds),'longest gap ms',await c.js('Math.round(window.__k3.gap)'),'errors',JSON.stringify([...new Set(c.errors)].slice(0,8)));
await c.send('Page.removeScriptToEvaluateOnNewDocument',{identifier});
gz.end();await new Promise(r=>w.on('finish',r));console.log(file,fs.statSync(file).size);c.close();
