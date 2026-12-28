// K4: node run.mjs [--url U] [--now] [--size WxH] [--wait S] [--js file.js] [--pic file.png] [--full] [--clip x,y,w,h]
import fs from 'node:fs';import {open} from './cdp.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},has=k=>process.argv.includes('--'+k);
const size=arg('size')?arg('size').split('x').map(Number):null;
const p=await open(size);
if(arg('url'))await p.go(arg('url'),{now:has('now')});
if(arg('wait'))await p.sleep(Number(arg('wait'))*1000);
if(arg('js')){const r=await p.js(fs.readFileSync(arg('js'),'utf8'));console.log(typeof r==='string'?r:JSON.stringify(r,null,1));}
if(arg('pic')){let clip=null;if(arg('clip'))clip=arg('clip').split(',').map(Number);else if(has('full')){const h=await p.js('Math.min(14000,document.documentElement.scrollHeight)');const w=await p.js('innerWidth');clip=[0,0,w,h];}
  await p.pic(arg('pic'),clip);console.log('picture',arg('pic'));}
if(p.errors.length)console.log('page errors:',[...new Set(p.errors)].slice(0,8));
p.close();process.exit(0);
