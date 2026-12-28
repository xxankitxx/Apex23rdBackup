// K4: last look at the page as it stands after the mends of 22:17-22:28: only the things I am about to report.
import {open} from './cdp.mjs';
const p=await open([1366,768]);const base='http://127.0.0.1:8874/?scenario=';
const T=`const t=s=>{const e=document.querySelector(s);return e&&e.checkVisibility({visibilityProperty:true})?e.innerText.replace(/\\s+/g,' ').trim():null;};`;
await p.go(base+'flat&warm=60');await p.sleep(6000);
console.log('FLAT',JSON.stringify(await p.js(`(async()=>{${T}for(const id of ['fold-remarks','fold-evidence','fold-straddle'])document.getElementById(id).open=true;await new Promise(r=>setTimeout(r,1500));
  const rs=document.getElementById('cmtreviewrs'),box=document.getElementById('cmtreview');const a=rs.getBoundingClientRect(),b=box.getBoundingClientRect();
  return {review:t('#cmtreview'),reviewLine:t('#cmtreviewrs'),lineRight:Math.round(a.right),boxRight:Math.round(b.right),cutBy:Math.round(a.right-b.right),scroll:[rs.scrollWidth,rs.clientWidth],peer:t('#peerBooks'),waits:t('#liveCard .lc-waits'),money:t('#liveCard .lc-money'),small:t('#liveSmall'),spike:(t('#fold-straddle')||'').slice(-160),tstats:t('#tstats'),row:t('#tt tbody tr')};})()`)));
await p.js(`document.getElementById('fold-remarks').scrollIntoView({block:'start'})`);await p.sleep(500);await p.pic('pics/final_flat_remarks_1366.png');
await p.sleep(400);
await p.go(base+'flat&warm=60',{keep:true});await p.sleep(5000);
await p.send('Emulation.setDeviceMetricsOverride',{width:1920,height:1080,deviceScaleFactor:1,mobile:false});await p.sleep(1200);
console.log('FLAT 1920',JSON.stringify(await p.js(`(async()=>{document.getElementById('fold-remarks').open=true;await new Promise(r=>setTimeout(r,1200));const rs=document.getElementById('cmtreviewrs'),box=document.getElementById('cmtreview');return {line:rs.innerText,cutBy:Math.round(rs.getBoundingClientRect().right-box.getBoundingClientRect().right),scroll:[rs.scrollWidth,rs.clientWidth]};})()`)));
await p.send('Emulation.setDeviceMetricsOverride',{width:1366,height:768,deviceScaleFactor:1,mobile:false});
await p.go(base+'held_win&warm=60');await p.sleep(6000);
console.log('HELD',JSON.stringify(await p.js(`(async()=>{${T}for(const id of ['fold-forecast','fold-evidence','fold-straddle','fold-system'])document.getElementById(id).open=true;await new Promise(r=>setTimeout(r,1500));
  const nav=document.getElementById('liveJump');const opts=[...nav.options].map(o=>o.textContent);
  return {hero:t('#labplain .fx-hero'),stand:t('#labstand'),glance:t('#labglance')||t('.lab-glance'),peer:t('#peerBooks'),foot:t('#liveCard .lc-foot'),options:opts.length,names:opts.slice(1,12),recover:{there:!!document.getElementById('recoverScores'),hidden:document.getElementById('recoverScores')?.hidden}};})()`)));
// original view
const r=await p.js(`(async()=>{${T}const nav=document.getElementById('liveJump');const o=[...nav.options].find(x=>/original view/i.test(x.textContent));if(!o)return 'no entry';nav.value=o.value;nav.dispatchEvent(new Event('change',{bubbles:true}));await new Promise(r=>setTimeout(r,3500));
  document.getElementById('fold-system').open=true;await new Promise(r=>setTimeout(r,1500));const b=document.getElementById('recoverScores');
  return {entryNow:[...nav.options].map(x=>x.textContent).filter(x=>/original|market evidence/i.test(x)),button:b?{hidden:b.hidden,visible:b.checkVisibility({visibilityProperty:true}),text:b.textContent}:null,rows:!!document.querySelector('#insFactors')?.checkVisibility(),total:t('#liveCard .lc-score')};})()`);
console.log('ORIGINAL VIEW',JSON.stringify(r));
console.log('errors',JSON.stringify(p.errors.slice(0,3)));p.close();process.exit(0);
