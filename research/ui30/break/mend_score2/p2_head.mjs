// Item 2: the header with the new names in the list, at one size; width of the list box and of the header row.
export default async ({js,shot,size,sleep,nav,log})=>{
  const r=await js(`(()=>{const n=document.getElementById('liveJump'),b=n.getBoundingClientRect(),h=document.querySelector('header.bar').getBoundingClientRect();
    const longest=[...n.options].map(o=>o.text).sort((a,b)=>b.length-a.length)[0];
    return {vw:innerWidth,select:[Math.round(b.left),Math.round(b.width),Math.round(b.height)],header:[Math.round(h.width),Math.round(h.height)],scrollW:document.documentElement.scrollWidth,font:getComputedStyle(n).fontSize,n:n.options.length,longest};})()`);
  log(JSON.stringify(r));
  await shot('pics/a2_header_'+r.vw+'.png',{crop:'header.bar'});
};
