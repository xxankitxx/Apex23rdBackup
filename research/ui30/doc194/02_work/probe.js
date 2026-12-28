(async()=>{const $=id=>document.getElementById(id),z=ms=>new Promise(r=>setTimeout(r,ms)),out={};
const vis=n=>!!n&&n.getClientRects().length>0;
const foc=()=>{const a=document.activeElement;return a===document.body?'BODY (lost)':(a.id||a.parentElement?.id+' > '+a.tagName)};
const nav=()=>{const o=[...$('liveJump').options].filter(x=>x.value&&x.value!=='view');return {off:o.filter(x=>x.disabled).length,of:o.length,names:o.filter(x=>x.disabled).map(x=>x.text)}};
const S5=['sessionRoom','sessionZones','sessionBreadth','sessionQueue','sessionRisk'];
const snap=k=>{const t=$(TARGET);out[k]={clock:S?.now?.slice(11),paused:$('insHeadline').textContent.slice(0,70),focus:foc(),y:Math.round(scrollY),top:vis(t)?Math.round(t.getBoundingClientRect().top):'GONE',
 readTop:Math.round($('voicecard').getBoundingClientRect().top),page:document.documentElement.scrollHeight,five:S5.filter(i=>vis($(i))).length,open:[$('insDetails').open,$('sessionQueue').open,$('insBasket').open],basket:vis($('insBasket')),states:Object.fromEntries([...document.querySelectorAll('[data-pstate]')].map(n=>[n.id,n.dataset.pstate+':'+(n.querySelector('.pstate')?.textContent||'')])),
 health:$('proofStatus').textContent,jumpsGone:[...document.querySelectorAll('.jumps a')].filter(a=>a.hidden).length};};
const TARGET='insMethod';
$('proofDetails').open=true;
$('insDetails').open=true;await z(400);$('sessionQueue').open=true;$('insBasket').open=true;await z(1500);
$(TARGET).scrollIntoView({block:'center'});await z(300);$(TARGET).querySelector('summary').focus({preventScroll:true});await z(400);
snap('before');out.navBefore=nav();
let changes=0,last=null;const w=setInterval(()=>{const v=S5.map(i=>vis($(i))).join();if(last!==null&&v!==last)changes++;last=v;},100);
for(let i=0;i<300&&!/paused/i.test($('insHeadline').textContent);i++)await z(100);
await z(700);snap('paused');out.navPaused=nav();
for(let i=0;i<450&&/paused/i.test($('insHeadline').textContent);i++)await z(100);
await z(3000);snap('after');clearInterval(w);out.fiveSwitches=changes;out.proof=$('proofBody').textContent.split('\n').filter(l=>/rendered|call/i.test(l));return out;})()
