// K3: node ev.mjs go URL | "JS expression" | @file.js | pic NAME [x y w h] 
import fs from 'node:fs';import {open} from './cdp.mjs';
const a=process.argv.slice(2),size=process.env.SIZE?process.env.SIZE.split('x').map(Number):[1366,768];const c=await open(size);
if(a[0]==='go'){await c.send('Page.navigate',{url:a[1]});for(let i=0;i<600;i++){await c.sleep(100);try{if(await c.js('document.readyState==="complete"&&location.href!=="about:blank"&&!!window.__rig'))break;}catch{}}console.log('open',await c.js('JSON.stringify({ready:window.__rig.ready,catchUp:window.__rig.catchUp,endsIn:window.__rig.endsIn})'));}
else if(a[0]==='pic'){const clip=a.length>2?a.slice(2).map(Number):null;await c.pic('D:/ApexOptions/research/ui30/break/K3/pics/'+a[1]+'.png',clip);console.log('picture',a[1]);}
else{const e=a[0].startsWith('@')?fs.readFileSync(a[0].slice(1),'utf8'):a[0];const r=await c.js(e);console.log(typeof r==='string'?r:JSON.stringify(r,null,1));}
if(c.errors.length)console.log('console:',[...new Set(c.errors)].slice(0,10));
c.close();
