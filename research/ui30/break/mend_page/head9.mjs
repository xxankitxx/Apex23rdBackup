// node head_measure.mjs [url or scene] : the header's natural widths and every neighbour's gap, with the longest values, at nine widths
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const [,,sc='flat',mode='check',pre]=process.argv,here='D:/ApexOptions/research/ui30/break/mend_page/run',sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=path.join(here,'chrome_h_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9873','--user-data-dir='+profile,'--window-size=1366,768','--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const waiting=new Map(),errors=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;waiting.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
const WIDTHS=[1280,1366,1440,1536,1600,1680,1707,1920,2560];
const SPOT='<b class="down">−1,332.10 (−5.25%)</b><span class="mist">vs close</span>';
const T={flat:{cap:'₹12,34,567',lab:'Paper capital',day:'<span class="down">−₹1,23,456 today</span>',phase:'buys until 14:45',feed:'Live',snd:'Tab muted'},
 held:{cap:'₹12,34,567',lab:'Equity',day:'<span class="down">−₹1,23,456 today</span>',phase:'buys until 14:45',feed:'Live',snd:'Tab muted'},
 last:{cap:'₹12,34,567',lab:'Paper capital',day:'<span class="down">−₹1,23,456 today</span>',phase:'last buys · until 14:45',feed:'Live',snd:'Enable tab sound'},
 lastheld:{cap:'₹12,34,567',lab:'Equity',day:'<span class="down">−₹1,23,456 today</span>',phase:'last buys · until 14:45',feed:'Live',snd:'Enable tab sound'},
 paused:{cap:'₹12,34,567',lab:'Equity',day:'<span class="down">−₹1,23,456 today</span>',phase:'buys paused',feed:'Reconnecting · paused 12 s',snd:'Enable tab sound'},
 login:{cap:'₹12,34,567',lab:'Paper capital',day:'<span class="down">−₹1,23,456 today</span>',phase:'buys paused',feed:'Broker login refused · paused',snd:'Enable tab sound'},
 auction:{cap:'₹12,34,567',lab:'Paper capital',day:'<span class="down">−₹1,23,456 today</span>',phase:'auction',feed:'Live',snd:'Enable tab sound',spotlab:'Nifty, auction'},
 auction0:{cap:'₹12,34,567',lab:'Paper capital',day:'<span class="down">−₹1,23,456 today</span>',phase:'auction',feed:'Live',snd:'Enable tab sound'},
 usual:{cap:'₹1,20,810',lab:'Paper capital',day:'<span class="up">+₹20,810 today</span>',phase:'buys until 14:45',feed:'Live',snd:'Tab muted',vixchg:'<b class="up">+0.42</b>'}};
const put=t=>`(()=>{const $=i=>document.getElementById(i);if(!window.__still){window.__still=1;render=()=>{};liveHeader=()=>{};soundLabel=()=>{};renderDayPnl=()=>{};hdrNum=()=>{};if(typeof checkStale==='function')checkStale=()=>{};}
 $('mode').textContent='Paper · live';$('spot').textContent='25,393.90';$('spotsub').innerHTML=${JSON.stringify(SPOT)};$('vix').textContent='13.12';if($('vixchg')){$('vixchg').innerHTML=${JSON.stringify(t.vixchg||'<b class="up">+10.25</b><i>FEAR</i>')};$('hdrange').innerHTML='<small>Fut</small>H 25,479.30<span>L 25,347.10</span>';}document.querySelector('#t-spot .lbl').textContent=${JSON.stringify(t.spotlab||'Nifty')};$('clock').textContent='14:44:44';
 $('caplabel').textContent=${JSON.stringify(t.lab)};$('cap').textContent=${JSON.stringify(t.cap)};$('daypnl').innerHTML=${JSON.stringify(t.day)};$('phase').hidden=false;$('phase').textContent=${JSON.stringify(t.phase)};$('feed').textContent=${JSON.stringify(t.feed)};{const b=$('snd'),T=${JSON.stringify(t.snd)};delete b.textContent;b.textContent=T;Object.defineProperty(b,'textContent',{configurable:true,get:()=>T,set(){}});}$('stale').hidden=true;})()`;
// a link in the second, hidden row of .links is not on the screen
const LOOK=`(()=>{const gone=e=>{const a=e.closest('.links a, .hgive > span');if(!a)return false;const b=a.parentElement.getBoundingClientRect(),r=a.getBoundingClientRect();return r.top>=b.bottom-1;};const top=document.querySelector('.bar-top'),out=[],w=document.createTreeWalker(top,4),bad=[];
 while(w.nextNode()){const t=w.currentNode;if(!t.data.trim()||t.parentElement.closest('select')||!t.parentElement.checkVisibility()||gone(t.parentElement))continue;const g=document.createRange();g.selectNodeContents(t);const rs=[...g.getClientRects()].filter(r=>r.width>0);if(!rs.length)continue;
  if(rs.length>1)bad.push('wraps: '+t.data);const u=t.parentElement.closest('.hunder');out.push({t:t.data.trim(),l:rs[0].left,r:rs[rs.length-1].right,y:rs[0].top,b:rs[0].bottom,u:u?u.id:'',ht:(t.parentElement.closest('.ht')||{}).id||''});}
 for(const e of top.querySelectorAll('select,#dot,.tri,.mark em,#phase,#snd,.jumps a'))if(e.checkVisibility()&&!gone(e)){const r=e.getBoundingClientRect();out.push({t:'<'+(e.id||e.className||e.textContent)+'>',l:r.left,r:r.right,y:r.top,b:r.bottom,box:e.textContent.trim()});}
 out.sort((a,b)=>a.l-b.l);let min=1e9,where='';
 for(let i=0;i<out.length;i++)for(let j=i+1;j<out.length;j++){const a=out[i],b=out[j];if(a.box&&a.box===b.t||b.box&&b.box===a.t)continue;if(a.box&&a.box.includes(b.t)||b.box&&b.box.includes(a.t))continue;if(Math.min(a.b,b.b)-Math.max(a.y,b.y)<5)continue;if(!!a.u!==!!b.u&&a.ht&&a.ht===b.ht)continue;const gap=Math.max(b.l-a.r,a.l-b.r);if(gap<min){min=gap;where=a.t+' | '+b.t;}}
 if(min<4)bad.push('only '+Math.round(min*10)/10+' px between '+where);
 const bt=top.getBoundingClientRect();for(const o of out)if(o.r>innerWidth-6||o.l<6)bad.push('off the edge: '+o.t);
 if(Math.round(bt.height)!==44)bad.push('header line is '+bt.height+' px high');if(top.scrollWidth>top.clientWidth)bad.push('overflow '+top.scrollWidth+' > '+top.clientWidth);
 const kids=[...top.children].map(c=>[c.id||c.className,Math.round(c.getBoundingClientRect().width)]);
 return {bad:[...new Set(bad)],min:Math.round(min*10)/10,where,kids,links:[...document.querySelectorAll('.jumps a')].filter(a=>a.checkVisibility()&&!gone(a)).map(a=>a.textContent).join(' '),label:document.getElementById('caplabel').checkVisibility(),hl:[...document.querySelectorAll('.hgive > span, .hunder')].filter(x=>x.checkVisibility()&&x.textContent.trim()&&(x.classList.contains('hunder')||!gone(x))).map(x=>x.id==='hdrange'?'H/L':'VIXchg').join('+'),spare:top.dataset.spare||'',under:[...document.querySelectorAll('.hunder')].filter(x=>x.checkVisibility()&&x.textContent.trim()).map(x=>{const r=x.getBoundingClientRect(),p=x.parentElement.getBoundingClientRect();return [x.id,Math.floor(Math.min(r.left,p.left)),Math.ceil(Math.max(r.right,p.right))];})};})()`;
let fails=0;
try{
  let port;for(let i=0;i<900&&!port;i++){await sleep(100);try{await (await fetch('http://127.0.0.1:9873/json/version')).json();port=9873;}catch{}}
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=waiting.get(d.id);waiting.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);};
  await send('Runtime.enable');await send('Page.enable');
  await send('Emulation.setDeviceMetricsOverride',{width:1366,height:800,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:/^http/.test(sc)?sc:'http://127.0.0.1:8873/?scenario='+sc});
  for(let i=0;i<1500;i++){await sleep(200);try{if(await js('document.readyState==="complete"&&!!(window.__rig?window.__rig.ready!==false:document.getElementById("sampleTag"))'))break;}catch{}}
  await sleep(6000);
  console.log('fonts',await js(`JSON.stringify([...document.fonts].filter(x=>x.status==='loaded').map(x=>x.family+' '+x.weight))`));
  if(mode==='width'){await js(`document.head.insertAdjacentHTML('beforeend','<style>.bar-top>*{flex:none!important}.bar-top *{white-space:nowrap!important}.jumps a:not([hidden]),.m-label{display:inline-block!important}</style>')`);
    await send('Emulation.setDeviceMetricsOverride',{width:Number(pre)||2560,height:800,deviceScaleFactor:1,mobile:false});await sleep(400);
    for(const [k,t] of Object.entries(T)){await js(put(t));await sleep(300);const o=await js(LOOK);console.log(k,'sum',o.kids.reduce((a,x)=>a+x[1],0),JSON.stringify(o.kids),o.links);}
    console.log('links',await js(`JSON.stringify([...document.querySelectorAll('.jumps a')].map(a=>[a.textContent,Math.round(a.getBoundingClientRect().width)]))`),'label',await js(`Math.round(document.getElementById('caplabel').getBoundingClientRect().width)`));
  }else if(mode==='watch'){   // node head9.mjs SCENE watch WIDTH SECONDS : how often each header part comes or goes on the running page
    const W=Number(pre)||1536,secs=Number(process.argv[5])||70;await send('Emulation.setDeviceMetricsOverride',{width:W,height:800,deviceScaleFactor:1,mobile:false});await sleep(800);
    const SEE=`(()=>{const gone=a=>{const b=a.parentElement.getBoundingClientRect(),r=a.getBoundingClientRect();return r.top>=b.bottom-1;};const o=[...document.querySelectorAll('.jumps .links a')].filter(a=>a.checkVisibility()&&!gone(a)).map(a=>a.textContent);for(const x of document.querySelectorAll('.hgive > span'))if(x.checkVisibility()&&x.textContent.trim()&&!gone(x))o.push(x.id);for(const x of document.querySelectorAll('.hunder'))if(x.checkVisibility()&&x.textContent.trim())o.push(x.id);const t=document.querySelector('.bar-top');return JSON.stringify({o,h:Math.round(t.getBoundingClientRect().height),ov:t.scrollWidth>t.clientWidth,feed:document.getElementById('feed').textContent,day:document.getElementById('daypnl').textContent,hd:(document.getElementById('hdrange')||{}).textContent||'',vc:(document.getElementById('vixchg')||{}).textContent||''});})()`;
    let last=null,n=0;const chg={},sets={},t0=Date.now();let texts={};
    while(Date.now()-t0<secs*1000){const v=JSON.parse(await js(SEE));n++;const k=v.o.join(' ');sets[k]=(sets[k]||0)+1;if(v.h!==44||v.ov)fails++;texts[v.feed]=1;
      if(last)for(const x of new Set([...v.o,...last]))if(v.o.includes(x)!==last.includes(x))chg[x]=(chg[x]||0)+1;last=v.o;await sleep(200);}
    const v=JSON.parse(await js(SEE));console.log('watch',W,'px',secs,'s',n,'looks · came or went:',JSON.stringify(chg),'· sets seen:',JSON.stringify(sets),'· feed words:',Object.keys(texts).join(' | '),'· now:',v.day,'|',v.hd,'|',v.vc);
  }else for(const W of WIDTHS){await send('Emulation.setDeviceMetricsOverride',{width:W,height:800,deviceScaleFactor:1,mobile:false});await sleep(500);
    for(const [k,t] of Object.entries(T)){await js(put(t));await sleep(120);const o=await js(LOOK);if(o.bad.length)fails++;
      console.log(String(W).padEnd(5),k.padEnd(9),o.bad.length?'BAD '+o.bad.slice(0,4).join('; '):'ok','· closest',o.min,'('+o.where+') ·',o.links,o.label?'+label':'','['+o.hl+']',o.spare);
      if(pre&&(k==='flat'||k==='lastheld')){const p=await send('Page.captureScreenshot',{format:'png',clip:{x:0,y:0,width:W,height:80,scale:1}});fs.writeFileSync(`${here}/${pre}_${W}_${k}.png`,Buffer.from(p.data,'base64'));console.log('UNDER',W,k,JSON.stringify(o.under));}}}
  console.log('FAILS',fails,'errors',errors.length,errors[0]||'');
}catch(e){console.log('FAILED',e.stack);}
finally{try{await send('Browser.close');}catch{}setTimeout(()=>{chrome.kill();try{fs.rmSync(profile,{recursive:true,force:true});}catch{}process.exit(0);},800);}
