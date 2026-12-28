(async()=>{const zz=ms=>new Promise(r=>setTimeout(r,ms)),out=[];
const sel=document.getElementById('liveJump');
for(const v of ['insReadout','insMethod','sessionBreadth','sessionQueue','insAnchor','insWatch','lights','straddle']){
 document.querySelectorAll('details').forEach(d=>{if(d.classList.contains('fold'))d.open=false;});window.scrollTo(0,0);await zz(400);
 const t0=performance.now();sel.value=v;sel.dispatchEvent(new Event('change',{bubbles:true}));const e=document.getElementById(v),L=[];
 for(let i=0;i<9;i++){await zz(400);L.push(Math.round(performance.now()-t0)+':'+Math.round(e.getBoundingClientRect().top)+'/'+Math.round(scrollY));}
 out.push(v+' '+L.join('  ')+' max '+Math.round(document.documentElement.scrollHeight-innerHeight));}
return {out,smooth:getComputedStyle(document.documentElement).scrollBehavior};})()
