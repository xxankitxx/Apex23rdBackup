import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/14_work', m=process.argv[2]||'held';
fs.mkdirSync(W+'/shots',{recursive:true});
const kill=setTimeout(()=>{console.log('TIMEOUT');process.exit(1)},400000);
const c=await chrome(9814,W+'/prof'); await fetch('http://127.0.0.1:8814/mode/'+m);
await c.size(1366,768); await c.send('Page.navigate',{url:'http://127.0.0.1:8814/'}); await sleep(14000);
const wc=`(e)=>{const t=e.innerText||'';return [t.split(/\\s+/).filter(x=>/[A-Za-z]/.test(x)).length,(t.match(/[+−-]?\\d[\\d,.]*/g)||[]).length,e.offsetHeight]}`;
const clip=async(id,f)=>{const r=await c.ev(`(()=>{const e=document.querySelector('${id}');if(!e||!e.offsetHeight)return null;const r=e.getBoundingClientRect();return [r.x+scrollX,r.y+scrollY,r.width,r.height]})()`);if(!r){console.log('NOT SHOWN',id);return;}
 const h=Math.min(r[3],1700);const s=await c.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:Math.max(0,r[0]-6),y:Math.max(0,r[1]-6),width:r[2]+12,height:h+12,scale:1}});fs.writeFileSync(`${W}/shots/${m}_${f}.png`,Buffer.from(s.data,'base64'));};
console.log('err',await c.ev(`String(window.__packerr||'')+'|'+document.getElementById('insHeadline').textContent`));
await clip('#posband','band');
await clip('#liveEvidence','live_default');
await c.ev(`document.getElementById('insDetails').open=true`); await sleep(1500);
await clip('#insDetails','fold');
const ids=['#liveProof','#peerBooks','#heldcard','#marketEvidence > summary','#insOptions','#insCall','#insHow','#insFactors','#insAnchor','#insStocks','#insFlow','#insPosition','#insStructure','#insSellers','#insRequirements','#insBasket','#insReadout','#sessionPulse','#sessionRoom','#sessionZones','#sessionBreadth','#sessionQueue','#sessionRisk','#sessionHealth','#insLedger','#insMethod','#insReview','#insWatch','#proofDetails'];
const out={};
for(const id of ids){ out[id]={closed:await c.ev(`(()=>{const e=document.querySelector('${id}');return e&&e.offsetHeight?(${wc})(e):null})()`)};
 const is=await c.ev(`(()=>{const e=document.querySelector('${id}');if(e?.tagName==='DETAILS'&&!e.open){e.open=true;return true}return false})()`);
 if(is){await sleep(900);out[id].open=await c.ev(`(${wc})(document.querySelector('${id}'))`);}
 out[id].small=await c.ev(`(()=>{const e=document.querySelector('${id}');if(!e)return 0;let n=0;for(const x of e.querySelectorAll('*'))if(x.offsetHeight&&[...x.childNodes].some(k=>k.nodeType===3&&k.textContent.trim())&&parseFloat(getComputedStyle(x).fontSize)<12)n++;return n})()`);
 out[id].wide=await c.ev(`(()=>{const e=document.querySelector('${id}');if(!e)return 0;let n=0;for(const x of [e,...e.querySelectorAll('*')])if(x.scrollWidth>x.clientWidth+2&&getComputedStyle(x).display!=='inline'&&x.clientWidth)n++;return n})()`);
 await clip(id,id.replace(/[#> ]+/g,''));
 out[id].text=await c.ev(`(document.querySelector('${id}')?.innerText||'').slice(0,6000)`);
 if(is&&id!=='#insWatch')await c.ev(`document.querySelector('${id}').open=false`);
}
fs.writeFileSync(`${W}/texts_${m}.json`,JSON.stringify(out,null,1));
for(const k in out)console.log(k,JSON.stringify({...out[k],text:undefined}));
await c.close();clearTimeout(kill);process.exit(0);
