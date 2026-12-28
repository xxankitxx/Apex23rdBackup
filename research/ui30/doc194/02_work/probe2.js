(async()=>{const $=id=>document.getElementById(id),z=ms=>new Promise(r=>setTimeout(r,ms)),out={};const vis=n=>!!n&&n.getClientRects().length>0;
$('insDetails').open=true;$('insBasket').open=true;$('proofDetails').open=true;
const b=()=>({clock:S?.now?.slice(11),held:!!S?.pos,shown:vis($('insBasket')),rows:$('insBasketRows').querySelectorAll('tbody tr').length,buttonsOff:$('insBasketRows').querySelectorAll('button:disabled').length,word:$('insBasket').querySelector('.pstate')?.textContent,callH:Math.round($('insCall').getBoundingClientRect().height),topH:Math.round($('posCall').getBoundingClientRect().height),call:$('insCall').innerText.slice(0,60),health:$('proofStatus').textContent});
for(let i=0;i<150&&!$('insBasketRows').querySelector('tr');i++)await z(100);out.flat=b();
for(let i=0;i<500&&!S?.pos;i++)await z(100);await z(4000);out.bought=b();
$('insDetails').open=false;await z(8000);out.folded=b();
for(let i=0;i<500&&!/paused/i.test($('insHeadline').textContent);i++)await z(100);await z(1500);out.paused=b();return out;})()
