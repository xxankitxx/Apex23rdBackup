// Item 3: "Use original view", then the button "Show scores" under System and events; click it; the six rows are back.
export default async ({js,shot,size,sleep,nav,log})=>{
  const st=`(()=>{const b=document.getElementById('recoverScores'),r=b.getBoundingClientRect(),cs=getComputedStyle(b);return {hidden:b.hidden,shown:b.getClientRects().length>0,box:[Math.round(r.left),Math.round(r.top),Math.round(r.width),Math.round(r.height)],font:cs.fontSize,text:b.textContent,evidenceHidden:document.getElementById('liveEvidence').hidden,status:document.getElementById('proofStatus').textContent,vw:innerWidth};})()`;
  const pick=`(()=>{const n=document.getElementById('liveJump');n.value='view';n.dispatchEvent(new Event('change'));})()`;
  await js(`document.getElementById('fold-system').open=true`);await sleep(1500);
  log('start    '+JSON.stringify(await js(st)));
  await js(pick);await sleep(2500);
  await js(`document.getElementById('recoverScores').scrollIntoView({block:'center'})`);await sleep(400);
  log('original '+JSON.stringify(await js(st)));
  for(const [w,h] of [[1366,768],[1280,720],[1920,1080]]){await size(w,h);await js(`document.getElementById('recoverScores').scrollIntoView({block:'center'})`);await sleep(500);
    log('  at '+w+' '+JSON.stringify(await js(`(()=>{const b=document.getElementById('recoverScores'),r=b.getBoundingClientRect(),p=document.getElementById('liveProof').getBoundingClientRect();return {btn:[Math.round(r.left),Math.round(r.right),Math.round(r.width),Math.round(r.height)],aside:[Math.round(p.left),Math.round(p.right)],inside:r.left>=p.left&&r.right<=p.right,cut:b.scrollWidth>b.clientWidth,scrollW:document.documentElement.scrollWidth};})()`)));
    await shot('pics/a3_button_'+w+'.png',{crop:'#liveProof',pad:6});}
  await size(1366,768);
  await js(`document.getElementById('recoverScores').click()`);await sleep(2500);
  log('clicked  '+JSON.stringify(await js(st)));
  log('six rows on screen '+JSON.stringify(await js(`(()=>{const m=document.getElementById('marketEvidence'),r=m.getBoundingClientRect();return {top:Math.round(r.top),h:Math.round(r.height),foldOpen:document.getElementById('fold-evidence').open,view:localStorage.getItem('apex.insights.classic')};})()`)));
};
