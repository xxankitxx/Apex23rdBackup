// Item 1, before: the words in the opened folds Market evidence and System and events, held and flat.
export default async ({js,shot,size,sleep,nav,log})=>{
  const open=`(async()=>{for(const id of ['fold-evidence','fold-system'])document.getElementById(id).open=true;await new Promise(r=>setTimeout(r,1800));
    const t=id=>{const e=document.getElementById(id);return !e?'NOT IN PAGE':e.getClientRects().length?e.innerText:'HIDDEN: '+e.textContent.trim().slice(0,200)};
    return {headline:t('insHeadline'),status:t('proofStatus'),readout:t('insReadout').slice(0,500),peer:t('peerBooks'),req:t('insRequirements'),cards:[...document.querySelectorAll('#insFactors > details > summary')].map(e=>e.innerText.replace(/\\n/g,' | '))};})()`;
  log('held',await js(open));
  await shot('pics/b1_held_evidence_1366.png',{crop:'#fold-evidence',max:900});
  await shot('pics/b1_held_system_1366.png',{crop:'#liveProof',pad:6});
  await js(`document.getElementById('insDetails').open=true`);await sleep(1500);
  log('details',await js(`document.getElementById('insReadout').innerText.slice(0,700)`));
  await shot('pics/b1_held_details_1366.png',{crop:'#insDetails',max:1400});
};
