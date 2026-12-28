// Looks at every painted frame for SECS seconds. OPEN=1: every fold that holds one of these panels is opened first.
new Promise(done=>{
  const five=['Room','Zones','Breadth','Queue','Risk'].map(x=>'session'+x), $=id=>document.getElementById(id);
  const ids=[...five,'sessionHealth','sessionNotes','sessionEvidence','sessionPulse','sessionWatch','voicecard','tcard','agree','heldcard','swatch','phold','indc','indb','mmap','shadow','cmt','lights','oneRemark'].filter($);
  const absent=['sessionRoom','sessionZones','sessionBreadth','sessionQueue','sessionRisk'].filter(id=>!$(id));
  if(OPEN)for(const id of ids){let e=$(id);while(e){if(e.tagName==='DETAILS'&&!e.open)e.open=true;e=e.parentElement;}}
  let first=null,t0=performance.now();const log=[],was={};const now=()=>+((performance.now()-t0)/1000).toFixed(2);let frames=0,laid=0,prev=t0,longest=0,hiddenWrites=0;
  const word=e=>(e.querySelector(':scope > .pstate, :scope > summary > .pstate, :scope > .sec-head > .pstate')?.textContent||'').replace(/ ?\d\d:\d\d:\d\d/,'');
  const visible=e=>!e.hidden&&getComputedStyle(e).display!=='none'&&(!OPEN||e.getBoundingClientRect().height>0);
  const look=()=>{
    const t=performance.now();longest=Math.max(longest,t-prev);prev=t;frames++;const top=$('sessionEvidence')?.getBoundingClientRect().top??0;
    if($('sessionRoom')?.getBoundingClientRect().height>0)laid++;
    for(const id of ids){
      const e=$(id);if(!e){if(was[id]!==null)log.push([now(),id,'REMOVED']);was[id]=null;continue;}
      const b=five.includes(id)||id==='sessionHealth'?e.lastElementChild:e,x=(b?.textContent||'').trim(),v={seen:visible(e),full:x.length>0,line:five.includes(id)&&b?.children.length===1&&b.children[0].tagName==='P',tag:word(e),grey:+getComputedStyle(e).opacity<1||getComputedStyle(e).filter!=='none',top:five.includes(id)&&OPEN?Math.round(e.getBoundingClientRect().top-top):0},o=was[id];
      if(o){
        if(o.seen!==v.seen)log.push([now(),id,v.seen?'APPEARED':'VANISHED']);
        if(o.full!==v.full)log.push([now(),id,v.full?'FILLED':'EMPTIED',x.slice(0,60)]);
        if(o.line!==v.line)log.push([now(),id,v.line?'BLANKED to one line':'DRAWN',x.slice(0,70)]);
        if(o.grey!==v.grey)log.push([now(),id,v.grey?'GREYED':'UNGREYED']);
        if(o.tag!==v.tag)log.push([now(),id,'LABEL '+(o.tag||'none')+' -> '+(v.tag||'none')]);
        if(id==='sessionRoom'&&Math.abs(o.top-v.top)>1)log.push([now(),id,'PUSHED',o.top+' -> '+v.top]);
      }
      was[id]=v;
    }
    if(t-t0<SECS*1000)requestAnimationFrame(look);else finish();
  };
  const mo=new MutationObserver(l=>{hiddenWrites+=l.length;});for(const id of ids)mo.observe($(id),{attributes:true,attributeFilter:['hidden']});
  const SP=window.SessionPanel,paint=SP.paint,clear=SP.clear;let pubs=0,none=0,lastPack=performance.now(),gap=0,oldest=0,over=0,clears=[];
  SP.paint=(s,f)=>{pubs++;if(f.pack){const a=s.published_s-f.pack.at;oldest=Math.max(oldest,a);if(a>2.2)over++;gap=Math.max(gap,performance.now()-lastPack);lastPack=performance.now();}else none++;return paint(s,f);};
  SP.clear=(...a)=>{clears.push([now(),a[0]??null,String(a[1]??'').slice(0,60)]);return clear(...a);};
  const finish=()=>{mo.disconnect();SP.paint=paint;SP.clear=clear;gap=Math.max(gap,performance.now()-lastPack);
    const n={};for(const e of log){const k=e[1]+' · '+e[2];n[k]=(n[k]||0)+1;}
    const on=log.filter(e=>five.includes(e[1])&&/APPEARED|VANISHED|EMPTIED|FILLED|BLANKED|DRAWN|REMOVED|GREYED/.test(e[2])).length;
    done({open:OPEN,secs:SECS,settled_after_s:first,frames,frames_with_the_five_laid_out:laid,longest_frame_ms:Math.round(longest),absent,five_on_off_events:on,hidden_attribute_writes:hiddenWrites,publications:pubs,without_snapshot:none,longest_wait_s:+(gap/1000).toFixed(1),oldest_snapshot_s:+oldest.toFixed(1),over_2_2s:over,clears:clears.slice(0,6),refused:(window.__inv||[]).filter(x=>x[0]*1000>=t0),counts:n,log:log.slice(0,160)});};
  // The watch starts when the page has settled: the first snapshot drawn (at most 45 s; the wait is reported).
  const opened=performance.now(),settled=()=>{const b=$('sessionRoom')?.lastElementChild;return !b||!OPEN||b.children.length>1;};
  const begin=()=>{if(!settled()&&performance.now()-opened<45000)return setTimeout(begin,200);first=+((performance.now()-opened)/1000).toFixed(1);t0=prev=performance.now();lastPack=t0;pubs=none=0;gap=oldest=over=0;hiddenWrites=0;clears.length=0;window.__probeOn=true;requestAnimationFrame(look);};
  setTimeout(begin,1500);
})
