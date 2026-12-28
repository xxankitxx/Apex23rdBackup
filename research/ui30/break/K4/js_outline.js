(()=>{const out=[];const walk=(e,d,max)=>{if(d>max)return;for(const c of e.children){const r=c.getBoundingClientRect();const cls=[...c.classList].join('.');const t=(c.childElementCount===0?(c.textContent||'').trim().slice(0,50):'');out.push('  '.repeat(d)+c.tagName.toLowerCase()+(c.id?'#'+c.id:'')+(cls?'.'+cls:'')+(c.hidden?' [hidden]':'')+(r.width?'':' (0)')+(t?' "'+t+'"':''));walk(c,d+1,max);}};
for(const s of ['#liveCard','#liveTiles','#liveSmall','#lights','#oneRemark']){const e=document.querySelector(s);out.push('== '+s+(e?'':' MISSING'));if(e)walk(e,1,7);}
return out.join('\n');})()
