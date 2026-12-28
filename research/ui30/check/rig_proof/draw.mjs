// The page's own drawing code on the rig's data, without a browser: a stand-in document that keeps what is written into it.
// Shows what the panels say, and that nothing throws.   node draw.mjs --rig ../../rig --page old|new --scenario full_apex --at 09:33:00
import fs from 'node:fs';import path from 'node:path';import vm from 'node:vm';import {open,HERE,ROOT,clock} from './rigrun.mjs';
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},page=path.join(ROOT,arg('page','old')==='old'?'research/ui30/build/static_before':'apex/static');
const r=await open({rig:path.resolve(HERE,arg('rig')),label:'draw',page,tape:arg('tape')&&path.resolve(HERE,arg('tape')),query:{scenario:arg('scenario'),at:arg('at'),warm:'2',observer:'0'}});
let s=null;for(let i=0;i<9;i++)for(const x of await r.step())s=x;
const files={};for(const n of ['side_watch','premium_hold','forecast_lab','indicators','agree','trade_card','nifty_breadth','shadow_books','money_map'])files[n]=await r.file(n);
await r.close();
const now=s.gateway_time_s*1000,made=new Map(),errors=[];
// anything the page asks of an element is allowed; only what it writes is kept
const node=id=>{if(!made.has(id))made.set(id,new Proxy({id,innerHTML:'',textContent:'',className:'',value:'',hidden:false,open:false,dataset:{},scrollTop:0,children:[],childNodes:[],options:[],classList:{add(){},remove(){},toggle(){},contains:()=>false}},
  {get:(o,k)=>k in o?o[k]:k==='querySelectorAll'?()=>[]:k==='querySelector'||k==='closest'?()=>null:k==='getContext'?()=>any:k==='getBoundingClientRect'?()=>({width:600,height:80,left:0,top:0}):k==='style'?(o.style=new Proxy({},{get:(q,w)=>w==='setProperty'||w==='removeProperty'?()=>{}:q[w]??'',set:(q,w,v)=>{q[w]=v;return true;}})):typeof k==='string'&&/^(client|offset|scroll)(Width|Height|Top|Left)$/.test(k)?600:typeof k==='symbol'?undefined:any,set:(o,k,v)=>{o[k]=v;return true;}}));return made.get(id);};
const any=new Proxy(function(){},{get:(o,k)=>k===Symbol.toPrimitive?()=>'':k==='length'?0:k===Symbol.iterator?function*(){}:any,apply:()=>any,construct:()=>any,set:()=>true});
class Dt extends Date{constructor(...a){a.length?super(...a):super(now);}static now(){return now;}}
const later=[];
const box={console:{log(){},warn:(...a)=>errors.push(a.map(x=>x?.message??String(x)).join(' ')),error:(...a)=>errors.push(a.map(x=>x?.message??String(x)).join(' ')),info(){},debug(){}},Date:Dt,performance:{now:()=>5000},setTimeout:(f,ms)=>{later.push(f);return later.length;},setInterval:()=>0,clearTimeout(){},clearInterval(){},requestAnimationFrame:()=>0,cancelAnimationFrame(){},
  document:new Proxy({getElementById:node,querySelector:q=>/^#[\w-]+$/.test(q)?node(q.slice(1)):null,querySelectorAll:()=>[],createElement:()=>node('made'+made.size),createElementNS:()=>node('made'+made.size),addEventListener(){},removeEventListener(){},visibilityState:'visible',hidden:false,readyState:'complete',body:node('body'),documentElement:node('html'),head:node('head'),title:''},{get:(o,k)=>k in o?o[k]:any,set:(o,k,v)=>{o[k]=v;return true;}}),
  location:{port:'8851',protocol:'http:',host:'127.0.0.1:8851',hostname:'127.0.0.1',search:'',pathname:'/',hash:'',href:'http://127.0.0.1:8851/',reload(){}},navigator:{userAgent:'node',onLine:true},localStorage:{getItem:()=>null,setItem(){},removeItem(){}},sessionStorage:{getItem:()=>null,setItem(){},removeItem(){}},matchMedia:()=>({matches:false,addEventListener(){},addListener(){}}),getComputedStyle:()=>({getPropertyValue:()=>''}),
  fetch:u=>{const n=/live\/([a-z_]+?)_8851\.json/.exec(u)?.[1],v=n?files[n]:null;return Promise.resolve({ok:v!=null,status:v!=null?200:404,headers:{get:()=>null},json:async()=>structuredClone(v),text:async()=>JSON.stringify(v)});},WebSocket:class{addEventListener(){}send(){}close(){}},AbortController,URL,URLSearchParams,ResizeObserver:class{observe(){}disconnect(){}},IntersectionObserver:class{observe(){}disconnect(){}},MutationObserver:class{observe(){}disconnect(){}},CustomEvent:class{},Event:class{},Audio:class{play(){return Promise.resolve();}addEventListener(){}},structuredClone,addEventListener(){},removeEventListener(){},dispatchEvent(){},innerWidth:1536,innerHeight:864,devicePixelRatio:1,alert(){},queueMicrotask,Intl,Option:class{},Element:class{},HTMLElement:class{},Node:class{},Image:class{},DOMParser:class{}};
box.window=box;box.self=box;box.globalThis=box;const ctx=vm.createContext(box);
const order=[...fs.readFileSync(path.join(page,'index.html'),'utf8').matchAll(/<script src="\/static\/([\w-]+\.js)"/g)].map(m=>m[1]);
for(const f of order)try{vm.runInContext(fs.readFileSync(path.join(page,f),'utf8'),ctx,{filename:f});}catch(e){errors.push(`${f} while loading: ${e.message}`);}
const settle=async()=>{for(let i=0;i<6;i++)await new Promise(q=>setImmediate(q));};await settle();
const call=(name,...a)=>{const f=vm.runInContext(`typeof ${name}==='function'?${name}:null`,ctx);if(!f)return errors.push('no function '+name);try{f(...a);}catch(e){errors.push(`${name}: ${e.message} ${e.stack.split('\n')[1]?.trim()}`);}};
s.gateway_time_s=now/1000;box.S=s;
call('renderVoice',s);call('renderForecast',s);
await settle();
const text=x=>String(x).replace(/<style[\s\S]*?<\/style>/g,'').replace(/<[^>]+>/g,' ').replace(/&[a-z]+;/g,' ').replace(/\s+/g,' ').trim();
console.log(`page ${arg('page','old')} · ${arg('scenario')} ${clock(s.published_s)} · held ${s.pos?.key??'nothing'}`);
console.log('scripts loaded:',order.length,'· errors:',errors.length?'\n   '+[...new Set(errors)].join('\n   '):'none');
const show=(arg('show')||'swatch,phold,indc,indb,v,fcgrid,fcsay,lab').split(','),has=new RegExp(arg('has','.'),'i');
for(const [id,e] of [...made].sort((a,b)=>a[0]<b[0]?-1:1))if(show.some(q=>id.startsWith(q))){const t=text(e.innerHTML||e.textContent||'');if(t&&has.test(t))console.log(`  ${id.padEnd(12)} ${t.slice(0,Number(arg('len',420)))}`);}
process.exit(0);
