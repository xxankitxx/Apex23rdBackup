import {chrome,sleep} from './cdp.mjs'; import fs from 'fs';
const W='D:/ApexOptions/research/ui30/agents/14_work',m=process.argv[2];
const kill=setTimeout(()=>{console.log('TIMEOUT');process.exit(1)},280000);
const c=await chrome(9815,W+'/prof_s'); await c.size(1366,768); await c.send('Page.navigate',{url:'http://127.0.0.1:8814/snap/'+m}); await sleep(3500);
const ids=['#liveProof','#peerBooks','#heldcard','#marketEvidence > summary','#insOptions','#insCall','#insHow','#insFactors','#insAnchor','#insStocks','#insFlow','#insPosition','#insStructure','#insSellers','#insRequirements','#insBasket','#insReadout','#sessionPulse','#sessionRoom','#sessionZones','#sessionBreadth','#sessionQueue','#sessionRisk','#sessionHealth','#insLedger','#insMethod','#insReview','#insWatch','#sessionWatch','#insAnchors','#insPositioning'];
await c.ev(`document.querySelector('#insHow').open=true;document.querySelector('#insMethod').open=true;1`);
const out={};
for(const id of ids){
 out[id]=await c.ev(`(()=>{const e=document.querySelector('${id}');if(!e||!e.offsetHeight)return null;const t=e.innerText||'';let small=0,wide=[],long='';for(const x of [e,...e.querySelectorAll('*')]){if(!x.offsetHeight)continue;if([...x.childNodes].some(k=>k.nodeType===3&&k.textContent.trim())&&parseFloat(getComputedStyle(x).fontSize)<12)small++;if(x.clientWidth&&x.scrollWidth>x.clientWidth+2&&getComputedStyle(x).display!=='inline')wide.push(x.className||x.id||x.tagName);if(/^(P|LI|CAPTION)$/.test(x.tagName)&&x.innerText.length>long.length)long=x.innerText;}
 const dash=[...e.querySelectorAll('td')].filter(x=>/^[—\\s/]*$/.test(x.innerText)).length;return {words:t.split(/\\s+/).filter(x=>/[A-Za-z]/.test(x)).length,nums:(t.match(/[+−-]?\\d[\\d,.]*/g)||[]).length,h:e.offsetHeight,small,wide:wide.slice(0,4),longest:long.split(/\\s+/).length,cells:e.querySelectorAll('td').length,dash,text:t.slice(0,5000)}})()`);
 if(!out[id]){console.log('NOT SHOWN',id);continue;}
 console.log(id,JSON.stringify({...out[id],text:undefined}));
 const r=await c.ev(`(()=>{const r=document.querySelector('${id}').getBoundingClientRect();return [r.x+scrollX,r.y+scrollY,r.width,r.height]})()`);
 const s=await c.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:Math.max(0,r[0]-6),y:Math.max(0,r[1]-6),width:Math.min(1360,r[2]+12),height:Math.min(1500,r[3]+12),scale:1}});
 fs.writeFileSync(`${W}/shots/${m}_${id.replace(/[#> ]+/g,'')}.png`,Buffer.from(s.data,'base64'));
}
await c.ev(`for(const i of ['insHow','insDetails','insReview','proofDetails','insWatch','insMethod'])document.getElementById(i).open=false;1`);
const r=await c.ev(`(()=>{const e=document.querySelector('#posband'),r=e.getBoundingClientRect(),q=i=>document.querySelector(i)?.offsetHeight;return [r.x+scrollX,r.y+scrollY,r.width,r.height,q('#liveEvidence'),q('#liveProof')]})()`);console.log('band folded',r);
const s=await c.send('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:{x:r[0],y:r[1],width:r[2],height:Math.min(r[3],1800),scale:1}});fs.writeFileSync(`${W}/shots/${m}_band_folded.png`,Buffer.from(s.data,'base64'));
fs.writeFileSync(`${W}/texts_${m}.json`,JSON.stringify(out,null,1));await c.close();clearTimeout(kill);process.exit(0);
