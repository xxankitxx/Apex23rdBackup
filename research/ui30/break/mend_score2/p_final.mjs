// The page as it stands with the six mends: first screen untouched, the two folds, Details, the list. Held or flat (--tag).
const tag=process.argv.includes('--tag')?process.argv[process.argv.indexOf('--tag')+1]:'held';
export default async ({js,shot,size,sleep,nav,log})=>{
  const first=`(()=>{const c=document.getElementById('liveCard').getBoundingClientRect(),h=document.querySelector('header.bar').getBoundingClientRect();return {card:[Math.round(c.top),Math.round(c.height)],header:Math.round(h.height),scrollW:document.documentElement.scrollWidth,vw:innerWidth,firstScreenText:document.body.innerText.length};})()`;
  const check=sel=>`(()=>{const bad=[],root=document.querySelector(${JSON.stringify(sel)});if(!root)return ['NOT IN PAGE'];
    for(const e of root.querySelectorAll('*')){if(!e.getClientRects().length||e.closest('svg'))continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim());if(!own)continue;
      const c=getComputedStyle(e),px=parseFloat(c.fontSize),r=e.getBoundingClientRect();
      if(px<12)bad.push('under 12 px: '+px+' '+e.textContent.trim().slice(0,40));
      if(e.scrollWidth>e.clientWidth+1&&c.overflow!=='visible'&&e.clientWidth>0)bad.push('cut: '+e.textContent.trim().slice(0,60)+' '+e.scrollWidth+'>'+e.clientWidth);
      if(r.right>innerWidth+1)bad.push('off screen: '+e.textContent.trim().slice(0,40));}
    return bad.slice(0,10);})()`;
  for(const [w,h] of [[1366,768],[1280,720],[1920,1080]]){
    await size(w,h);await sleep(500);
    log(tag+' '+w+' first screen '+JSON.stringify(await js(first)));
  }
  await size(1366,768);
  const texts=await js(`(async()=>{for(const id of ['fold-evidence','fold-system'])document.getElementById(id).open=true;await new Promise(r=>setTimeout(r,1500));document.getElementById('insDetails').open=true;await new Promise(r=>setTimeout(r,1500));
    const t=id=>{const e=document.getElementById(id);return !e?'NOT IN PAGE':e.getClientRects().length?e.innerText.replace(/\\n+/g,' | '):'HIDDEN'};
    const n=document.getElementById('liveJump');n.dispatchEvent(new Event('focus'));
    return {headline:t('insHeadline'),status:t('proofStatus'),readoutHead:t('insReadout').slice(0,260),cards:[...document.querySelectorAll('#insFactors details small')].map(x=>x.textContent).join(' ¦ '),strip:t('peerBooks').slice(0,160),list:[...n.options].length,button:document.getElementById('recoverScores').hidden};})()`);
  for(const k of Object.keys(texts))log('  '+k+': '+texts[k]);
  for(const [w,h] of [[1366,768],[1280,720],[1920,1080]]){
    await size(w,h);await sleep(600);
    log('  faults at '+w+': title '+JSON.stringify(await js(check('#marketEvidence > summary')))+' status '+JSON.stringify(await js(check('#liveProof')))+' details '+JSON.stringify(await js(check('#insDetails'))));
  }
  await size(1366,768);await sleep(400);
  await shot('pics/final_'+tag+'_evidence_1366.png',{crop:'#liveEvidence',max:900});
};
