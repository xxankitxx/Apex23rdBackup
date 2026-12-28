// The three small cards with the longest texts they can get, at every width: nothing may be cut. Usage: node serve.mjs, then node small.mjs
import {chrome,sleep} from '../../agents/09_work/cdp.mjs';
const W='D:/ApexOptions/research/ui30/build/B4_work',c=await chrome(9845,W+'/chrome2');let bad=0;
await c.send('Emulation.setFocusEmulationEnabled',{enabled:true});
const LONG=['38% of Nifty for it · 28% against · 66% seen','47% of Nifty for it · 3% against · 50% seen · HDFCBANK, RELIANCE +5 missing','100% of Nifty for it · 0% against','20% of Nifty for it · 10% against · 30% seen · BAJFINANCE, HINDUNILVR +12 missing'];
for(const [w,h] of [[1280,720],[1366,768],[1536,864],[1920,1080],[2560,1440]]){
  await c.size(w,h);await c.send('Page.navigate',{url:'http://127.0.0.1:8844/'});
  for(let i=0;i<60;i++){if(await c.ev("typeof STATES!=='undefined'&&!!document.querySelector('.lc')&&!!document.querySelector('.lc-tiles')"))break;await sleep(250);}
  for(const [i,line] of LONG.entries()){
    await c.ev(`(()=>{const v=STATES.for[0];v.stocks={line:${JSON.stringify(line)}};v.queue={line:'Selling absorbed at the bid, waiting'};if(${i}===0)v.rows=v.rows.map((r,k)=>k?r:{...r,points:null,counted:false,state:'waiting',waitS:8});go('for');})()`);await sleep(350);
    const r=await c.ev(`(()=>[...document.querySelectorAll('.lc-small>div')].map(d=>{const b=d.getBoundingClientRect(),o=[];for(const e of d.children){if(!e.textContent)continue;const g=document.createRange();g.selectNodeContents(e);const t=g.getBoundingClientRect();o.push(e.tagName+' '+Math.round(b.right-t.right)+'/'+Math.round(b.bottom-t.bottom));}return o.join(' ');}))()`);
    const t0=await c.ev(`document.querySelector('.lc-tiles li small').textContent`);
    const over=r.some(x=>x.split(' ').some(y=>/^-?[0-9]+[/]-?[0-9]+$/.test(y)&&y.split('/').some(z=>+z<0)));if(over)bad++;
    console.log(w,i,over?'CUT':'fits',JSON.stringify(r),i===0?'tile 1: '+t0:'');
    if(i===0&&(w===1280||w===1920))await c.shot(W+'/shots/'+w+'_small.png');}}
console.log(bad?bad+' cut':'nothing is cut');await c.close();process.exit(bad?1:0);
