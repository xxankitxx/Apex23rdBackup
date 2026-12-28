(()=>{const r=e=>{const b=(typeof e==='string'?document.querySelector(e):e)?.getBoundingClientRect();return b&&[b.left,b.top,b.width,b.height].map(Math.round)};
const words=t=>t.split(/\s+/).filter(w=>/\p{L}/u.test(w)).length,nums=t=>(t.match(/\d[\d,.]*/g)||[]).length;
const c=document.querySelector('.lc-small > div:nth-child(2)'),x=c.innerText;
const cut=[...c.querySelectorAll('*')].filter(e=>e.scrollWidth>e.clientWidth+1&&e.clientWidth).map(e=>e.className+' '+e.scrollWidth+'>'+e.clientWidth);
const v=window.ApexInsights?.view(),t=window.ApexTrade?.view();
return {clock:document.querySelector('#clock')?.innerText||'',stale:document.querySelector('#stale')?.innerText||'',smallRow:r('#liveSmall'),levelCard:r(c),inner:r(c.firstElementChild),text:x,words:words(x),numbers:nums(x),cut,trades:r('#sessionTrades'),
levels:v?.levels&&{price:v.levels.price,now:v.levels.now,ageMs:v.levels.ageMs,near:v.levels.near?.length,above:v.levels.above,below:v.levels.below},line:v?.line,state:v?.state,data:window.ApexLevelPicture?.view()||null,sale:v?.sale||null,netRs:t?.netRs,now:t?.now,delta:t?.delta,factors:(document.querySelector('#insFactors')?.textContent||'').replace(/\s+/g,' ').slice(0,900),head:document.querySelector('#insHeadline')?.textContent,badge:document.querySelector('#insDetails summary')?.textContent};})()
