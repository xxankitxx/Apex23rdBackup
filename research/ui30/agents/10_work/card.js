// Mock-up only. The arithmetic is the page's own (insight-model.js callTotal): total = average of the readings that
// answered, x 100. Here each reading's share is x*100/n, so the shares add up to the total.
const $=i=>document.getElementById(i);
const R=[['evidence','Market evidence'],['forecast','Premium forecast'],['sidenow','Which side now'],['sidewatch','Side watch'],['premium','Premium held up'],['lab','Forecaster lean'],
  ['conditions','Market conditions',1],['books','Books on this side',1],['desks','Trade card desks',1]];   // 1 = asked only while a trade is held
const NAMES=['Pullback book','Opening-range book','Leader','Leader (plain exits)','Breakout book','Filler book'];
const V={flat:[.3,.42,.5,1,0,.5,0,0,0],wait:[.42,.55,.75,1,.5,.5,0,0,0],buy:[.4,.5,.75,1,.5,.5,.2,-.2,.33],pro:[.62,.7,1,1,.5,1,.6,.33,.33],
  split:[-.12,.2,.5,0,0,-.5,.2,-.33,.33],con:[-.45,-.5,-.75,-1,-.5,-.5,-.6,-.2,.33],end:[.2,.1,.25,0,.5,.5,.2,-.2,.33]};
