// One headless Chrome (own folder, Chrome's own free port), one page of my test server, then a plan of steps.
//   node look.mjs PLAN.mjs [--url URL] [--size 1366x768] [--now]
// PLAN.mjs: export default async ({js,shot,size,sleep,nav,log})=>{...}. After shot.mjs of the rig; it closes its own Chrome.
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';import {fileURLToPath,pathToFileURL} from 'node:url';
const HERE=path.dirname(fileURLToPath(import.meta.url));
const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];},has=k=>process.argv.includes('--'+k);
const plan=(await import(pathToFileURL(path.resolve(process.argv[2])).href)).default;
let [W,H]=arg('size','1366x768').split('x').map(Number);
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const profile=path.join(HERE,'run','chrome_'+process.pid);fs.mkdirSync(profile,{recursive:true});
const chrome=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+path.resolve(profile),
  `--window-size=${W},${H}`,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore'});
let ws,n=0;const wait=new Map(),errors=[];
const send=(method,params={})=>new Promise((ok,no)=>{const id=++n;wait.set(id,[ok,no]);ws.send(JSON.stringify({id,method,params}));});
const js=async e=>{const r=await send('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
async function shot(file,o={}){
  let p={format:'png'};
  if(o.crop){const b=await js(`(()=>{const e=document.querySelector(${JSON.stringify(o.crop)});if(!e)return null;const r=e.getBoundingClientRect();return [r.left+scrollX,r.top+scrollY,r.width,r.height]})()`);
    if(!b||!(b[2]>0&&b[3]>0)){console.log('NOT ON SCREEN:',o.crop);return;}p.clip={x:Math.max(0,b[0]-(o.pad||0)),y:Math.max(0,b[1]-(o.pad||0)),width:b[2]+2*(o.pad||0),height:Math.min(b[3]+2*(o.pad||0),o.max||3000),scale:1};p.captureBeyondViewport=true;}
  else if(o.full){const h=await js('Math.min(12000,document.documentElement.scrollHeight)');p.clip={x:0,y:0,width:W,height:h,scale:1};p.captureBeyondViewport=true;}
  let r;for(let i=0;i<4&&!r;i++){try{r=await send('Page.captureScreenshot',p);}catch(e){if(i===3)throw e;await sleep(700);}}
  const f=path.resolve(HERE,file);fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,Buffer.from(r.data,'base64'));console.log('picture',f);
}
const size=async(w,h)=>{W=w;H=h;await send('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:1,mobile:false});await sleep(600);};
async function nav(url,now=false){
  await send('Page.navigate',{url});
  let bad='';for(let i=0;i<900;i++){await sleep(100);try{const st=await js('document.readyState!=="complete"||location.href==="about:blank"?0:window.__rig?1:2');if(st===1)break;if(st===2)bad=await js('document.body.innerText');}catch{}if(bad)throw Error('page without the rig: '+bad.slice(0,200));}
  while(!now&&!await js('window.__rig.ready!==false'))await sleep(200);
}
let code=0;
try{
  const f=path.join(profile,'DevToolsActivePort');let port;
  for(let i=0;i<300&&!port;i++){await sleep(100);try{port=fs.readFileSync(f,'utf8').split('\n')[0].trim();}catch{}}
  if(!port)throw Error('Chrome did not start');
  const page=(await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise((a,b)=>{ws.onopen=a;ws.onerror=b;});
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){const [a,b]=wait.get(d.id);wait.delete(d.id);d.error?b(Error(d.error.message)):a(d.result);}
    else if(d.method==='Runtime.exceptionThrown')errors.push(d.params.exceptionDetails.exception?.description||d.params.exceptionDetails.text);
    else if(d.method==='Runtime.consoleAPICalled'&&d.params.type==='error')errors.push('console: '+d.params.args.map(a=>a.value??a.description).join(' '));};
  await send('Runtime.enable');await send('Page.enable');
  await size(W,H);
  if(arg('url'))await nav(arg('url'),has('now'));
  await plan({js,shot,size,sleep,nav,log:(...a)=>console.log(...a.map(x=>typeof x==='string'?x:JSON.stringify(x,null,1))),send});
  if(errors.length)console.log('page errors:',[...new Set(errors)].slice(0,10));
}catch(e){console.log('FAILED',e.stack);code=1;}
try{await Promise.race([send('Browser.close'),sleep(1500)]);}catch{}
await sleep(400);
try{execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_${process.pid}(\\D|$)'} | % {Stop-Process -Id $_.ProcessId -Force -EA 0}`],{stdio:'ignore',timeout:30000});}catch{}
chrome.kill();await sleep(300);try{fs.rmSync(profile,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch{}
process.exit(code);
