(async()=>{
  const d=document.getElementById('proofDetails');d.open=true;d.dispatchEvent(new Event('toggle'));
  await new Promise(r=>setTimeout(r,14000));
  const body=document.getElementById('proofBody').textContent.split('\n');
  return JSON.stringify({status:document.getElementById('proofStatus').textContent,lines:body.length,call:body.filter(l=>/One call|word changed|day before|WRONG|^Held/.test(l)).map(l=>l.slice(0,330)),
    word:document.querySelector('#liveCard [data-live="word"]')?.textContent,total:document.querySelector('#liveCard [data-live="total"]')?.textContent,name:document.querySelector('#liveCard .lc-name')?.textContent});
})()
