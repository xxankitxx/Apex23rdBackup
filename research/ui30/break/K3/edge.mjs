// K3: a second tab of my Chrome that gets every byte from this script: no server, no market tape, a clock I can move.
import fs from 'node:fs';import path from 'node:path';import zlib from 'node:zlib';import {patch} from '../../rig/patch.mjs';import {Minutes} from './rig2/minute.mjs';
const ROOT='D:/ApexOptions',STATIC=process.env.STATIC||ROOT+'/research/ui30/break/K3/snap/static',DAY='2026-12-24';
const late=Object.fromEntries(['indicators','premium_hold','side_watch','forecast_lab','money_map'].map(n=>{try{return [n,JSON.parse(fs.readFileSync(ROOT+'/apex/static/live/'+n+'.json','utf8'))];}catch{return [n,null];}}));
const M=new Minutes(ROOT,DAY,late);
export const ist=t=>new Date((t+19800)*1000).toISOString().slice(0,19).replace('T',' ');
export function row(tape,hhmmss){                                   // one recorded publication with its side files
  const dir=`${ROOT}/research/ui30/rig/tape/${tape}`,head=JSON.parse(fs.readFileSync(dir+'/head.json','utf8')),t0=Date.parse(DAY+'T'+hhmmss+'+05:30')/1000;let s=null,f={};
  for(const [,m] of head.minutes)for(const l of zlib.gunzipSync(fs.readFileSync(path.join(dir,m+'.gz'))).toString('utf8').split('\n')){const r=JSON.parse(l);if(r.s)s=patch(s,r.s);if(r.f){f={...f};for(const k in r.f)f[k]=patch(f[k],r.f[k]);}
    if(r.t>=t0){const files={...f,side_watch:M.side_watch(r.t,0),premium_hold:M.premium_hold(r.t,0),forecast_lab:M.forecast_lab(r.t,0)};const p=s.pos;for(const k of ['agree','trade_card'])if(files[k]?.trade&&p&&Math.abs(files[k].trade.t_in-p.t_in)<.001)files[k]={...files[k],trade:{...files[k].trade,t_in:p.t_in}};
      return structuredClone({s:M.publication(s,r.t),files,items:head.items,t:r.t});}}
}
const TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.mp3':'audio/mpeg','.wav':'audio/wav'};
export async function openEdge({t,items,files,size=[1366,768],store=null}){
  const tab=await (await fetch('http://127.0.0.1:9863/json/new?about:blank',{method:'PUT'})).json();
  const ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  let n=0;const wait=new Map(),errors=[],E={files:{...files},evidence:null,asked:{}};
  const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
  ws.onmessage=async m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id)||[];wait.delete(d.id);if(a)d.error?b(Error(d.error.message)):a(d.result);return;}
    if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    if(d.method==='Runtime.consoleAPICalled'&&['error','log','warning'].includes(d.params.type))errors.push(d.params.type+': '+d.params.args.map(a=>a.value??a.description).join(' ').slice(0,400));
    if(d.method==='Fetch.requestPaused'){const id=d.params.requestId,u=new URL(d.params.request.url),p=decodeURIComponent(u.pathname);
      const give=(code,body,type='application/json',h=[])=>send('Fetch.fulfillRequest',{requestId:id,responseCode:code,responseHeaders:[{name:'Content-Type',value:type},...h],body:Buffer.from(body).toString('base64')}).catch(()=>{});
      if(u.host!=='127.0.0.1:8863')return send('Fetch.failRequest',{requestId:id,errorReason:'BlockedByClient'}).catch(()=>{});
      E.asked[p]=(E.asked[p]||0)+1;
      if(p==='/edge')return give(200,fs.readFileSync(STATIC+'/index.html'),TYPES['.html']);
      if(p==='/api/instruments')return give(200,JSON.stringify(items));if(p==='/api/build')return give(200,'{"label":"edge"}');if(p==='/api/state')return E.state?give(200,JSON.stringify(E.state)):give(404,'');
      if(p==='/api/evidence')return E.evidence?give(200,JSON.stringify(E.evidence),'application/json',[{name:'X-Apex-Build',value:'171.1'},{name:'X-Apex-Observer',value:'running'}]):give(404,'','application/json',[{name:'X-Apex-Build',value:'171.1'},{name:'X-Apex-Observer',value:'starting'}]);
      const q=/^\/static\/live\/([a-z_]+?)(_\d+)?\.json$/.exec(p);if(q){const v=E.files[q[1]];return v==null?give(404,''):give(200,JSON.stringify(typeof v==='function'?v():v));}
      if(p.startsWith('/static/')){const f=path.join(STATIC,p.slice(8));if(fs.existsSync(f)&&fs.statSync(f).isFile())return give(200,fs.readFileSync(f),TYPES[path.extname(f)]||'application/octet-stream');}
      return give(404,'');}
  };
  const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  await send('Runtime.enable');await send('Page.enable');await send('Fetch.enable',{patterns:[{urlPattern:'*'}]});await send('Emulation.setDeviceMetricsOverride',{width:size[0],height:size[1],deviceScaleFactor:1,mobile:false});
  await send('Page.addScriptToEvaluateOnNewDocument',{source:`(()=>{const R=Date,P=performance.now.bind(performance),b=${Math.round(t*1000)};let skip=0;performance.now=()=>P()+skip;const p0=P(),now=()=>b+performance.now()-p0;
    window.Date=class extends R{constructor(...a){a.length?super(...a):super(now());}static now(){return Math.floor(now());}};window.__jump=s=>{skip+=s*1000;};
    window.__ws={};window.WebSocket=class{constructor(u){this.url=u;window.__ws[/ws\\/(\\w+)/.exec(u)[1]]=this;setTimeout(()=>this.onopen?.({}),0);}send(){}close(){}};
    ${store===null?'try{localStorage.clear();sessionStorage.clear();}catch{}':'try{localStorage.clear();'+Object.entries(store).map(([k,v])=>`localStorage.setItem(${JSON.stringify(k)},${JSON.stringify(v)});`).join('')+'}catch{}'}
    window.__rig={speed:1};})();`});
  await send('Page.navigate',{url:'http://127.0.0.1:8863/edge'});
  for(let i=0;i<300;i++){await new Promise(r=>setTimeout(r,100));try{if(await js('document.readyState==="complete"&&!!window.__ws?.state&&!!window.ApexLiveCard'))break;}catch{}}
  const E2=Object.assign(E,{js,send,errors,tab,sleep:ms=>new Promise(r=>setTimeout(r,ms)),
    now:()=>js('Date.now()/1000'),
    async feed(s,{ticks}={}){                                         // one publication, stamped with the tab's own clock
      const at=await js('Date.now()/1000'),x={...s,published_s:at-.05,engine_ok_s:at-.05,now:ist(at-.05),gateway_time_s:at,engine_age_ms:50,feed_age_ms:90};
      if(x.voice)x.voice={...x.voice,t:at-.05};if(x.forecast?.t)x.forecast={...x.forecast,t:at-.05};if(x.pos&&x.pos.hold_s!=null)x.pos={...x.pos,hold_s:Math.floor(at-x.pos.t_in)};
      E.state=x;await js(`__ws.state.onmessage({data:${JSON.stringify(JSON.stringify(x))}})`);
      if(ticks)await js(`__ws.ticks.onmessage({data:${JSON.stringify(JSON.stringify({r:ticks,v:items.version??1}))}})`);return x;},
    async pic(name,clip){const p={format:'png'};if(clip){p.clip={x:clip[0],y:clip[1],width:clip[2],height:clip[3],scale:1};p.captureBeyondViewport=true;}const r=await send('Page.captureScreenshot',p);fs.writeFileSync(ROOT+'/research/ui30/break/K3/pics/'+name+'.png',Buffer.from(r.data,'base64'));},
    print:()=>js(PRINT),async close(){try{await fetch('http://127.0.0.1:9863/json/close/'+tab.id);}catch{}ws.close();}});
  return E2;
}
export const PRINT=`(()=>{const T=s=>{const e=document.querySelector(s);return e?e.textContent.trim():null};const o={};
 for(const k of ['name','own','freshw','leg','lots','near','time','plus','minus','total','wtext','alt','count','note','mlabel','mtag','rs','ma','mb','mc','md','stop','target','receipt','proof'])o[k]=T('#liveCard .lc-'+k);
 o.now=T('#liveCard .lc-now b')??T('#liveCard .lc-now');o.labels=[...document.querySelectorAll('#liveCard .lc-l')].map(e=>e.textContent.trim()).join(' | ');o.since=T('#liveCard .sct-since');o.back=T('#liveCard .sct-back');o.ends=T('#liveCard .sct-ends');
 o.sumv=getComputedStyle(document.querySelector('#liveCard .lc-sum')).visibility;
 o.tiles=[...document.querySelectorAll('#liveTiles .lc-tiles li')].map(e=>e.querySelector('b')?.textContent+(e.querySelector('small')?.textContent?'('+e.querySelector('small').textContent+')':'')).join('  ');
 o.small=[...document.querySelectorAll('#liveSmall .lc-small > div')].map(e=>[e.querySelector('small')?.textContent,e.querySelector('b')?.textContent,e.querySelector('span')?.textContent].join(' | '));
 o.head=['cap','daypnl','tstats'].map(k=>T('#'+k)).join(' || ');o.strip=[T('#stale'),T('#laptopalert'),T('#tradeflash')].join(' | ');o.tt=[...document.querySelectorAll('#tt tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.replace(/\\s+/g,' ').trim()).join(' | '));
 o.acct=[...document.querySelectorAll('#liveAccounts .summitAccount')].map(e=>e.innerText.replace(/\\s+/g,' ').trim());o.remark=T('#oneRemark');return o})()`;
