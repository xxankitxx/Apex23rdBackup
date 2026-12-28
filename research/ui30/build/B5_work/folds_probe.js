// Runs inside the page for SECS seconds: opens every parent of the five session folds and the folds themselves, then looks at
// each painted frame. A closed parent has no size, so nothing inside it could ever be seen to vanish: that is why they are opened.
new Promise(done=>{
  const ids=['Room','Zones','Breadth','Queue','Risk'].map(x=>'session'+x), $=id=>document.getElementById(id);
  const openAll=()=>{for(const id of [...ids,'sessionHealth']){let e=$(id);while(e){if(e.tagName==='DETAILS'&&!e.open)e.open=true;e=e.parentElement;}}};
  openAll();
  const t0=performance.now(),now=()=>+((performance.now()-t0)/1000).toFixed(2),log=[],was={},calls=[],writes={hidden:0,pstate:0};
  let frames=0,laid=0,prev=t0,longest=0,lastAt=null,packs=0,none=0;
  const kind=b=>{if(!b)return 'absent';const t=(b.innerText||'').trim();return !t?'empty':b.children.length===1&&b.children[0].tagName==='P'?'one line':'picture';};
  const look=()=>{
    const t=performance.now();longest=Math.max(longest,t-prev);prev=t;frames++;
    const host=$('sessionEvidence'),top=host?host.getBoundingClientRect().top:0;
    for(const id of ids){
      const e=$(id);if(!e){log.push([now(),id,'ABSENT']);continue;}
      const r=e.getBoundingClientRect(),seen=r.height>0&&r.width>0&&!e.hidden,b=e.lastElementChild;if(seen&&id==='sessionRoom')laid++;
      const v={seen,body:seen?kind(b):'-',tag:(e.querySelector('summary .pstate')?.textContent||'').replace(/ ?\d\d:\d\d:\d\d/,''),top:Math.round(r.top-top)},o=was[id];
      if(o){
        if(o.seen!==v.seen)log.push([now(),id,v.seen?'APPEARED':'VANISHED']);
        else if(seen){
          if(o.body!==v.body)log.push([now(),id,'BODY '+o.body+' -> '+v.body,(b?.innerText||'').slice(0,90)]);
          if(id==='sessionRoom'&&Math.abs(o.top-v.top)>2)log.push([now(),id,'MOVED',o.top+' -> '+v.top]);
        }
        if(o.tag!==v.tag)log.push([now(),id,'LABEL '+(o.tag||'none')+' -> '+(v.tag||'none')]);
      }
      was[id]=v;
    }
    if(t-t0<SECS*1000)requestAnimationFrame(look);else finish();
  };
  const mo=new MutationObserver(l=>{for(const m of l)writes[m.attributeName==='hidden'?'hidden':'pstate']++;});
  for(const id of ids)if($(id))mo.observe($(id),{attributes:true,attributeFilter:['hidden','data-pstate']});
  // Which publications came without a usable observer packet, and how old the packet was.
  const SP=window.SessionPanel,o={paint:SP.paint,clear:SP.clear};
  SP.paint=(s,f)=>{const a=f.pack?+(s.published_s-f.pack.at).toFixed(2):null;if(f.pack)packs++;else none++;calls.push([now(),'paint',a,s.atm,s.blackout?.gaps_today,!!s.pos?.mark_stale]);return o.paint(s,f);};
  SP.clear=(...a)=>{calls.push([now(),'clear',a[0]??null,String(a[1]??'').slice(0,70)]);return o.clear(...a);};
  const finish=()=>{mo.disconnect();SP.paint=o.paint;SP.clear=o.clear;
    const n={};for(const e of log){const k=e[2].split(' ')[0]==='LABEL'||e[2].split(' ')[0]==='BODY'?e[2]:e[2];n[e[1]]??={};n[e[1]][k]=(n[e[1]][k]||0)+1;}
    const ages=calls.filter(c=>c[1]==='paint'&&c[2]!=null).map(c=>c[2]).sort((a,b)=>a-b);
    done({secs:SECS,frames,laid_out_frames:laid,longest_frame_ms:Math.round(longest),writes,publications:packs+none,without_packet:none,
      over_2_2s:ages.filter(a=>a>2.2).length,over_4_5s:ages.filter(a=>a>4.5).length,oldest_s:ages.at(-1)??null,counts:n,log:log.slice(0,400),
      clears:calls.filter(c=>c[1]==='clear'),why:(window.__why||[]).filter(w=>w[0]*1000>=t0).reduce((m,w)=>{m[w[1]]=(m[w[1]]||0)+1;return m;},{}),whylog:(window.__why||[]).filter(w=>w[0]*1000>=t0).slice(0,130),fails:(window.__fail||[]).filter(w=>w[0]*1000>=t0),got:(window.__got||[]).filter(w=>w[0]*1000>=t0).length,missing:calls.filter(c=>c[1]==='paint'&&c[2]==null).slice(0,60)});};
  requestAnimationFrame(look);
})
