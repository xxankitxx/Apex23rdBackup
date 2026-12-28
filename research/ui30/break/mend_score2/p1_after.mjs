// Item 1, after: the same places, at 1366x768 and 1280x720. Texts under 12 px and cut texts inside the two folds are listed.
const tag=process.argv.includes('--tag')?process.argv[process.argv.indexOf('--tag')+1]:'held';
export default async ({js,shot,size,sleep,nav,log})=>{
  const open=`(async()=>{for(const id of ['fold-evidence','fold-system'])document.getElementById(id).open=true;await new Promise(r=>setTimeout(r,1800));
    const t=id=>{const e=document.getElementById(id);return !e?'NOT IN PAGE':e.getClientRects().length?e.innerText:'HIDDEN: '+e.textContent.trim().slice(0,200)};
    return {headline:t('insHeadline'),status:t('proofStatus')};})()`;
  // nothing cut, nothing overlapping, nothing under 12 px inside a box
  const check=sel=>`(()=>{const bad=[],root=document.querySelector(${JSON.stringify(sel)});if(!root)return ['NOT IN PAGE'];
    for(const e of root.querySelectorAll('*')){if(!e.getClientRects().length||e.closest('svg'))continue;const own=[...e.childNodes].some(n=>n.nodeType===3&&n.nodeValue.trim());if(!own)continue;
      const c=getComputedStyle(e),px=parseFloat(c.fontSize),r=e.getBoundingClientRect();
      if(px<12)bad.push('under 12 px: '+px+' '+e.textContent.trim().slice(0,40));
      if(e.scrollWidth>e.clientWidth+1&&c.overflow!=='visible'&&e.clientWidth>0)bad.push('cut: '+e.textContent.trim().slice(0,60)+' '+e.scrollWidth+'>'+e.clientWidth);
      if(r.right>innerWidth+1)bad.push('off screen: '+e.textContent.trim().slice(0,40));}
    return bad.slice(0,12);})()`;
  for(const [w,h] of [[1366,768],[1280,720]]){
    await size(w,h);
    log(tag+' '+w,await js(open));
    await shot(`pics/a1_${tag}_evidence_${w}.png`,{crop:'#liveEvidence',max:420});
    await shot(`pics/a1_${tag}_system_${w}.png`,{crop:'#liveProof',pad:6});
    log('faults evidence head',await js(check('#marketEvidence > summary')),'faults status',await js(check('#liveProof')));
  }
  await size(1366,768);
  await js(`document.getElementById('insDetails').open=true`);await sleep(1500);
  await shot(`pics/a1_${tag}_details_1366.png`,{crop:'#insDetails',max:1200});
  log('faults details',await js(check('#insDetails')));
  await size(1280,720);await sleep(500);
  await shot(`pics/a1_${tag}_details_1280.png`,{crop:'#insDetails',max:1200});
  log('faults details 1280',await js(check('#insDetails')));
};
