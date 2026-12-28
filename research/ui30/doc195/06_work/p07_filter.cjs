// The page's OWN script, run in node on a tiny stand-in for the page (no browser). Counts what each filter and search shows.
const fs=require('fs'),vm=require('vm'); const F=process.argv[2]||'D:/ApexOptions/docs/195M_SEARCHABLE_TRADE_REVIEW_25DEC.html';
const src=fs.readFileSync(F,'utf8'); const un=s=>s.replace(/<[^>]+>/g,'').replace(/&nbsp;/g,'\u00a0').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#x27;|&#39;/g,"'").replace(/&amp;/g,'&');
const rows=[...src.matchAll(/<details data-date="([^"]*)" data-state="([^"]*)"[^>]*>([\s\S]*?)<\/details>/g)].map(m=>({hidden:false,dataset:{date:m[1],state:m[2]},textContent:un(m[3])}));
const el=()=>({value:'',textContent:'',h:{},addEventListener(e,f){(this.h[e]=this.h[e]||[]).push(f)},fire(e){(this.h[e]||[]).forEach(f=>f())}}); const E={'#day':el(),'#state':el(),'#find':el(),'#count':el(),'#reset':el()};
const scripts=[...src.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/g)].map(m=>m[1]); console.log('scripts on the page',scripts.length,'rows',rows.length);
const ctx={document:{querySelector:s=>E[s],querySelectorAll:s=>s.startsWith('details')?rows:[]}}; vm.runInNewContext(scripts[scripts.length-1],ctx);
const show=(d,s,q)=>{E['#day'].value=d;E['#state'].value=s;E['#find'].value=q;E['#find'].fire('input');const v=rows.filter(r=>!r.hidden).length;return E['#count'].textContent+(parseInt(E['#count'].textContent)===v?'':' BUT '+v+' visible')};
const opts=[...src.matchAll(/<option value="([^"]*)">([^<]*)<\/option>/g)].map(m=>[m[1],m[2]]);
let bad=0; for(const [v,t] of opts.filter(o=>/^2026/.test(o[0]))){const n=parseInt(show(v,'','')),want=parseInt(t.split('·')[1]);if(n!==want){bad++;console.log('day menu wrong',t,n)}} console.log('day menu: days',opts.filter(o=>/^2026/.test(o[0])).length,'wrong counts',bad);
for(const [v,t] of opts.filter(o=>!/^2026/.test(o[0])&&o[0])) console.log('outcome menu:',t,'->',show('',v,''));
E['#reset'].fire('click'); console.log('reset ->',E['#count'].textContent,'day',JSON.stringify(E['#day'].value),'state',JSON.stringify(E['#state'].value),'find',JSON.stringify(E['#find'].value));
for(const q of ['Pullback','Opening range','Breakout','Leader','Live account','apex_edge','spot_orb45','RAW','24 Dec','Dec 24','24-12','2026-12-24','9:28','09:28','put','PE','call','CE','25500 PE','25500 CE','stop','target','STOP','time','expiry','won','win','loss','lost','Inferred','not passed','price alignment']) console.log('search',JSON.stringify(q),'->',show('','',q));
console.log('day + loss: 2026-12-24 ->',show('2026-12-24','loss',''),'| 8 Dec wins ->',show('2026-12-08','win',''));
