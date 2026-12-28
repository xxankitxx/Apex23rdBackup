// K4: does the trial page (style rule) draw the inner folds properly once they are scrolled into view?
import {open} from './cdp.mjs';
const p=await open([1366,768]);await p.go('http://127.0.0.1:8874/?scenario=held_win&warm=60');await p.sleep(3000);
await p.js(`(()=>{for(const d of document.querySelectorAll('details'))d.open=true;})()`);await p.sleep(2500);
const at=async(sel,name)=>{const r=await p.js(`(async()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e)return null;e.scrollIntoView({block:'start'});await new Promise(r=>setTimeout(r,900));e.scrollIntoView({block:'start'});await new Promise(r=>setTimeout(r,500));const b=e.getBoundingClientRect();const c=[...e.querySelectorAll('canvas')].filter(x=>x.checkVisibility()).map(x=>{const g=x.getContext('2d');let ink=0;try{const d=g.getImageData(0,0,Math.min(x.width,400),Math.min(x.height,200)).data;for(let i=3;i<d.length;i+=4)if(d[i])ink++;}catch(e){ink=-1;}return [x.id||x.className,x.width,x.height,ink];});return {top:Math.round(b.top),h:Math.round(b.height),docH:document.documentElement.scrollHeight,canvases:c};})()`);console.log(name,JSON.stringify(r));await p.pic(`pics/fix_${name}_1366.png`);};
await at('#insStocks','insStocks');await at('#labdetail','labdetail');await at('#fold-money','money');
console.log('errors',JSON.stringify(p.errors.slice(0,3)));p.close();process.exit(0);
