// node browser.mjs present|fix : the "sale" scenario, original view chosen while the trade is held.
import {spawn} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const which=process.argv[2],here=path.resolve('.'),sleep=ms=>new Promise(r=>setTimeout(r,ms));
const srv=spawn(process.execPath,['../../rig/server.mjs','--port','8821','--static',path.join(here,which,'apex/static'),'--work',path.join(here,'run'),'--minutes','3'],{stdio:'ignore'});
const prof=path.join(here,'run','chrome_'+which+'_'+process.pid);fs.mkdirSync(prof,{recursive:true});
const ch=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=0','--user-data-dir='+prof,'--no-first-run','--mute-audio','--disable-background-networking','about:blank'],{stdio:'ignore'});
try{
  let port;for(let i=0;i<200&&!port;i++){await sleep(100);try{port=fs.readFileSync(path.join(prof,'DevToolsActivePort'),'utf8').split('\n')[0].trim();}catch{}}
  await sleep(1500);
  const pg=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x=>x.type==='page');
  const ws=new WebSocket(pg.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let n=0;const w=new Map();
  ws.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){w.get(d.id)(d.result);w.delete(d.id);}};
  const send=(method,params={})=>new Promise(r=>{w.set(++n,r);ws.send(JSON.stringify({id:n,method,params}));});
  const js=async e=>(await send('Runtime.evaluate',{expression:e,returnByValue:true}))?.result?.value;
  const shot=async f=>fs.writeFileSync(f,Buffer.from((await send('Page.captureScreenshot',{format:'png'})).data,'base64'));
  await send('Page.enable');await send('Emulation.setDeviceMetricsOverride',{width:1536,height:864,deviceScaleFactor:1,mobile:false});
  await send('Page.navigate',{url:'http://127.0.0.1:8821/?scenario=full_loss&at=11:10:22&loop=0&warm=60'});
  for(let i=0;i<500;i++){await sleep(100);if(await js(`!!window.ApexInsights&&typeof S!=='undefined'&&!!S?.pos&&!posCall.hidden`))break;}
  const look=()=>js(`(()=>{const c=document.getElementById('posCall');return S.now.slice(11)+' | trade '+(S.pos?S.pos.strike+S.pos.rr:'none')+' | scores '+(liveEvidence.hidden?'hidden':'shown')+' | card: '+(c.hidden?'(none)':c.innerText.replace(/\\s+/g,' '))})()`);
  await sleep(4000);console.log(await look());
  await js(`liveJump.value='view';liveJump.dispatchEvent(new Event('change'))`);console.log('-- original view');
  let last='';const t0=Date.now();
  while(Date.now()-t0<50000){const x=await look();if(x.slice(9)!==last){last=x.slice(9);console.log(x);}if(x.includes('trade none')&&(await js('S.trades[0]&&S.published_s-S.trades[0].t_out>5')))break;await sleep(1500);}
  console.log('5 s after the sale:',await look());await js('scrollTo(0,0)');await shot(which+'_after_sale.png');
  await js(`posCall.click()`);await sleep(1200);console.log('after a click:',await look(),'| scroll',await js('Math.round(scrollY)'));
}finally{ch.kill();srv.kill();}
process.exit(0);
