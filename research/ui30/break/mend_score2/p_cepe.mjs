// Where does the page print CE / PE? Every fold open; each text with the ids above it.
export default async ({js,shot,size,sleep,nav,log})=>{
  const find=`(async()=>{for(let k=0;k<4;k++){for(const d of document.querySelectorAll('details'))if(!d.open)d.open=true;await new Promise(r=>setTimeout(r,900));}
    const out={},w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
    while(n=w.nextNode()){const t=n.nodeValue;if(!/(^|[^A-Za-z])(CE|PE)([^A-Za-z]|$)/.test(t))continue;const p=n.parentElement;if(!p||p.closest('script,style,option'))continue;
      const ids=[];for(let e=p;e&&e!==document.body;e=e.parentElement)if(e.id)ids.push(e.id);
      const key=ids.slice(0,3).join(' < ');(out[key]??=[]).push(t.trim().replace(/\\s+/g,' ').slice(0,150));}
    for(const k in out)out[k]=[...new Set(out[k])].slice(0,6);
    const attrs=[...document.querySelectorAll('[title],[aria-label]')].map(e=>[(e.closest('[id]')||{}).id,e.getAttribute('title')||e.getAttribute('aria-label')]).filter(x=>/(^|[^A-Za-z])(CE|PE)([^A-Za-z]|$)/.test(x[1])).map(x=>x[0]+': '+x[1].slice(0,120));
    return {out,attrs:[...new Set(attrs)].slice(0,30)};})()`;
  log(process.argv.includes('--tag')?process.argv[process.argv.indexOf('--tag')+1]:'page',await js(find));
};
