(async()=>{
  const seen=[];let last=null,n=0,cost=0,errs=0;const t0=Date.now();
  window.addEventListener('error',()=>errs++);
  while(Date.now()-t0<30000){
    const v=window.ApexInsights.view(),money=[...document.querySelectorAll('#liveCard *')].map(e=>e.childElementCount?'':e.textContent.trim()).find(t=>/Buying and selling now costs|No money in a trade/.test(t))||'';
    if(v.cost)cost++;
    const now=money.replace(/₹[\d,]+/,'₹N')+' / '+v.state+' / '+(v.word||'-');
    if(now!==last){seen.push(Math.round((Date.now()-t0)/100)/10+'s '+now);last=now;}
    n++;await new Promise(r=>setTimeout(r,200));
  }
  const v=window.ApexInsights.view(),small=[...document.querySelectorAll('#liveSmall *')].map(e=>e.childElementCount?'':e.textContent.trim()).filter(Boolean).join(' | ').slice(0,300);
  return JSON.stringify({looks:n,withCost:cost,changes:seen.length-1,seen:seen.slice(0,12),cost:v.cost,stocks:v.stocks,queue:v.queue,shown:v.shown,side:v.side,strike:v.strike,small,errs});
})()
