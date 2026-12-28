import {chrome,sleep} from '../../agents/09_work/cdp.mjs';
const W='D:/ApexOptions/research/ui30/build/B4_work',c=await chrome(9846,W+'/chrome3');
await c.send('Emulation.setFocusEmulationEnabled',{enabled:true});await c.size(1366,768);await c.send('Page.navigate',{url:'http://127.0.0.1:8844/'});
for(let i=0;i<60;i++){if(await c.ev("typeof STATES!=='undefined'&&!!document.querySelector('.lc')"))break;await sleep(250);}
const at=()=>c.ev(`(()=>{const s=document.querySelector('.lc-scale').getBoundingClientRect(),q=[...document.querySelectorAll('.lc-scale *')].map(e=>{const b=e.getBoundingClientRect(),t=getComputedStyle(e);return e.tagName+'.'+e.className+' '+((b.left-s.left)/s.width*200-100).toFixed(1)+' to '+((b.right-s.left)/s.width*200-100).toFixed(1)+' tr '+t.transitionDuration});return document.querySelector('.lc-total').textContent+' | '+q.join(' | ');})()`);
for(const n of ['for','against','split']){await c.ev(`go('${n}')`);for(const w of [100,300,700,1500]){await sleep(w);console.log(n,w,await at());}}
await c.close();process.exit();
