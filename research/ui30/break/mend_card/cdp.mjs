// The mender of the card: helper around the page in my own Chrome (port 9871, profile run/chrome_try).
import fs from 'node:fs';
export async function open(size=[1366,768]){
  const page=(await (await fetch('http://127.0.0.1:9871/json')).json()).find(x=>x.type==='page');
  const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  let n=0;const wait=new Map(),errors=[];
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id)||[];wait.delete(d.id);if(!a)return;d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&d.params.type==='error')errors.push('console: '+d.params.args.map(a=>a.value??a.description).join(' ').slice(0,300));};
  const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
  const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  await send('Runtime.enable');await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:size[0],height:size[1],deviceScaleFactor:1,mobile:false});
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const pic=async(file,sel)=>{const p={format:'png'};if(sel){const b=await js(`(()=>{const e=document.querySelector(${JSON.stringify(sel)});if(!e)return null;const r=e.getBoundingClientRect();return [r.left+scrollX,r.top+scrollY,r.width,r.height]})()`);if(b){p.clip={x:b[0],y:b[1],width:b[2],height:b[3],scale:1};p.captureBeyondViewport=true;}}
    let r;for(let i=0;i<4&&!r;i++){try{r=await send('Page.captureScreenshot',p);}catch(e){if(i===3)throw e;await sleep(700);}}fs.writeFileSync(file,Buffer.from(r.data,'base64'));console.log('picture',file);};
  // now: do not wait for the fast minutes. keep: leave the browser's storage as it is.
  const go=async(url,{now=false,keep=false}={})=>{if(!keep){await send('Page.navigate',{url:'about:blank'});await sleep(500);try{await send('Storage.clearDataForOrigin',{origin:new URL(url).origin,storageTypes:'local_storage,session_storage'});}catch{}}
    await send('Page.navigate',{url});let bad='';for(let i=0;i<900;i++){await sleep(100);try{const st=await js('document.readyState!=="complete"||location.href==="about:blank"?0:window.__rig?1:2');if(st===1)break;if(st===2)bad=await js('document.body.innerText');}catch{}if(bad)throw Error('page not served: '+bad.slice(0,200));}
    while(!now&&!await js('window.__rig.ready!==false'))await sleep(200);};
  // every text of the card, its tiles and the three small cards, in reading order
  const card=()=>js(`(()=>{const t=q=>[...document.querySelectorAll(q)].map(e=>e.textContent.trim()).filter(Boolean);const c=document.querySelector('#liveCard .lc');return {clock:document.getElementById('clock')?.textContent,status:c?.dataset.status,head:t('#liveCard .lc-head > *'),line:t('#liveCard .lc-line > *'),score:t('#liveCard .lc-score .lc-total, #liveCard .lc-says > *'),mid:c?.dataset.pane==='skips'?t('#liveCard .lc-skips > *'):t('#liveCard .sct-head > *, #liveCard .sct-foot > *'),money:t('#liveCard .lc-money > *'),low:c?.dataset.low==='rail'?t('#liveCard .lc-now, #liveCard .lc-labels > *'):t('#liveCard .lc-waits p'),tiles:t('#liveTiles li').map(x=>x.replace(/\\s+/g,' ')),small:t('#liveSmall .lc-small > div').map(x=>x.replace(/\\s+/g,' ')),paidTip:document.querySelector('#liveCard .lc-l[data-k=PAID]')?.title||''};})()`);
  return {ws,send,js,pic,go,card,errors,close:()=>ws.close(),sleep};
}
