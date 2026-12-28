// The longest heading the score line can have, at every width: nothing may leave the middle column. Usage: node long.mjs
import {chrome,sleep} from '../../agents/09_work/cdp.mjs';
const W='D:/ApexOptions/research/ui30/build/B4_work',c=await chrome(9844,W+'/chrome');let bad=0;
await c.send('Emulation.setFocusEmulationEnabled',{enabled:true});
for(const [w,h] of [[1280,720],[1366,768],[1536,864],[1920,1080],[2560,1440]]){
  await c.size(w,h);await c.send('Page.navigate',{url:'http://127.0.0.1:8844/'});
  for(let i=0;i<60;i++){if(await c.ev("typeof STATES!=='undefined'&&!!document.querySelector('.lc')&&!!document.querySelector('.lc-tiles')"))break;await sleep(250);}
  await c.ev("go('for')");await sleep(500);
  const r=await c.ev(`(()=>{const q=s=>document.querySelector(s),since=q('.sct-since'),back=q('.sct-back');
    since.textContent=(window.ApexScoreTrail.LONGEST||'▼ 100 down since 10:08 · then +100 on 3 answers');back.textContent='▼ 100 in the last minute';back.hidden=false;back.style.removeProperty('display');
    const m=q('.lc-mid').getBoundingClientRect(),out={col:Math.round(m.width)};
    for(const [k,s] of [['chart','.sct canvas'],['since','.sct-since'],['back','.sct-back'],['top','.sct-top'],['foot','.sct-foot']]){const e=q(s);const g=document.createRange();g.selectNodeContents(e);const b=(e.tagName==='CANVAS'?e:g).getBoundingClientRect(),hd=q('.sct-head').getBoundingClientRect();
      const seen=b.top<hd.bottom-2||!['since','back'].includes(k);out[k]=seen?Math.round(m.right-b.right):'not shown';}return out;})()`);
  const over=Object.entries(r).filter(([k,v])=>k!=='col'&&typeof v==='number'&&v<0);bad+=over.length;
  console.log(w,JSON.stringify(r),over.length?'LEAVES THE COLUMN: '+over.map(x=>x[0]).join(', '):'inside');
  if(w===1366)await c.shot(W+'/shots/'+w+'_long.png');}
console.log(bad?bad+' faults':'nothing leaves the column');await c.close();process.exit(bad?1:0);
