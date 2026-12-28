// Item 4: opened rows; the AVWAP and seller readings go missing for some seconds (as on a busy laptop); heights, tables, the note; back.
export default async ({js,shot,size,sleep,nav,log})=>{
  const IDS=['insAnchor','insFlow','insSellers'];
  await js(`(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));document.getElementById('fold-evidence').open=true;await w(900);document.getElementById('insDetails').open=true;await w(900);for(const id of ${JSON.stringify(IDS)})document.getElementById(id).open=true;})()`);
  await sleep(3000);
  const m=`(()=>{const o={};for(const id of ${JSON.stringify(IDS)}){const c=document.getElementById(id),b=c.lastElementChild,n=b.querySelector('.ins-aged');o[id]={h:Math.round(c.getBoundingClientRect().height),tables:b.querySelectorAll('table').length,small:c.querySelector('small').textContent.slice(0,60),lead:(b.children[0]?.innerText||b.innerText||'').replace(/\\n+/g,' | ').slice(0,120),note:n?[n.textContent,getComputedStyle(n).fontSize,Math.round(n.getBoundingClientRect().width),n.getBoundingClientRect().right<=b.getBoundingClientRect().right+1]:null,wide:[...b.querySelectorAll('table')].filter(t=>t.getBoundingClientRect().right>b.getBoundingClientRect().right+1).length};}o.page=document.documentElement.scrollHeight;o.clock=document.getElementById('insHeadline').innerText.replace(/\\n/g,' | ').slice(-60);return o;})()`;
  const say=async tag=>{const x=await js(m);log(tag+' page '+x.page+' · '+x.clock);for(const id of IDS)log('     '+id+' h '+x[id].h+' tables '+x[id].tables+' wide '+x[id].wide+' | '+x[id].small+' | '+x[id].lead+' | note '+JSON.stringify(x[id].note));return x;};
  await say('before ');
  await js(`(()=>{const l=window.ApexLevels,why='Waiting for a fresh AVWAP price snapshot from the current connection.',h=(...a)=>{const r=l(...a);return {...r,anchor:{quality:0,reason:why,forStrike:()=>({quality:0,reason:why})}};};Object.assign(h,l);window.__l=l;window.ApexLevels=h;
    const f=window.ApexFlows,g=(...a)=>f(...a);Object.assign(g,f);g.prepare=s=>{const b=f.prepare(s);return (rr,aux)=>{const r=b(rr,aux);return {...r,sellers:{quality:0,reason:'Need matched wings'}};};};window.__f=f;window.ApexFlows=g;})()`);
  await sleep(3500);
  await say('missing');
  for(const [w,h] of [[1366,768],[1280,720],[1920,1080]]){await size(w,h);await sleep(900);await say('  at '+w);
    await js(`document.querySelector('#insAnchor .ins-aged')?.scrollIntoView({block:'center'})`);await sleep(300);
    await shot('pics/a4_avwap_note_'+w+'.png');}
  await size(1366,768);
  await js(`window.ApexFlows=window.__f;window.ApexLevels=window.__l;`);
  await sleep(4000);
  await say('back   ');
};
