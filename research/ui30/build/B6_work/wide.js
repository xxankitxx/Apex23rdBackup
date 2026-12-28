(async()=>{const all=[...document.querySelectorAll('details')],W=()=>document.documentElement.scrollWidth-document.documentElement.clientWidth,out=[];
const up=d=>{const a=[];for(let e=d;e;e=e.parentElement?.closest('details'))a.push(e);return a;};
all.forEach(d=>d.open=false);await new Promise(r=>setTimeout(r,300));const base=W();
for(const d of all){const a=up(d);a.forEach(e=>e.open=true);await new Promise(r=>requestAnimationFrame(()=>setTimeout(r,30)));
 if(W()>base+1){const lim=document.documentElement.clientWidth;const wide=[...d.querySelectorAll('*')].filter(e=>e.checkVisibility()&&e.getBoundingClientRect().right>lim+1&&!e.closest('svg')).slice(0,4).map(e=>e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(e.className&&e.className.baseVal===undefined?'.'+String(e.className).split(' ')[0]:'')+' '+Math.round(e.getBoundingClientRect().width)+' in '+(e.parentElement.id||e.parentElement.className||e.parentElement.tagName));
  out.push([(d.id||d.closest('[id]')?.id||'?')+' "'+(d.querySelector('summary')?.textContent||'').trim().slice(0,50)+'"',W(),...wide]);}
 a.forEach(e=>e.open=false);}
return {base,n:all.length,out};})()
