(async()=>{const zz=ms=>new Promise(r=>setTimeout(r,ms)),out=[];
for(const f of document.querySelectorAll('details.fold')){document.querySelectorAll('details.fold').forEach(d=>d.open=false);f.open=true;await zz(500);
 const list=[...f.querySelectorAll('canvas,svg')].filter(c=>c.checkVisibility()&&c.getBoundingClientRect().width>60&&c.getBoundingClientRect().height>24);
 for(const c of list){c.scrollIntoView({block:'center'});await zz(1500);let r;const b=c.getBoundingClientRect(),id=c.id||c.closest('[id]')?.id;
  if(c.tagName==='CANVAS'){try{const g=c.getContext('2d'),d=g.getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=16)if(d[i])n++;r=n?'drawn '+n:'BLANK';}catch(e){r='cannot read '+e.message.slice(0,40);}}
  else r=c.childElementCount?'svg '+c.querySelectorAll('*').length:'BLANK';
  out.push(f.id+' '+id+' '+Math.round(b.width)+'x'+Math.round(b.height)+' '+r);}
 if(!list.length)out.push(f.id+' no chart');}
return out;})()
