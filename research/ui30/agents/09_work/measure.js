(()=>{const vw=innerWidth,vh=innerHeight;
const lum=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
const parse=s=>{let m=s.match(/rgba?\(([^)]+)\)/);if(m){const p=m[1].split(/[ ,\/]+/).map(Number);return [p[0],p[1],p[2],p[3]??1]}
 m=s.match(/color\(srgb ([^)]+)\)/);if(m){const p=m[1].split(/[ \/]+/).map(Number);return [p[0]*255,p[1]*255,p[2]*255,p[3]??1]}return null};
const over=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3]));
const bgOf=e=>{const st=[];let op=1;for(let n=e;n;n=n.parentElement){const s=getComputedStyle(n);const c=parse(s.backgroundColor);
  // gradients: average colour stops, premultiplied
  if(s.backgroundImage!=='none'){const g=[...s.backgroundImage.matchAll(/rgba?\([^)]+\)|color\(srgb [^)]+\)/g)].map(m=>parse(m[0])).filter(Boolean);
   if(g.length){const a=g.reduce((x,y)=>x+y[3],0)/g.length;const w=g.reduce((x,y)=>x+y[3],0)||1;st.push([0,1,2].map(i=>g.reduce((x,y)=>x+y[i]*y[3],0)/w).concat(a));}}
  if(c&&c[3]>0){st.push(c);if(c[3]>=1)break;}}
 let b=[5,11,18];for(const c of st.reverse())b=over(c,b);return b};
const opac=e=>{let o=1;for(let n=e;n;n=n.parentElement)o*=+getComputedStyle(n).opacity;return o};
const sel=e=>{let p=[];for(let n=e;n&&n!==document.body&&p.length<4;n=n.parentElement){let s=n.id?'#'+n.id:n.tagName.toLowerCase()+[...n.classList].slice(0,2).map(c=>'.'+c).join('');p.unshift(s);if(n.id)break}return p.join('>')};
const vis=e=>e.checkVisibility?.({opacityProperty:true,visibilityProperty:true,contentVisibilityAuto:false})&&e.getClientRects().length;
const out={pw:0,pn:0,cut:[],small:[],dim:[],words:0,nums:0,overlap:[],doc:document.documentElement.scrollHeight,hscroll:document.documentElement.scrollWidth-vw};
const seen=new Set();const T=[];
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
const hdr=document.querySelector('header.bar').getBoundingClientRect();
while(w.nextNode()){const t=w.currentNode,tx=t.nodeValue.trim();if(!tx)continue;const e=t.parentElement;if(/SCRIPT|STYLE|OPTION/.test(e.tagName)||e.closest('.sr-only')||!vis(e))continue;
 const r=document.createRange();r.selectNodeContents(t);const b=r.getBoundingClientRect();if(!b.width)continue;
 const first=b.top>=0&&b.bottom<=vh;
 if(first){out.words+=tx.split(/\s+/).filter(x=>/[A-Za-z]/.test(x)).length;out.nums+=(tx.match(/[\d][\d,.]*/g)||[]).length}
 out.pw+=tx.split(/\s+/).filter(x=>/[A-Za-z]/.test(x)).length;out.pn+=(tx.match(/[\d][\d,.]*/g)||[]).length;
 const s=getComputedStyle(e),fs=parseFloat(s.fontSize);const k=sel(e);
 if(fs<12){const key='s'+k;if(!seen.has(key)){seen.add(key);out.small.push([k,+fs.toFixed(1),tx.slice(0,40),Math.round(b.top+scrollY)])}}
 const o=opac(e),bg=bgOf(e),c=parse(s.color);if(c){const fc=over([c[0],c[1],c[2],c[3]*o],bg);const a=lum(fc),d=lum(bg);const cr=(Math.max(a,d)+.05)/(Math.min(a,d)+.05);const big=fs>=24||fs>=18.66&&+s.fontWeight>=700;if(cr<(big?3:4.5)){const key='d'+k;if(!seen.has(key)){seen.add(key);out.dim.push([k,+cr.toFixed(2),+fs.toFixed(1),tx.slice(0,40),Math.round(b.top+scrollY)])}}}
 for(let n=e;n&&n!==document.body;n=n.parentElement){const q=getComputedStyle(n);const cl=/hidden|clip/.test(q.overflowX+q.overflowY);if(!cl)continue;const nb=n.getBoundingClientRect();
  const x=Math.max(b.right-nb.right,nb.left-b.left),y=Math.max(b.bottom-nb.bottom,nb.top-b.top);
  if((/hidden|clip/.test(q.overflowX)&&x>1.5)||(/hidden|clip/.test(q.overflowY)&&y>3)){const key='c'+k;if(!seen.has(key)){seen.add(key);out.cut.push([k,'by '+sel(n),q.textOverflow==='ellipsis'?'ellipsis':q.webkitLineClamp!=='none'?'clamp':'clip',Math.round(x),Math.round(y),tx.slice(0,70),Math.round(b.top+scrollY)])}break}}
 if(b.right>vw+1&&!e.closest('.tt-scroll'))out.cut.push([k,'viewport','off',Math.round(b.right-vw),0,tx.slice(0,60),Math.round(b.top+scrollY)]);
 T.push([b,k,tx.slice(0,30),e]);}
