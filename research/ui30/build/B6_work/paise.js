(async()=>{document.querySelectorAll('details').forEach(d=>d.open=true);await new Promise(r=>setTimeout(r,2500));
const out={},w=document.createTreeWalker(document.body,4);while(w.nextNode()){const t=w.currentNode,p=t.parentElement;if(!p||p.closest('script,style')||!p.checkVisibility())continue;
 for(const m of t.data.matchAll(/₹\s?[+\-−]?[\d,]+\.\d+/g)){const id=p.closest('[id]')?.id||'?';(out[id]=out[id]||[]).push(t.data.trim().slice(Math.max(0,m.index-40),m.index+40));}}
return Object.fromEntries(Object.entries(out).map(([k,v])=>[k,[v.length,...[...new Set(v)].slice(0,3)]]));})()
