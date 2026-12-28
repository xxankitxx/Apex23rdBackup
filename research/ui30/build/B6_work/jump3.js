(async()=>{const zz=ms=>new Promise(r=>setTimeout(r,ms)),out=[];let n=0;const tick=()=>{n++;requestAnimationFrame(tick);};requestAnimationFrame(tick);
const sel=document.getElementById('liveJump');
for(const v of ['lights','sessionTrades','liveSmall','insMethod','lights']){
 document.querySelectorAll('details').forEach(d=>{if(d.classList.contains('fold'))d.open=false;});window.scrollTo(0,0);await zz(400);
 const t0=performance.now(),n0=n;sel.value=v;sel.dispatchEvent(new Event('change',{bubbles:true}));const e=document.getElementById(v);let at=null;
 while(performance.now()-t0<12000){await zz(100);if(scrollY>0){at=Math.round(performance.now()-t0);break;}}
 await zz(600);out.push(v+' scrolled after '+at+' ms, frames '+(n-n0)+', top '+Math.round(e.getBoundingClientRect().top)+' y '+Math.round(scrollY)+' max '+Math.round(document.documentElement.scrollHeight-innerHeight)+' focus '+(document.activeElement.id||document.activeElement.tagName));}
return out;})()
