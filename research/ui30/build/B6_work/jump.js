(async()=>{const zz=ms=>new Promise(r=>setTimeout(r,ms)),out={links:[],panels:[],canvas:[],bad:0};
const shut=()=>{document.querySelectorAll('details').forEach(d=>{if(d.classList.contains('fold'))d.open=false;});window.scrollTo(0,0);};
const seen=id=>{const e=document.getElementById(id);if(!e)return 'MISSING';const r=e.getBoundingClientRect(),h=document.querySelector('header.bar').getBoundingClientRect().bottom;
 const f=e.closest('details.fold');const ok=e.checkVisibility()&&r.top<innerHeight-60&&r.bottom>h&&(r.top>=h-2||r.height>innerHeight);return (ok?'ok':'BAD')+' top '+Math.round(r.top)+' under '+Math.round(h)+(f?' fold '+f.id+(f.open?' open':' SHUT'):'');};
for(const a of document.querySelectorAll('.jumps a[href^="#"]')){shut();await zz(150);a.click();await zz(900);const s=seen(a.getAttribute('href').slice(1));if(!s.startsWith('ok')||/SHUT/.test(s))out.bad++;out.links.push(a.textContent+' '+a.getAttribute('href')+' '+s);}
const sel=document.getElementById('liveJump');const opts=[...sel.options].filter(o=>o.value).map(o=>[o.value,o.textContent]);
for(const [v,t] of opts){shut();await zz(150);sel.value=v;sel.dispatchEvent(new Event('change',{bubbles:true}));await zz(900);const id=v.replace(/^#/,'');let s=document.getElementById(id)?seen(id):'(action '+v+')';if(/BAD|SHUT|MISSING/.test(s))out.bad++;out.panels.push(t+' → '+v+' '+s);}
return out;})()
