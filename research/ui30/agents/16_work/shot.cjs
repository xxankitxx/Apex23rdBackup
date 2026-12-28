// node shot.cjs <width> <out prefix> <lab payload> [js] ; screenshots of my sections
const {spawn}=require('child_process'),fs=require('fs'),http=require('http');
const [,,W,pre,pay,js]=process.argv,port=9316;
const get=u=>new Promise((r,j)=>http.get(u,s=>{let d='';s.on('data',c=>d+=c);s.on('end',()=>r(d))}).on('error',j));
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await get(`http://127.0.0.1:8816/set?lab=${pay}`);
 const c=spawn("C:/Program Files/Google/Chrome/Application/chrome.exe",["--headless=new",`--remote-debugging-port=${port}`,`--user-data-dir=${__dirname}/chrome`,`--window-size=${W},900`,"--no-first-run","about:blank"]);
 let t; for(let i=0;i<40;i++){await sleep(500);try{t=JSON.parse(await get(`http://127.0.0.1:${port}/json`)).find(x=>x.type=='page');if(t)break}catch{}}
 const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0,p={};
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(p[d.id])p[d.id](d.result||d)};
 const S=(method,params={})=>new Promise(r=>{p[++id]=r;ws.send(JSON.stringify({id,method,params}))});
 await S('Emulation.setDeviceMetricsOverride',{width:+W,height:900,deviceScaleFactor:1,mobile:false});
 await S('Page.navigate',{url:'http://127.0.0.1:8816/'});await sleep(+(process.env.WAIT||15000));
 const ev=async e=>{const r=await S('Runtime.evaluate',{expression:e,returnByValue:true,awaitPromise:true});return r.result?.value??JSON.stringify(r)};
 await ev(`document.head.insertAdjacentHTML('beforeend','<style>main>*{content-visibility:visible!important}</style>')`);
 if(js)console.log(await ev(js)); await sleep(2500);
 for(const s of (process.env.SEL||'labglance,fcsec,indc,indb').split(',')){
  const b=JSON.parse(await ev(`(()=>{const e=document.getElementById('${s}');const r=e.getBoundingClientRect();return JSON.stringify({x:r.x,y:r.y+scrollY,width:r.width,height:r.height})})()`));
  const st=await ev(`(()=>{const e=document.getElementById('${s}');const t=e.innerText;let small=0,cut=[];for(const n of e.querySelectorAll('*')){if(!n.offsetParent||![...n.childNodes].some(q=>q.nodeType==3&&q.data.trim()))continue;const f=parseFloat(getComputedStyle(n).fontSize);if(f<12)small++;if(n.scrollWidth>n.clientWidth+1&&getComputedStyle(n).overflow!='visible')cut.push(n.innerText.slice(0,40))}return JSON.stringify({words:t.split(/\\s+/).filter(Boolean).length,nums:(t.match(/\\d[\\d,.]*/g)||[]).length,small,cut:cut.slice(0,8),ncut:cut.length})})()`);
  console.log(s,JSON.stringify(b),st);
  const r=await S('Page.captureScreenshot',{clip:{...b,scale:1},captureBeyondViewport:true});if(r.data)fs.writeFileSync(`${__dirname}/${pre}_${s}.png`,Buffer.from(r.data,'base64'));
 }
 await S('Browser.close');c.kill();process.exit(0)})();
