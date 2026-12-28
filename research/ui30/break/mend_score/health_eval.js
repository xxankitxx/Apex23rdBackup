(async()=>{
  const d=document.getElementById('proofDetails');d.open=true;d.dispatchEvent(new Event('toggle'));
  await new Promise(r=>setTimeout(r,20000));
  const name=document.querySelector('#liveCard .lc-name')?.textContent,src=window.ApexInsights&&1;
  return JSON.stringify({status:document.getElementById('proofStatus').textContent,body:document.getElementById('proofBody').textContent.split('\n').slice(0,8),cardName:name,warning:document.getElementById('liveProof').dataset.warning,
    kept:Object.keys(localStorage).filter(k=>/apex\.visible/.test(k)).map(k=>k+' '+localStorage.getItem(k).length+' chars')});
})()
