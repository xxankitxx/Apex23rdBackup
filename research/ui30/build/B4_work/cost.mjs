import {chrome,sleep} from '../../agents/09_work/cdp.mjs';const W='D:/ApexOptions/research/ui30/build/B4_work',c=await chrome(9846,W+'/chrome3');
await c.send('Emulation.setFocusEmulationEnabled',{enabled:true});await c.size(1366,768);await c.send('Page.navigate',{url:'http://127.0.0.1:8844/'});await sleep(1200);await c.ev('localStorage.clear()');await c.send('Page.navigate',{url:'http://127.0.0.1:8844/'});await sleep(1000);
console.log(JSON.stringify(await c.ev(`(async()=>{const ctl=ApexLiveCard.control({clock:()=>k*.56}),box=document.createElement('div');let k=0;document.querySelector('main').prepend(box);const ui=ApexLiveCard.mount(box);await new Promise(r=>setTimeout(r,200));
 const T=[[],[],[]],q=a=>{a=a.slice(50).sort((x,y)=>x-y);return [.5,.95,.99].map(p=>+a[Math.floor(a.length*p)].toFixed(2)).concat(+a.at(-1).toFixed(2));};
 for(k=0;k<3000;k++){const x=RIG.FOR.map((v,i)=>Math.max(-1,Math.min(1,v+.5*Math.sin(k/70+i)+.12*Math.sin(k/9+i)))),v=RIG.view(x,{at:RIG.T0+k*.56}),t=RIG.trade({heldS:k*.56,netRs:2000+300*Math.sin(k/30),now:140+Math.sin(k/30)});
  const a=performance.now(),r=ctl.step(v,t),b=performance.now();ui.draw(r.m,r.line,r.now);const d=performance.now();box.offsetHeight;const e=performance.now();T[0].push(b-a);T[1].push(d-b);T[2].push(e-a);if(k%50===0)await new Promise(r=>setTimeout(r,0));}
 return {note:'ms: middle, 95th, 99th, slowest',workOut:q(T[0]),draw:q(T[1]),allWithLayout:q(T[2]),stored:Object.entries(localStorage).map(([k,v])=>k+' '+v.length)};})()`)));
// a real reload in the middle of a trade
await c.send('Page.navigate',{url:'http://127.0.0.1:8844/?a'});await sleep(900);await c.ev('localStorage.clear();play(300)');await sleep(300);const see=`[...document.querySelectorAll('.lc-name,.lc-total,.lc-word,.sct-since,.sct-x0,.lc-tiles b')].map(e=>e.textContent).join(' | ')`;
console.log('before',await c.ev(see));await c.send('Page.navigate',{url:'http://127.0.0.1:8844/?b'});await sleep(4000);await c.ev(`STATES.play=[null,RIG.trade({heldS:310})];go('play')`);await sleep(2500);console.log('after reload, no score yet',await c.ev(see));await c.shot(W+'/shots/reload.png');
await c.close();process.exit();