for(const e of document.querySelectorAll('main *, header *')){if(!vis(e)||e.childElementCount>3)continue;const q=getComputedStyle(e);if((q.textOverflow==='ellipsis'||q.webkitLineClamp!=='none')&&(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+3)&&e.textContent.trim()){const k=sel(e);if(!seen.has('c'+k)){seen.add('c'+k);out.cut.push([k,'self',q.textOverflow==='ellipsis'?'ellipsis':'clamp',e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight,e.textContent.trim().slice(0,70),Math.round(e.getBoundingClientRect().top+scrollY)])}}}
for(let i=0;i<T.length;i++)for(let j=i+1;j<Math.min(T.length,i+60);j++){const a=T[i][0],b=T[j][0];const x=Math.min(a.right,b.right)-Math.max(a.left,b.left),y=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);if(x>3&&y>5&&!T[i][3].closest('header')===!T[j][3].closest('header')&&!T[i][3].contains(T[j][3])&&!T[j][3].contains(T[i][3])&&out.overlap.length<25)out.overlap.push([T[i][1],T[i][2],T[j][1],T[j][2],Math.round(x),Math.round(y),Math.round(a.top+scrollY)])}
const pos=s=>{const e=document.querySelector(s);if(!e||!vis(e))return null;const b=e.getBoundingClientRect();return [Math.round(b.top+scrollY),Math.round(b.height),+parseFloat(getComputedStyle(e).fontSize).toFixed(1)]};
out.at={header:Math.round(hdr.height),badge:pos('#posCall .ins-call-badge'),total:pos('#posCall b'),contract:pos('.pb-id .k'),book:pos('.pb-book b'),rupees:pos('#pospnl'),stopcap:pos('#railcap'),stop:pos('#raill'),target:pos('#railr'),accounts:pos('#liveAccounts'),live:pos('#marketEvidence'),call:pos('#insCall'),heldcard:pos('#heldcard'),tcard:pos('#tcard'),agree:pos('#agree'),cmt:pos('#cmt'),trades:pos('#sessionTrades')};
out.secs=[...document.querySelectorAll('main > section, #liveAccounts, #liveProof, #peerBooks, #heldcard, #marketEvidence, #netForecast, .pb-size, .pb-greeks, .pb-clock, #hudratchetmap, .netDecision')].filter(e=>e.offsetHeight).map(e=>[e.id||e.className,Math.round(e.getBoundingClientRect().top+scrollY),e.offsetHeight,(e.innerText||'').split(/\s+/).length]);
out.head=document.getElementById('insHeadline').textContent;return JSON.stringify(out)})()
