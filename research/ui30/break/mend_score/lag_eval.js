(async()=>{
  const seen=[];let last=null,n=0;const t0=Date.now();
  while(Date.now()-t0<45000){
    const v=window.ApexInsights.view(),card=document.querySelector('#liveCard'),own=document.querySelector('#liveCard [data-live="fresh"], #liveCard .lc-fresh')?.textContent?.trim()||'';
    const now=v.state+' / '+(card?.dataset.state||'')+' / '+own;
    if(now!==last){seen.push(Math.round((Date.now()-t0)/100)/10+'s '+now);last=now;}
    n++;await new Promise(r=>setTimeout(r,200));
  }
  return JSON.stringify({looks:n,changes:seen.length-1,seen:seen.slice(0,14),lag:window.S?.health?.lag_s,note:window.ApexInsights.view().note});
})()
