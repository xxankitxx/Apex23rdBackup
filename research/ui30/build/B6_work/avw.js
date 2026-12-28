(async()=>{const d=document.getElementById('insAnchor');d.open=true;await new Promise(r=>setTimeout(r,500));const t=d.querySelector('table.ins-avwap');const out=[];
for(let e=t.querySelector('caption small')||t;e&&e!==document.body;e=e.parentElement){const s=getComputedStyle(e),r=e.getBoundingClientRect();out.push([e.tagName+(e.id?'#'+e.id:'')+'.'+String(e.className).slice(0,40),Math.round(r.width),s.display,s.whiteSpace,s.overflowX,s.width,s.minWidth,s.gridTemplateColumns.slice(0,60)].join(' | '));}
return {out,html:t.outerHTML.slice(0,900)};})()
