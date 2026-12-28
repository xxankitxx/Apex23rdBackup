// K4: helper around the page in my Chrome (9874)
import fs from 'node:fs';
export async function open(size=[1366,768]){
  const page=(await (await fetch('http://127.0.0.1:9874/json')).json()).find(x=>x.type==='page');
  const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  let n=0;const wait=new Map(),errors=[];
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id)||[];wait.delete(d.id);if(!a)return;d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&['error','warning'].includes(d.params.type))errors.push(d.params.type+': '+d.params.args.map(a=>a.value??a.description).join(' ').slice(0,300));};
  const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
  const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  await send('Runtime.enable');await send('Page.enable');if(size)await send('Emulation.setDeviceMetricsOverride',{width:size[0],height:size[1],deviceScaleFactor:1,mobile:false});
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const pic=async(file,clip)=>{const p={format:'png'};if(clip){p.clip={x:clip[0],y:clip[1],width:clip[2],height:clip[3],scale:clip[4]||1};p.captureBeyondViewport=true;}let r;for(let i=0;i<4&&!r;i++){try{r=await send('Page.captureScreenshot',p);}catch(e){if(i===3)throw e;await sleep(700);}}fs.writeFileSync(file,Buffer.from(r.data,'base64'));};
  const go=async(url,{now=false,keep=false}={})=>{if(!keep){try{await send('Page.navigate',{url:'about:blank'});await sleep(400);await send('Storage.clearDataForOrigin',{origin:new URL(url).origin,storageTypes:'local_storage,session_storage,indexeddb,cache_storage'});}catch(e){console.log('storage not cleared',e.message);}}await send('Page.navigate',{url});let bad='';for(let i=0;i<900;i++){await sleep(100);try{const st=await js('document.readyState!=="complete"||location.href==="about:blank"?0:window.__rig?1:2');if(st===1)break;if(st===2)bad=await js('document.body.innerText');}catch{}if(bad)throw Error('page not served: '+bad);}
    while(!now&&!await js('window.__rig.ready!==false'))await sleep(200);};
  return {ws,send,js,pic,go,errors,close:()=>ws.close(),sleep};
}
