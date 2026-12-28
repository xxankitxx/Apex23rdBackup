// K4: short looks at states the four main runs do not show.  node special.mjs nav|gap|pending|sale|closed|lose [--size 1366x768]
import fs from 'node:fs';import {open} from './cdp.mjs';import {ROWS} from './rows.mjs';
const what=process.argv[2];const arg=(k,d)=>{const i=process.argv.indexOf('--'+k);return i<0?d:process.argv[i+1];};
const [W,H]=arg('size','1366x768').split('x').map(Number);const base='http://127.0.0.1:8874/?scenario=';
const p=await open([W,H]);const t0=Date.now(),el=()=>((Date.now()-t0)/1000).toFixed(0)+'s';
const say=(...a)=>console.log(`[${el()}]`,...a);
const J=x=>JSON.stringify(x);
const load=async(sc,extra='')=>{await p.go(base+sc+extra);await p.js(fs.readFileSync('collect.js','utf8'));say('ready',sc+extra);};
// short facts of the first screen
const facts=`(()=>{const t=s=>{const e=document.querySelector(s);return e&&e.checkVisibility({visibilityProperty:true})?e.innerText.replace(/\\s+/g,' ').trim():null;};
  const r=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height)];};
  return {clock:t('#clock')||t('#t-clock'),head:t('#liveCard .lc-head'),line:t('#liveCard .lc-line'),score:t('#liveCard .lc-score'),money:t('#liveCard .lc-money'),rail:t('#liveCard .lc-rail'),foot:t('#liveCard .lc-foot'),skips:t('#liveCard .lc-skips'),waits:t('#liveCard .lc-waits'),
    strip:t('#strip'),stale:t('#stale'),flash:t('#tradeflash'),laptop:t('#laptopalert'),health:t('#health'),chip:t('#phase'),money2:t('.money'),remark:t('#oneRemark'),small:t('#liveSmall'),tiles:t('#liveTiles'),
    bar:r('header.bar'),stripR:r('#strip'),card:r('#liveCard'),pstates:[...document.querySelectorAll('[data-pstate]')].filter(e=>e.checkVisibility({visibilityProperty:true})).map(e=>(e.id||e.className)+':'+e.dataset.pstate+':'+(e.title||'').slice(0,60))};})()`;
const rowsOf=async(nos)=>{const r=await p.js(`window.__k4.collect(${J(ROWS.filter(x=>nos.includes(x.no)))})`);for(const x of r.rows)console.log(`   #${x.no} ${x.shown?'shown':x.n?'in page, not shown':'NOT IN PAGE'} px${x.minPx??''} cr${x.minCr??''} ${x.cut&&x.cut.length?'CUT ':''}${x.pstate?'['+x.pstate+'] ':''}| ${(x.vis||('(hidden) '+(x.all||''))).slice(0,420)}`);return r;};
const strip=async(name,top,h)=>{let i=0;for(let y=top;y<top+h;y+=950,i++)await p.pic(`pics/${name}_${i}.png`,[0,y,W,Math.min(950,top+h-y)]);return i;};

