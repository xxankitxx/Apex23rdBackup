// A rig in lockstep, for the scripts beside this file. No browser, no real time.
import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';
export const HERE=path.dirname(fileURLToPath(import.meta.url)),ROOT=path.resolve(HERE,'../../../..');
export const DAY='2026-12-24',hms=x=>Date.parse(DAY+'T'+x+'+05:30')/1000,clock=t=>new Date((t+19800)*1000).toISOString().slice(11,19);
// pace: session seconds per real second. One pump of the server is 40 ms, so 12.4 = .496 s of the session = every publication
// (two a second); 24.8 = every second one.
export async function open({rig,label,page,query,port=8851,tape,pace=12.4,args=[],sockets=true}){
  const work=path.join(HERE,'run_'+label);
  const child=spawn(process.execPath,['--require',path.join(HERE,'lockstep.cjs'),path.join(rig,'server.mjs'),'--port',String(port),'--work',work,'--static',page,
    '--fast',String(pace),'--speed',String(pace),...(tape?['--tape',tape]:[]),...args],{stdio:['ignore','pipe','pipe','ipc']});
  let log='',ended=null,wait=null,v=0,wrote=0,got=0,more=null;const inbox=[];
  child.stdout.on('data',d=>{log+=d;});child.stderr.on('data',d=>{log+=d;});
  child.on('exit',c=>{ended=c??'stopped';wait?.();more?.();});child.on('message',m=>{wrote=m.frames;wait?.();});
  const sleep=ms=>new Promise(r=>setTimeout(r,ms)),base=`http://127.0.0.1:${port}`;
  for(let i=0;!log.includes('http://127')&&ended===null&&i<800;i++)await sleep(25);
  if(ended!==null||!log.includes('http://127'))throw Error('the server did not start: '+log);
  const json=async p=>{const r=await fetch(base+p);return r.ok?await r.json():null;};
  const html=await (await fetch(base+'/?loop=0&'+new URLSearchParams(query))).text();
  let ws=null;
  if(sockets){ws=new WebSocket(base.replace('http','ws')+'/ws/state');ws.onmessage=e=>{got++;inbox.push(e.data);more?.();};await new Promise((r,x)=>{ws.onopen=r;ws.onerror=x;});}
  // let the server run on by one pump and return what it sent on the websocket meanwhile (heartbeats left out unless asked)
  async function step(ms=40,beats=false){
    if(ended!==null)return [];
    await new Promise(r=>{wait=()=>{wait=null;r();};v+=ms;child.send({to:v});});
    while(ws&&got<wrote&&ended===null)await new Promise(r=>{more=()=>{more=null;r();};});
    const all=inbox.splice(0).map(x=>JSON.parse(x));return beats?all:all.filter(x=>!x.hb);
  }
  return {html,base,step,json,log:()=>log,ended:()=>ended,state:()=>json('/api/state'),file:n=>json(`/static/live/${n}_${port}.json`),
    disk:n=>{try{return JSON.parse(fs.readFileSync(path.join(work,String(port),'live',n+'_'+port+'.json'),'utf8'));}catch{return null;}},work,
    async close(){ws?.close();child.kill();for(let i=0;ended===null&&i<80;i++)await sleep(25);await sleep(100);try{fs.rmSync(work,{recursive:true,force:true});}catch{}return ended;}};
}
