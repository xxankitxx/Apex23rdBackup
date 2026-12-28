// One state for every panel, one helper that draws it (docs/194 section 2). Display only: no socket, storage or data.
//   PanelState.set(panel, 'old', {id:'<contract|fill|day>', at:<seconds of the last good reading>, max:180, why:'...'})
// Six states, three words at most, the time of the last reading instead of a running age. The reason is the tooltip.
// It never hides a panel. It returns true when the picture already on the panel may stay: same id, still inside `max`
// seconds since it was last live. On false the caller must blank it.
(() => {
  'use strict';
  const clock=t=>Number.isFinite(t)&&t>0&&t<1e11?' '+new Date((t+19800)*1000).toISOString().slice(11,19):'';
  const three=w=>typeof w==='string'?w.trim().split(/\s+/).slice(0,3).join(' ').toUpperCase():'';
  const LIST=Object.freeze({
    live:   {keep:true, word:()=>'LIVE'},
    waiting:{keep:false,word:o=>o.left>0?'WAITING '+Math.ceil(o.left)+' s':'WAITING'},   // first reading, or history filling
    old:    {keep:true, word:o=>'OLD'+clock(o.at)},                                       // last good picture, dated
    paused: {keep:true, word:o=>'PAUSED'+clock(o.at)},                                    // guard, feed or clock
    none:   {keep:false,word:o=>three(o.word)||'NOT NOW'},                                // "NO TRADE", "CASH CLOSED"
    failed: {keep:false,word:()=>'FAILED'},                                               // file, module or drawing broke
  });
  const put=(n,k,v)=>{if(n[k]!==v)n[k]=v;};
  const known=new WeakMap();
  function slot(panel,was){
    if(was.slot&&was.slot.isConnected!==false)return was.slot;
    const s=document.createElement('span'),head=panel.querySelector(':scope > summary, :scope > .sec-head');
    s.className='pstate';
    if(head)head.append(s);else panel.prepend(s);       // in the heading, so it cannot push the page
    return s;
  }
  function set(panel,state,o={}){
    if(!panel)return false;
    if(!Object.hasOwn(LIST,state))state='failed';
    const was=known.get(panel)||{},now=performance.now(),rule=LIST[state];
    const keep=state==='live'||rule.keep&&was.id!=null&&was.id===o.id&&now-was.seen<=1000*(o.max??180);
    const at=o.at??(keep?was.at:undefined),shown=state==='old'&&!keep?'waiting':state;
    const next={slot:slot(panel,was),id:keep?o.id??null:null,at:keep?at:undefined,seen:state==='live'?now:was.seen};
    known.set(panel,next);
    put(next.slot,'textContent',LIST[shown].word({...o,at}));
    put(next.slot,'title',String(o.why||''));
    if(panel.dataset.pstate!==shown)panel.dataset.pstate=shown;
    if(panel.hidden)panel.hidden=false;
    return keep;
  }
  window.PanelState=Object.freeze({set,list:Object.freeze(Object.keys(LIST))});
})();
