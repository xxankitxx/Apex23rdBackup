// K3: small helper around the page in my Chrome (9863)
export async function open(size=[1366,768]){
  const page=(await (await fetch('http://127.0.0.1:9863/json')).json()).find(x=>x.type==='page');
  const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  let n=0;const wait=new Map(),errors=[];
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id)||[];wait.delete(d.id);if(!a)return;d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&['error','log','warning'].includes(d.params.type))errors.push(d.params.type+': '+d.params.args.map(a=>a.value??a.description).join(' ').slice(0,300));};
  const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
  const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
  await send('Runtime.enable');await send('Page.enable');if(size)await send('Emulation.setDeviceMetricsOverride',{width:size[0],height:size[1],deviceScaleFactor:1,mobile:false});
  const pic=async(file,clip)=>{const p={format:'png'};if(clip){p.clip={x:clip[0],y:clip[1],width:clip[2],height:clip[3],scale:clip[4]||1};p.captureBeyondViewport=true;}const r=await send('Page.captureScreenshot',p);(await import('node:fs')).writeFileSync(file,Buffer.from(r.data,'base64'));};
  return {ws,send,js,pic,errors,close:()=>ws.close(),sleep:ms=>new Promise(r=>setTimeout(r,ms))};
}
