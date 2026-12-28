// K3: runs in the page before its own scripts. It only listens and reads; it changes nothing the page shows.
(()=>{
  try{if(!sessionStorage.getItem('k3')){localStorage.clear();sessionStorage.clear();sessionStorage.setItem('k3','1');}}catch{}
  const K=window.__k3={log:[],files:{},last:{},n:0,gap:0},now=()=>window.Date.now(),F=window.fetch;
  const put=(...a)=>K.log.push(a);
  window.fetch=function(u,...a){
    const p=F.call(this,u,...a),m=/\/static\/live\/([a-z_]+?)_\d+\.json|\/api\/(evidence)/.exec(String(u?.url||u));
    if(!m)return p;
    const name=m[1]||m[2];
    return p.then(r=>{try{const c=r.clone();c.text().then(t=>{
      if(!r.ok){if(K.files[name]!==null){K.files[name]=null;put('F',now(),name,null);}return;}
      let j;try{j=JSON.parse(t);}catch{return;}
      if(name==='evidence'){const q=j.analysis?.queue,held=j.analysis?.observer?.held||null,six=x=>x&&{k:x.k,net:x.net,coverage:x.coverage,at:x.at,side:x.side,strike:x.strike};
        j={at:j.at,queue:q&&{k:q.k,qty:q.qty,held:q.held,exit:q.exit&&{verdict:q.exit.verdict,top:q.exit.top,sweep:q.exit.sweep,quoteAt:q.exit.quoteAt,depthAt:q.exit.depthAt},result:q.result},cost:j.analysis?.cost,held:six(held),rows:(j.analysis?.rows||[]).map(r=>({k:r.k,net:r.net,coverage:r.coverage,at:j.at})),keys:held&&Object.keys(held).join(' ')};}
      if(name==='nifty_breadth'){const d=j.anchors?.context?.depth,k=S?.pos?S.pos.strike+'|'+S.pos.rr:S?S.atm+'|CE':null;
        j={made:j.made,fresh:j.fresh,status:j.status,stocks:j.stocks,depth:d&&k?{[k]:d[k]}:null};}
      const x=JSON.stringify(j);if(K.files[name]!==x){K.files[name]=x;put('F',now(),name,j);}
    }).catch(()=>{});}catch{}return r;});
  };
  const T=s=>{const e=document.querySelector(s);return e?e.textContent.trim():null;};
  const V=s=>{const e=document.querySelector(s);if(!e)return null;const c=getComputedStyle(e);return c.visibility==='hidden'||c.display==='none'||!e.getClientRects().length?0:1;};
  const HEAD=['mode','spot','spotsub','vix','vixsub','clock','phase','clocksub','caplabel','cap','daypnl','feed','stale','laptopalert','tradeflash','tstats','oneRemark'];
  const CARD=['name','own','freshw','leg','lots','near','time','plus','minus','total','wtext','alt','count','note','mlabel','mtag','rs','ma','mb','mc','md','stop','target','receipt','proof','other','skhead'];
  const TRAIL=['since','back','ends','x0','x1','top','bot'];
  function printed(){
    const o={};
    for(const k of HEAD)o['h.'+k]=T('#'+k);
    for(const k of ['stale','laptopalert','tradeflash'])o['v.'+k]=V('#'+k);
    for(const k of CARD)o['c.'+k]=T('#liveCard .lc-'+k);
    for(const k of TRAIL)o['t.'+k]=T('#liveCard .sct-'+k);
    o['c.now']=T('#liveCard .lc-now b')??T('#liveCard .lc-now');
    o['c.sumv']=V('#liveCard .lc-sum');o['c.nearv']=V('#liveCard .lc-near');
    o['c.totalc']=document.querySelector('#liveCard .lc-total')?.className;o['c.rsc']=document.querySelector('#liveCard .lc-rs')?.className;o['c.wordc']=document.querySelector('#liveCard .lc-word')?.className;
    o['c.labels']=[...document.querySelectorAll('#liveCard .lc-l')].map(e=>e.textContent.trim()).join(' | ');
    o['c.waits']=[...document.querySelectorAll('#liveCard .lc-waits p')].map(e=>e.textContent.trim()).join(' | ');
    [...document.querySelectorAll('#liveTiles .lc-tiles li')].forEach((e,i)=>{o['n.'+i]=[e.querySelector('.lt-name')?.textContent,e.querySelector('b')?.textContent,e.querySelector('small')?.textContent,e.className].join(' | ');});
    [...document.querySelectorAll('#liveSmall .lc-small > div')].forEach((e,i)=>{o['s.'+i]=[e.querySelector('small')?.textContent,e.querySelector('b')?.textContent,e.querySelector('span')?.textContent].join(' | ');});
    o['tt']=[...document.querySelectorAll('#tt tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.replace(/\s+/g,' ').trim()).join(' | ')).join(' || ');
    o['lights']=[...document.querySelectorAll('#lights .lt, #lights .lt-cap')].map(e=>[...e.children].length?[...e.children].map(c=>c.textContent.trim()).join(' '):e.textContent.trim()).join(' | ');
    o['acct']=[...document.querySelectorAll('#liveAccounts .summitAccount')].map(e=>e.innerText.replace(/\s+/g,' ').trim()).join(' || ');
    o['accth']=T('#liveAccounts .summitLabel');
    return o;
  }
  const slim=v=>v&&{at:v.at,total:v.total,shown:v.shown,word:v.word,tone:v.tone,n:v.answered,of:v.possible,state:v.state,note:v.note,thin:v.thin,strike:v.strike,side:v.side,held:v.held,rows:v.rows.map(r=>[r.id,r.points,r.value,r.state,r.counted?1:0,r.ageMs,r.from]),sale:v.sale,cost:v.cost,levels:v.levels,stocks:v.stocks?.line,queue:v.queue?.line,avwap:v.avwap,other:v.other};
  let prev=performance.now();
  function sample(){
    const p=performance.now();K.gap=Math.max(K.gap,p-prev);const g=Math.round(p-prev);prev=p;
    try{
      if(typeof S==='undefined'||!S)return;
      const o=printed(),d={};for(const k in o)if(K.last[k]!==o[k]){K.last[k]=o[k];d[k]=o[k];}
      const t=window.ApexTrade?.view?.(),id=S.pos?.id;
      put('P',now(),d,S.published_s,{gap:g,tick:id!=null?last[id]??null:null,spot:last[idOf('NIFTY|SPOT')]??null,fut:last[idOf('NIFTY|FUT')]??null,
        t:t&&{status:t.status,now:t.now,netRs:t.netRs,netPct:t.netPct,best:t.best,bestRs:t.bestRs,stop:t.stop,stopKind:t.stopKind,target:t.target,floor:t.floor,near:t.near,heldS:t.heldS,leavesInS:t.leavesInS,state:t.state,ageMs:t.ageMs}});
      K.n++;
    }catch(e){put('E',now(),String(e&&e.stack||e).slice(0,300));}
  }
  addEventListener('DOMContentLoaded',()=>{
    const f=window.installState;
    if(typeof f==='function')window.installState=function(d,...a){const r=f.call(this,d,...a);try{put('S',now(),d?.published_s,typeof S!=='undefined'&&S===d?1:0);}catch{}return r;};
    else put('E',now(),'installState is not a global function');
    document.addEventListener('apex:view',e=>put('V',now(),slim(e.detail)));
    const v=window.__rig?.speed||1;setInterval(sample,1000/v);
  });
})();
