'use strict';
// Read only on the page files. Draws the lights row of panels.js with a stand-in page, for a call and a put, before and after a first reading.
const fs=require('node:fs');
const els={lights:{innerHTML:''}},on={};
global.document={readyState:'complete',getElementById:id=>els[id]||null,querySelector:()=>null,querySelectorAll:()=>[],
  addEventListener:(k,f)=>{(on[k]=on[k]||[]).push(f);},createElement:()=>({style:{},classList:{add(){},remove(){},toggle(){}},appendChild(){},setAttribute(){}}),body:{classList:{contains:()=>false,add(){},remove(){}}}};
global.window=global;global.location={search:'',hash:''};global.localStorage={getItem:()=>null,setItem(){}};
global.fetch=()=>Promise.reject(new Error('no network in this check'));global.setInterval=()=>0;global.setTimeout=()=>0;
process.on('unhandledRejection',()=>{});
let v=null;global.ApexInsights={view:()=>v};
new Function('window','document',fs.readFileSync(process.env.PANELS||'D:/ApexOptions/apex/static/panels.js','utf8'))(global,global.document);
const show=(name,x)=>{v=x;(on['apex:view']||[]).forEach(f=>f());
  const four=(els.lights.innerHTML.split('lt-four')[1]||'').replace(/<[^>]+>/g,' ').replace(/^[^>]*>/,'').replace(/\s+/g,' ').trim();console.log(name.padEnd(34),'|',four);};
const real=(b)=>[{label:'15m '+b+' below',state:'fail'},{label:'Futures',state:'pass'},{label:'5m bounce',state:'wait'},{label:'1m hold',state:'wait'}];
show('call, with a reading',{state:'live',side:'CE',strike:25450,rows:[],avwap:real('put')});
show('call, no AVWAP reading yet',{state:'live',side:'CE',strike:25450,rows:[],avwap:[]});
show('put, no AVWAP reading yet',{state:'live',side:'PE',strike:25450,rows:[],avwap:[]});
show('nothing at all',null);
