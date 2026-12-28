// Item 2, after: the names of the Panels list beside the headings, and that each entry still reaches its panel.
export default async ({js,shot,size,sleep,nav,log})=>{
  const r=await js(`(async()=>{const nav=document.getElementById('liveJump'),out=[];
    const own=h=>[...h.childNodes].filter(n=>n.nodeType===3).map(n=>n.nodeValue).join(' ').replace(/\\s+/g,' ').trim();
    for(const o of [...nav.options]){if(!o.value||o.value==='view')continue;
      nav.value=o.value;nav.dispatchEvent(new Event('change'));await new Promise(r=>setTimeout(r,350));
      const e=document.getElementById(o.value),b=e?.getBoundingClientRect(),h=e?.tagName==='DETAILS'?e.querySelector(':scope > summary'):e?.querySelector('h2');
      out.push([o.text,o.value,e&&e.getClientRects().length?'reached top '+Math.round(b.top):'NOT SHOWN',h?(e.tagName==='DETAILS'?h.innerText.replace(/\\n/g,' | ').slice(0,60):own(h)):'-']);}
    return {n:nav.options.length,out,width:nav.getBoundingClientRect().width};})()`);
  log('entries '+r.n+' · select width '+r.width);for(const x of r.out)log(x.join('  ¦  '));
  await js('scrollTo(0,0)');await sleep(500);
  await shot('pics/a2_header_1366.png',{crop:'header.bar'});
  await size(1280,720);await shot('pics/a2_header_1280.png',{crop:'header.bar'});
  await size(1920,1080);await shot('pics/a2_header_1920.png',{crop:'header.bar'});
};