if(what==='nav'){
  await load('held_win','&warm=60');await p.sleep(4000);
  const probe=`(()=>{const hb=document.querySelector('header.bar').getBoundingClientRect().bottom;const sb=(document.querySelector('#strip')||{getBoundingClientRect:()=>({bottom:hb})}).getBoundingClientRect().bottom;
    const h=location.hash;let e=null;try{e=h?document.querySelector(h):null;}catch{};const d=e&&e.closest('details.fold');const b=e&&e.getBoundingClientRect();
    return {hash:h,found:!!e,shown:!!e&&e.checkVisibility({visibilityProperty:true}),top:b?Math.round(b.top):null,headerBottom:Math.round(hb),stripBottom:Math.round(sb),fold:d?d.id+(d.open?' open':' CLOSED'):'',openFolds:[...document.querySelectorAll('details.fold[open]')].map(x=>x.id).join(','),scrollY:Math.round(scrollY),text:e?(e.querySelector('summary,h2,h3,.ph-title')||e).innerText.replace(/\\s+/g,' ').slice(0,60):''};})()`;
  const reset=`(()=>{for(const d of document.querySelectorAll('details.fold[open]'))d.open=false;history.replaceState(null,'',location.pathname+location.search);scrollTo(0,0);})()`;
  const links=await p.js(`[...document.querySelectorAll('nav.jumps a')].map((a,i)=>({i,text:a.innerText.trim(),href:a.getAttribute('href'),shown:a.checkVisibility({visibilityProperty:true})}))`);
  say('links',J(links));
  for(const l of links.filter(x=>x.shown)){await p.js(`document.querySelectorAll('nav.jumps a')[${l.i}].click()`);await p.sleep(1100);say('link',l.text,J(await p.js(probe)));if(l.text==='Scores')await p.pic('pics/nav_scores_1366.png');await p.js(reset);await p.sleep(300);}
  const opts=await p.js(`[...document.querySelectorAll('#liveJump option')].map((o,i)=>({i,text:o.textContent.trim(),value:o.value,hidden:o.hidden,disabled:o.disabled,group:o.parentElement.tagName==='OPTGROUP'?o.parentElement.label:''}))`);
  say('panels list',opts.length,J(opts));
  for(const o of opts.filter(x=>x.value&&!x.hidden&&!x.disabled&&!/original|show market/i.test(x.text))){
    await p.js(`(()=>{const s=document.querySelector('#liveJump');s.value=${J(o.value)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);await p.sleep(900);
    const r=await p.js(`(()=>{const v=${J(o.value)};let e=null;try{e=document.getElementById(v.replace(/^#/,''))||document.querySelector(v);}catch{};const hb=document.querySelector('header.bar').getBoundingClientRect().bottom;const b=e&&e.getBoundingClientRect();const d=e&&e.closest('details.fold');
      const chain=[];for(let x=e&&e.parentElement;x;x=x.parentElement)if(x.tagName==='DETAILS'&&!x.open)chain.push(x.id||'details');
      return {found:!!e,shown:!!e&&e.checkVisibility({visibilityProperty:true}),h:b?Math.round(b.height):null,top:b?Math.round(b.top):null,headerBottom:Math.round(hb),fold:d?d.id+(d.open?' open':' CLOSED'):'',closedAbove:chain.join(','),scrollY:Math.round(scrollY),sel:document.querySelector('#liveJump').value};})()`);
    say('panel',o.text,'=>',J(r));await p.js(reset);await p.sleep(250);}
  // row 62 and 61: the fold inside the trade row
  const tr=await p.js(`(()=>{const s=document.querySelector('#tt details summary, #tt summary');if(!s)return 'no fold in #tt';s.click();return s.innerText;})()`);await p.sleep(700);
  say('trade row fold',tr);const b=await p.js(`(()=>{const e=document.querySelector('#sessionTrades');const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height)];})()`);
  await p.pic('pics/nav_traderow_1366.png',[0,b[0],W,b[1]]);await rowsOf([59,60,61,62]);
  // row 6 and 244: the old view
  const orig=opts.find(x=>/original/i.test(x.text));
  if(orig){await p.js(`(()=>{const s=document.querySelector('#liveJump');s.value=${J(orig.value)};s.dispatchEvent(new Event('change',{bubbles:true}));})()`);await p.sleep(1500);
    say('after "'+orig.text+'"',J(await p.js(`({hiddenKey:localStorage.getItem('apex.marketEvidence.hidden'),evidence:!!document.querySelector('#marketEvidence')&&document.querySelector('#marketEvidence').hidden,total:(document.querySelector('#liveCard .lc-total')||{}).innerText,word:(document.querySelector('#liveCard .lc-word')||{}).innerText,tiles:document.querySelector('#liveTiles').innerText.replace(/\\s+/g,' ').slice(0,200),foldEvidence:(document.querySelector('#fold-evidence')||{hidden:null}).hidden,foldTitle:(document.querySelector('#fold-evidence summary')||{}).innerText,options:[...document.querySelectorAll('#liveJump option')].filter(o=>!o.hidden).map(o=>o.textContent.trim()).join(' | '),showBtn:[...document.querySelectorAll('button')].filter(b=>/show scores/i.test(b.innerText)).map(b=>b.id+':'+b.checkVisibility({visibilityProperty:true})).join(',')})`)));
    await p.js('scrollTo(0,0)');await p.pic('pics/nav_original_first_1366.png');
    await p.js(`(()=>{for(const d of document.querySelectorAll('#fold-evidence,#fold-system,#fold-before'))d.open=true;})()`);await p.sleep(900);
    for(const id of ['fold-evidence','fold-system']){const r=await p.js(`(()=>{const e=document.getElementById(${J(id)});const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height)];})()`);await p.pic(`pics/nav_original_${id}_1366.png`,[0,r[0],W,Math.min(r[1],950)]);}
    await rowsOf([6,28,53,110,112,116,244]);
    const back=await p.js(`(()=>{const b=[...document.querySelectorAll('button')].find(b=>/show scores/i.test(b.innerText)&&b.checkVisibility({visibilityProperty:true}));if(b){b.click();return 'clicked '+b.innerText;}const s=document.querySelector('#liveJump');const o=[...s.options].find(o=>/show market/i.test(o.textContent));if(o){s.value=o.value;s.dispatchEvent(new Event('change',{bubbles:true}));return 'picked '+o.textContent;}return 'no way back found';})()`);await p.sleep(1500);
    say('back:',back,J(await p.js(`({hiddenKey:localStorage.getItem('apex.marketEvidence.hidden'),evidence:document.querySelector('#marketEvidence').hidden,factors:!!document.querySelector('#insFactors')&&document.querySelector('#insFactors').checkVisibility({visibilityProperty:true})})`)));
  } else say('no "original view" entry in the list');
}
if(what==='gap'){
  await load('gap20','&warm=60');const s0=Date.now();const at=async(sec,name)=>{await p.sleep(Math.max(0,s0+sec*1000-Date.now()));const f=await p.js(facts);say(name,J(f));await p.pic(`pics/gap20_${name}_${W}.png`);};
  await at(8,'before');await at(22,'gap7s');await at(33,'gap18s');await rowsOf([10,12,13,22,47,7]);await at(48,'after');
}
if(what==='pending'){
  await load('pending','&warm=60');let seen='';for(let i=0;i<160;i++){const h=await p.js(`(document.querySelector('#liveCard .lc-head')||{innerText:''}).innerText.replace(/\\s+/g,' ')`);
    if(/SIGNAL/i.test(h)&&!seen){seen='signal';await p.sleep(2500);say('signal',J(await p.js(facts)));await p.pic(`pics/pending_signal_${W}.png`);await rowsOf([15,20,30,31,35,36,37]);}
    if(seen==='signal'&&/HOLDING/i.test(h)){seen='held';await p.sleep(1500);say('held',J(await p.js(facts)));await p.pic(`pics/pending_bought_${W}.png`);await rowsOf([15,19,73]);break;}
    await p.sleep(500);}
  say('pending look ended, state',seen||'no signal seen');
}
if(what==='sale'){
  await load('sale','&warm=60');let seen='';await p.sleep(3000);say('held',J(await p.js(facts)));await p.pic(`pics/sale_held_${W}.png`);
  for(let i=0;i<200;i++){const h=await p.js(`(document.querySelector('#liveCard .lc-head')||{innerText:''}).innerText.replace(/\\s+/g,' ')`);
    if(/SOLD/i.test(h)){seen='sold';await p.sleep(2500);say('sold',J(await p.js(facts)));await p.pic(`pics/sale_sold_${W}.png`);await rowsOf([15,20,45,48,49,57,59,60,90]);
      await p.js(`(()=>{for(const id of ['fold-remarks','fold-trade'])document.getElementById(id).open=true;})()`);await p.sleep(1200);
      for(const id of ['fold-remarks','fold-trade']){const r=await p.js(`(()=>{const e=document.getElementById(${J(id)});const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height)];})()`);await strip(`sale_${id}_${W}`,r[0],Math.min(r[1],1900));}
      await rowsOf([49,68,73,90,152,153,154,155,157,160]);
      const m=await p.js(`(()=>{const s=document.querySelector('.sold-more summary, details.sold-more > summary');if(!s)return 'no .sold-more';s.click();return 'opened: '+s.innerText;})()`);await p.sleep(600);say(m);await rowsOf([90]);
      break;}
    await p.sleep(500);}
  say('sale look ended, state',seen||'no sale seen');
}
if(what==='closed'){
  await load('closed','&loop=0');await p.sleep(5000);say('closed',J(await p.js(facts)));await p.pic(`pics/closed_first_${W}.png`);
  await p.js(`(()=>{for(const id of ['fold-ind','fold-forecast'])document.getElementById(id).open=true;})()`);await p.sleep(1500);
  for(const id of ['fold-ind','fold-forecast']){const r=await p.js(`(()=>{const e=document.getElementById(${J(id)});const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height)];})()`);say(id,r);await strip(`closed_${id}_a_${W}`,r[0],Math.min(r[1],2850));}
  await rowsOf([20,170,171,172,173,174,175,177,179,180,181,182,183,184,185,195,196,201,202]);
  await p.js(`(()=>{for(const id of ['fold-ind','fold-forecast'])for(const d of document.getElementById(id).querySelectorAll('details'))d.open=true;})()`);await p.sleep(1500);
  for(const id of ['fold-ind','fold-forecast']){const r=await p.js(`(()=>{const e=document.getElementById(${J(id)});const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height)];})()`);say(id,'inner open',r);await strip(`closed_${id}_b_${W}`,r[0],Math.min(r[1],3800));}
  const r=await rowsOf([187,188,189,190,191,192,197,198,199,200,203,204]);
  console.log('   small',r.small.length,'lowc',r.lowc.length,'cut',r.cut.length,'long',r.long.filter(x=>x.depth<=1).map(x=>x.worst+'w: '+x.text.slice(0,110)).slice(0,12).join(' || '));
}
if(what==='lose'){
  await load('full_loss','&warm=60');let seen='';for(let i=0;i<680;i++){const h=await p.js(`(document.querySelector('#liveCard .lc-head')||{innerText:''}).innerText.replace(/\\s+/g,' ')`);
    if(/NEAR/i.test(h)&&seen!=='near'){seen='near';say('near',J(await p.js(facts)));await p.pic(`pics/lose_near_${W}.png`);await rowsOf([20,21,41,43,46]);}
    if(/SOLD/i.test(h)){say('sold',J(await p.js(facts)));await p.pic(`pics/lose_sold_${W}.png`);break;}
    await p.sleep(500);}
  say('lose look ended, state',seen||'NEAR never seen');
}
if(p.errors.length)console.log('page errors:',[...new Set(p.errors)].slice(0,8));
p.close();process.exit(0);
