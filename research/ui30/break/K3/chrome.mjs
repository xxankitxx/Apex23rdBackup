// K3: start one headless Chrome on 9863 and leave it running (its number is written to chrome.pid); node chrome.mjs [WxH] | stop
import {spawn,execFileSync} from 'node:child_process';import fs from 'node:fs';import path from 'node:path';
const HERE='D:/ApexOptions/research/ui30/break/K3',prof=HERE+'/chrome_K3';
const mine=()=>execFileSync('powershell',['-NoProfile','-Command',`Get-CimInstance Win32_Process | ? {$_.Name -eq 'chrome.exe' -and $_.CommandLine -match 'chrome_K3'} | % {$_.ProcessId}`]).toString().trim().split(/\s+/).filter(Boolean);
if(process.argv[2]==='stop'){for(const p of mine()){try{process.kill(+p);}catch{}}await new Promise(r=>setTimeout(r,800));console.log('left:',mine());try{fs.rmSync(prof,{recursive:true,force:true,maxRetries:8,retryDelay:250});}catch(e){console.log(e.message);}process.exit(0);}
if(process.argv[2]==='list'){console.log(mine());process.exit(0);}
const [W,H]=(process.argv[2]||'1366x768').split('x');fs.mkdirSync(prof,{recursive:true});
const c=spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--remote-debugging-port=9863','--user-data-dir='+path.resolve(prof),`--window-size=${W},${H}`,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--disable-background-timer-throttling','--disable-renderer-backgrounding','--mute-audio','--hide-scrollbars','about:blank'],{stdio:'ignore',detached:true});
c.unref();fs.writeFileSync(HERE+'/chrome.pid',String(c.pid));
for(let i=0;i<150;i++){await new Promise(r=>setTimeout(r,100));try{const j=await (await fetch('http://127.0.0.1:9863/json/version')).json();console.log(j.Browser,'pid',c.pid);process.exit(0);}catch{}}
console.log('did not start');process.exit(1);