const ENTRY=145.5,QTY=650,COST=150;
const S={
  flat:{n:'No trade',v:'flat',px:146.2,own:0,tag:'○ NOT BOUGHT',h:'--ink-2',msg:'Nothing is bought. This is the best candidate right now.'},
  wait:{n:'Waiting for fill',v:'wait',px:145.4,own:0,tag:'◷ BUYING · NOT FILLED',h:'--violet',msg:'Signal given. The order is waiting for its price.'},
  bought:{n:'Just bought',v:'buy',px:145.3,own:1,held:2,tag:'● JUST BOUGHT',h:'--refill',msg:'Filled at 145.50. The score now counts from here.'},
  pro:{n:'Held for',v:'pro',px:156.4,own:1,held:252,tag:'● HELD',h:'--refill',msg:'Trade open. Most readings back it.'},
  split:{n:'Held split',v:'split',px:149.1,own:1,held:468,tag:'● HELD',h:'--refill',msg:'Trade open. The readings disagree.'},
  con:{n:'Held against',v:'con',px:138.7,own:1,held:611,tag:'● HELD',h:'--refill',msg:'Trade open. Most readings are against it. That does not sell it.'},
  miss:{n:'One reading missing',v:'pro',px:153.8,own:1,held:702,miss:1,tag:'● HELD',h:'--refill',msg:'Trade open. One reading has gone quiet and is left out.'},
  old:{n:'Data 8 s old',v:'pro',px:154.6,own:1,held:760,age:8,tag:'● HELD',h:'--refill',msg:'Trade open. Waiting for new prices.'},
  lost:{n:'Feed lost 30 s',v:'pro',px:154.6,own:1,held:790,age:30,tag:'● HELD',h:'--refill',msg:'Prices have stopped. Every figure below is the last one received.'},
  sold:{n:'Sold',v:'end',px:159.1,own:2,held:844,done:1,tag:'✓ SOLD',h:'--ink',msg:'Trade finished. The next candidate shows here after two minutes.'},
  closed:{n:'Market closed',v:'end',px:159.1,own:2,held:844,done:2,tag:'■ MARKET CLOSED',h:'--ink-2',msg:'Opens Monday 28 Dec, 09:15. Showing the last trade of the day.'}
};
const ids=Object.keys(S);
let cur='flat',x=V.flat.slice(),px=146,hist=[],buyAt=null,held=0,age=0,clock=0,nameI=0,seed=7,auto=null,missFor=0;
const rnd=()=>{seed=(seed*16807)%2147483647;return seed/2147483647-.5};
const clamp=v=>Math.max(-1,Math.min(1,v)), sg=n=>(n>0?'+':n<0?'−':'')+Math.abs(n), rs=n=>(n>0?'+':n<0?'−':'')+'₹'+Math.abs(Math.round(n)).toLocaleString('en-IN');
const hms=t=>[t/3600|0,(t/60|0)%60,t%60|0].map(v=>String(v).padStart(2,'0')).join(':');
const dur=s=>s<60?s+' s':(s/60|0)+' min '+String(s%60).padStart(2,'0')+' s';
const used=(i,s)=>!(R[i][2]&&s.own===0)&&!(s.miss&&i===1);
function sums(v,s){                       // whole-number shares that add up exactly to the rounded total
  const on=R.map((_,i)=>i).filter(i=>used(i,s)),n=on.length,raw=on.map(i=>100*v[i]/n),total=Math.round(raw.reduce((a,b)=>a+b,0));
  const p=raw.map(Math.floor);let left=total-p.reduce((a,b)=>a+b,0);
  raw.map((r,k)=>[r-Math.floor(r),k]).sort((a,b)=>b[0]-a[0]).slice(0,left).forEach(q=>p[q[1]]++);
  const out=R.map(()=>null);on.forEach((i,k)=>out[i]=p[k]);return {total,out,n};
}
function show(id,keep){
  const s=S[id],prev=S[cur];cur=id;age=s.age||0;missFor=s.miss?40:0;
  if(!keep||(prev.own!==1&&s.own===1)){       // stepping by hand: draw the history a real trade would have
    if(!keep){x=V[s.v].slice();px=s.px;}
    held=s.held||0;const from=s.own?V.buy:V.flat,N=s.own?Math.max(2,held):300;hist=[];
    for(let k=0;k<=N;k+=Math.max(1,N/150|0)){const f=k/N,w=.12*Math.sin(k/19)+.07*Math.sin(k/7);hist.push(sums(from.map((a,i)=>clamp(a+(V[s.v][i]-a)*f+(k&&f<1?w*(1-f*.6):0))),s).total)}
    if(s.own)buyAt=hist[0];else buyAt=null;
    clock=s.done===2?55800:id==='flat'?34123:s.own===0?34130:34137+held;
  }
  draw();
}
function tick(){
  const s=S[cur];clock++;
  if(s.age){age++;if(s.own===1)held++;}
  else if(!s.done){
    if(s.own===1)held++;if(s.miss)missFor++;
    x=x.map((v,i)=>clamp(v+(V[s.v][i]-v)*.22+(i===3||i===4?0:rnd()*.16)));
    px+=(s.px-px)*.2+rnd()*.9;hist.push(sums(x,s).total);if(hist.length>400)hist.shift();
  }
  draw(true);
}
const P=(a,r)=>{const t=Math.PI*(1-(a+100)/200);return[220+r*Math.cos(t),212-r*Math.sin(t)]};
const arc=(a,b,r,w,c,extra='')=>{const[p,q]=P(a,r),[u,v]=P(b,r);return`<path d="M${p.toFixed(1)} ${q.toFixed(1)}A${r} ${r} 0 0 1 ${u.toFixed(1)} ${v.toFixed(1)}" fill="none" stroke="${c}" stroke-width="${w}" ${extra}/>`};
function draw(beat){
  const s=S[cur],{total,out,n}=sums(x,s),old=age>=3,lost=age>=15,k=total>=20?1:total<=-20?-1:0;
  const tone=k>0?'--up':k<0?'--down':'--beacon',c=$('card');
  c.style.setProperty('--t',`var(${tone})`);c.style.setProperty('--h',`var(${s.h})`);c.dataset.own=s.own;c.dataset.state=cur;c.dataset.lost=lost?1:0;
  $('tag').textContent=s.tag;$('msg').textContent=s.msg;
  const f=$('fresh');f.className='lt-fresh'+(old?' old':'');const at=hms(clock-age);
  f.innerHTML=s.done?`${s.done===2?'closed 15:30:00':'sold '+hms(34137+held)}`:lost?`FEED LOST ${age} s · figures from ${at}`:old?`${age} s OLD · figures from ${at}`:`<i></i>live · ${at}`;
  if(beat&&!old&&!s.done){f.classList.remove('beat');void f.offsetWidth;f.classList.add('beat')}
  // who, what, how much
  const book=NAMES[nameI];
  $('bookCap').textContent=s.own===0?(cur==='wait'?'Signal from':'Book'):s.own===2?'Bought and sold by':'Bought by';
  $('book').textContent=cur==='flat'?'No trade open':book;
  $('leg').textContent='25,500 PUT';$('exp').textContent=s.own===0?'not bought':'expires 29 Dec';
  const open=(px-ENTRY)*QTY-COST,m=s.own?open:0,pc=100*m/(ENTRY*QTY);
  c.style.setProperty('--p',s.own===0?'var(--ink)':m>=0?'var(--up)':'var(--down)');
  const ag=old?` <span class="agep">${age} s old</span>`:'';
  $('pnlCap').innerHTML=(s.own===2?'Result after charges':s.own?'Profit after charges':'Profit')+(s.own?ag:'');
  $('pnl').textContent=s.own?rs(m):'₹0';
  $('pct').textContent=s.own?`${m>=0?'▲ +':'▼ −'}${Math.abs(pc).toFixed(1)} %${s.own===2?(m>=0?' · won':' · lost'):''}`:'no money in this';
  const F=s.own===0?[['Price',px.toFixed(2)],['Quantity',QTY],['Cost',rs(px*QTY).replace('+','')]]:[['Bought at',ENTRY.toFixed(2)],[s.own===2?'Sold at':old?'Last price':'Price now',px.toFixed(2)],['Held',dur(held)]];
  F.forEach((q,i)=>{$('f'+(i+1)+'c').textContent=q[0];$('f'+(i+1)).textContent=q[1]});
  $('last').innerHTML=s.own===0?'Last trade: <b>Opening-range book</b>, 25,400 CALL, <b>−₹2,140</b>':`Bought ${hms(34137)}, quantity ${QTY}`;
  // the score
  $('scoreCap').innerHTML=(s.own===2?'Total score when sold':s.own===0?'Score of this option, not bought':'Total score for this trade')+ag;
  $('total').textContent=sg(total);
  const w=k>0?'MOSTLY FOR':k<0?'MOSTLY AGAINST':'SPLIT',g=k>0?'▲ ':k<0?'▼ ':'◆ ';
  $('word').textContent=g+((lost||s.done)?'WAS ':'')+w;
  const ang=total*.9,hollow=old||s.done;
  $('dial').setAttribute('aria-label',`Total score ${total}, ${w.toLowerCase()}`);
  const[bx,by]=buyAt==null?[0,0]:P(buyAt,196);
  const base=arc(-100,-21,196,7,'#b04a4a')+arc(-19,19,196,7,'#b98a2e')+arc(21,100,196,7,'#2a8f74')+arc(-100,100,174,30,'#12283a');
  const col=lost?'url(#hz)':`var(${tone})`,fill=total===0?'':total>0?arc(0,total,174,30,col):arc(total,0,174,30,col);
  const defs=`<defs><pattern id="hz" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#12283a"/><rect width="4" height="9" fill="var(${tone})"/></pattern></defs>`;
  const d=$('dial');if(!d.dataset.r){d.innerHTML='<g class="a"></g><g class="needle"><rect x="214.5" y="10" width="11" height="50" rx="4"/></g><g class="b"></g>';d.dataset.r=1}
  d.querySelector('.a').innerHTML=defs+base+fill+'<path d="M220 20V56" stroke="#e2edf3" stroke-width="2"/>';
  const nd=d.querySelector('.needle');nd.style.transform=`rotate(${ang}deg)`;nd.setAttribute('fill',hollow?'#0a1721':'#fff');nd.setAttribute('stroke',hollow?'#fff':'#0a1721');nd.setAttribute('stroke-width','2');
  d.querySelector('.b').innerHTML=`<g fill="#b9cdd8" font-size="15" font-family="Segoe UI" text-anchor="middle"><text x="40" y="233">−100</text><text x="400" y="233">+100</text></g>`+
    (buyAt==null?'':`<circle cx="${bx.toFixed(1)}" cy="${by.toFixed(1)}" r="7" fill="#0a1721" stroke="#6cb8ff" stroke-width="4"/>`);
  const df=buyAt==null?0:total-buyAt;
  $('chg').innerHTML=buyAt==null?'<small>Change since purchase starts when it is bought</small>':
    `${df>0?'▲ up '+df:df<0?'▼ down '+-df:'● no change'} <small>since the purchase, when it was</small> <span style="color:var(--refill)">○ ${sg(buyAt)}</span>`;
  spark(tone,hollow);
  $('x0').textContent=buyAt==null?'5 min ago':'bought '+hms(34137).slice(0,5);$('x1').textContent=s.done?'sold '+hms(34137+held).slice(0,5):old?'stopped '+at:'now';
  // the readings
  $('whyCap').textContent=`${n} of 9 readings counted`;$('whyMax').textContent=`up to ${Math.round(100/n)} points each`;
  const li=$('rows');if(!li.children.length)li.innerHTML=R.map(r=>`<li><span class="n">${r[1]}</span><span class="track"></span><span class="p"></span></li>`).join('');
  R.forEach((r,i)=>{
    const el=li.children[i],t=el.children[1],p=el.children[2],q=out[i],miss=s.miss&&i===1,v=x[i];
    el.style.setProperty('--c',q>0?'var(--up)':q<0?'var(--down)':'var(--ink-2)');
    p.className='p'+(q==null?' w':'');
    if(q==null&&!miss){t.className='track off';t.innerHTML='<span>asked once bought</span>';p.textContent='—';return}
    if(t.className!=='track'||!t.querySelector('u')){t.className='track';t.innerHTML='<u></u>'}
    const u=t.querySelector('u'),wd=Math.max(Math.abs(v)*50,0);u.className=(v<0?'neg':'')+(miss||lost?' was':'');u.style.width=wd+'%';u.style.left=(v<0?50-wd:50)+'%';
    if(miss)p.innerHTML=`<span class="age">${missFor} s old</span>`;else p.textContent=(q>0?'▲ ':q<0?'▼ ':'')+sg(q);
  });
  const a=out.reduce((z,q)=>z+(q>0?q:0),0),b=out.reduce((z,q)=>z+(q<0?q:0),0);
  $('sum').innerHTML=`<div><small>For</small><b style="color:var(${a?'--up':'--ink'})">${a?'+'+a:'0'}</b></div><i>and</i><div><small>Against</small><b style="color:var(${b?'--down':'--ink'})">${b?sg(b):'0'}</b></div><i>=</i><div class="t"><small>Total</small><b>${sg(total)}</b></div>`;
  document.querySelectorAll('#tabs button').forEach(e=>e.setAttribute('aria-pressed',e.dataset.i===cur));
}
function spark(tone,frozen){
  const e=$('spark'),W=e.clientWidth||400,H=e.clientHeight||62;e.setAttribute('viewBox',`0 0 ${W} ${H}`);
  const top=Math.max(60,...hist.map(Math.abs)),y=v=>H/2-v/top*(H/2-7),X=i=>8+(hist.length<2?0:i/(hist.length-1)*(W-34));
  const pts=hist.map((v,i)=>X(i).toFixed(1)+' '+y(v).toFixed(1)),L=hist.length-1;
  e.innerHTML=`<line x1="0" x2="${W-18}" y1="${H/2}" y2="${H/2}" stroke="#4a6b80" stroke-dasharray="3 4"/><text x="${W-3}" y="${H/2+5}" fill="#b9cdd8" font-size="13" text-anchor="end">0</text>`+
    `<path d="M${pts.join('L')}" fill="none" stroke="#e2edf3" stroke-width="2.2" stroke-linejoin="round"/>`+(buyAt==null?'':`<circle cx="${X(0)}" cy="${y(hist[0])}" r="4.5" fill="#0a1721" stroke="#6cb8ff" stroke-width="3"/>`)+
    `<circle cx="${X(L)}" cy="${y(hist[L])}" r="5" fill="${frozen?'#0a1721':`var(${tone})`}" stroke="${frozen?'#fff':'#0a1721'}" stroke-width="2"/>`;
}
$('tabs').innerHTML=ids.map((i,k)=>`<button type="button" data-i="${i}">${k+1}. ${S[i].n}</button>`).join('');
const stop=()=>{clearInterval(auto);auto=null;$('auto').setAttribute('aria-pressed','false');$('auto').textContent='▶ Automatic run';$('autoNote').textContent=''};
$('tabs').onclick=e=>{const i=e.target.dataset.i;if(i){stop();show(i)}};
$('auto').onclick=()=>{if(auto)return stop();show('flat');$('auto').setAttribute('aria-pressed','true');$('auto').textContent='■ Stop';$('autoNote').textContent='7 s a state';
  auto=setInterval(()=>{const k=(ids.indexOf(cur)+1)%ids.length;show(ids[k],k>0)},7000)};
$('name').onclick=()=>{nameI=(nameI+1)%NAMES.length;draw()};
let beat=null;window.freeze=()=>{clearInterval(beat)};window.thaw=()=>{clearInterval(beat);beat=setInterval(tick,1000)};
window.ltShow=show;window.ltName=i=>{nameI=i;draw()};window.ltTick=tick;window.ltAuto=()=>$('auto').click();
window.addEventListener('resize',()=>draw());thaw();show(S[location.hash.slice(1)]?location.hash.slice(1):'flat');
