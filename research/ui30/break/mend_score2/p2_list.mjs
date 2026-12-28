// Item 2: every entry of the Panels list beside the heading that stands on the page at its target.
export default async ({js,shot,size,sleep,nav,log})=>{
  const r=await js(`(async()=>{for(let k=0;k<3;k++){for(const d of document.querySelectorAll('details'))if(!d.open)d.open=true;await new Promise(r=>setTimeout(r,800));}
    const own=e=>e?[...e.childNodes].map(n=>n.nodeType===3?n.nodeValue:n.nodeType===1&&!['SMALL','SPAN'].includes(n.tagName)?n.textContent:'').join(' ').replace(/\\s+/g,' ').trim():'';
    return [...document.getElementById('liveJump').options].map(o=>{const e=document.getElementById(o.value);if(!e)return [o.value,o.text,'NO TARGET'];
      const h=e.tagName==='DETAILS'?e.querySelector(':scope > summary'):e.querySelector('h2, .sec-head h2')||null;
      const fold=e.closest('details.fold')?.querySelector(':scope > summary b')?.textContent||'';
      return [o.value,o.text,e.tagName.toLowerCase(),h?(h.tagName==='SUMMARY'?h.innerText.replace(/\\n/g,' | ').slice(0,90):own(h)+' || '+h.innerText.replace(/\\n/g,' | ').slice(0,80)):'(no heading) '+(e.innerText||'').replace(/\\n/g,' | ').slice(0,70),fold,e.getAttribute('aria-label')||''];});})()`);
  for(const x of r)log(x.join('  ¦  '));
};
