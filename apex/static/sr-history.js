// Daily ranks of observed signed Nifty S/R scores, shared by the browser
// and the independent session observer. This module does no I/O or scoring.
(() => {
  'use strict';
  // FLOOR: a reading built on under a fifth of the evidence is not ranked. On 28 Dec all ten ranks were such
  // readings, taken within 80 seconds of an observer start (coverage 1 to 19 %).
  const VERSION=3, LIMIT=5, FLOOR=.2, IST=19800, OPEN=9*3600+15*60, CASH=15*3600+30*60, END=CASH+900;
  const STOP=15*3600, EMPTY=Object.freeze([]);
  const finite=Number.isFinite, positive=x=>finite(x)&&x>0, fresh=x=>finite(x)&&x>=0&&x<=5;
  const date=/^\d{4}-\d\d-\d\d$/, wall=/^\d{4}-\d\d-\d\d (?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$/;
  const clock=t=>new Date(Math.floor(t*1000)+IST*1000).toISOString().slice(11,23);
  const inside=(t,start)=>finite(t)&&t>start+OPEN&&t<start+END;
  const same=(x,k)=>x&&x.day===k.day&&x.mode===k.mode&&x.expiry===k.expiry;
  function dayStart(d) {
    if(typeof d!=='string'||!date.test(d))return NaN;
    const utc=Date.parse(d+'T00:00:00Z');
    return finite(utc)&&new Date(utc).toISOString().slice(0,10)===d?utc/1000-IST:NaN;
  }
  function session(s,prev) {
    if(typeof s?.now!=='string'||!wall.test(s.now)||!positive(s.published_s)||
       typeof s.mode!=='string'||!s.mode||typeof s.w0!=='string')return null;
    const day=s.now.slice(0,10), t=s.published_s;
    const k=prev&&prev.day===day&&prev.mode===s.mode&&prev.expiry===s.w0?prev:
      {day,mode:s.mode,expiry:s.w0,start:dayStart(day)};
    if(k!==prev&&(!finite(k.start)||!finite(dayStart(s.w0))||s.w0<day))return null;
    const hour=+s.now.slice(11,13)*3600 + +s.now.slice(14,16)*60 + +s.now.slice(17);
    return t>=k.start&&t<k.start+86400&&Math.abs(t-k.start-hour)<=2?k:null;
  }
  // Extra minutes are allowed only on explicit engine evidence. Expiring
  // contracts finish with cash and the spot cannot be carried into the auction.
  const extended=s=>s.fo_close==='15:45' && s.w0>s.now.slice(0,10) &&
    (s.phase==='CAS-ENTRY'||s.phase==='CAS-MATCH') && s.now.slice(11)>='15:30:00' &&
    s.now.slice(11)<'15:45:00';
  function eligible(s,start) {
    // The engine's session clock and the publication must both be inside the same session.
    // A small clock skew is tolerable, but not across the market boundaries.
    const h=s.now.slice(11);
    const extra=extended(s);
    if((s.published_s>=start+CASH)!==extra || h<'09:15:00'||h>='15:30:00'&&!extra||
       s.phase!=null&&s.phase!=='CTS'&&!extra||s.blackout?.on||s.conductor?.inputs?.paused||
       s.pos?.adjustment||s.pos?.unresolved||s.pos?.stale||s.feed==='DONE')return false;
    if(s.mode!=='live')return true;
    const lag=s.health?.lag_s, gw=s.gateway_time_s;
    if(s.phase!=='CTS'&&!extra||s.feed!=='LIVE'||!finite(lag)||Math.abs(lag)>5)return false;
    if(gw!==undefined&&(!finite(gw)||gw-s.published_s>4.5||gw-s.published_s<-.25))return false;
    for(const age of [s.engine_age_ms,s.feed_age_ms])
      if(age!==undefined&&(!finite(age)||age<0||age>4500))return false;
    return true;
  }
  const validScore=r=>r&&finite(r.value)&&Math.abs(r.value)<=100&&positive(r.quality)&&
    r.quality<=1&&finite(r.points)&&Math.abs(r.points-15*r.quality*r.value/100)<1e-8;
  const validZone=z=>z&&positive(z.level)&&Number.isInteger(z.strength)&&z.strength>=0&&z.strength<=100&&
    (z.count===undefined||Number.isSafeInteger(z.count)&&z.count>0)&&z.tested!==false;
  const zone=z=>validZone(z)?Object.freeze({level:z.level,strength:z.strength}):null;
  // Match the score the user sees. Equal display values keep their first
  // observation, including a missing spot or futures price at that time.
  const displayed=p=>Number(p.value.toFixed(2));
  const weighted=p=>Number(p.points.toFixed(2));
  const rankedTime=(t,start)=>inside(t,start)&&t<start+STOP;
  const point=(at,value,quality,points,spot,fut,support,resistance)=>Object.freeze({
    at,clock:clock(at),value,quality,points,spot,fut,support:zone(support),resistance:zone(resistance)
  });
  function sample(s,r,sign,start,support,resistance) {
    const t=s.published_s, ft=s.fut_trade_stamp_s, opened=start+OPEN;
    const spot=t<start+CASH&&positive(s.spot)&&fresh(s.spot_range?.age)&&t-s.spot_range.age>=opened?s.spot:null;
    // The model can still have a valid options-only score. Leave missing
    // prices blank rather than borrowing a midpoint, chart price or later tick.
    const fut=positive(s.fut_ltp)&&fresh(s.fut_age)&&fresh(s.fut_trade_age_s)&&
      t-s.fut_trade_age_s>=opened&&(ft===undefined||finite(ft)&&ft>=opened&&fresh(t-ft))?s.fut_ltp:null;
    return point(t,sign*r.value||0,r.quality,sign*r.points||0,spot,fut,support,resistance);
  }
  function validPoint(p,start) {
    return validScore(p)&&inside(p.at,start)&&p.clock===clock(p.at)&&p.side===undefined&&
      (p.spot===null||positive(p.spot))&&(p.fut===null||positive(p.fut))&&
      (p.support===null||validZone(p.support))&&(p.resistance===null||validZone(p.resistance))&&
      (!p.support||!p.resistance||p.support.level<=p.resistance.level);
  }
  const sameMark=(x,y)=>x===y||!!(x&&y&&x.level===y.level&&x.strength===y.strength);
  const samePoint=(a,b)=>a.at===b.at&&a.value===b.value&&a.quality===b.quality&&a.points===b.points&&
    a.spot===b.spot&&a.fut===b.fut&&sameMark(a.support,b.support)&&sameMark(a.resistance,b.resistance);
  const pack=(k,current,support,resistance,supportPoints,resistancePoints)=>Object.freeze({
    v:VERSION,day:k.day,mode:k.mode,expiry:k.expiry,last:current.at,quality:current.quality,
    rows:Object.freeze([current]),support,resistance,supportPoints,resistancePoints
  });
  function insert(list,p,rank,sign,measure=displayed) {
    // Both lists are ordered strongest first. sign=-1 makes -30 outrank -10.
    let i=0;
    for(;i<list.length;i++){
      const prior=sign*measure(list[i]);
      if(prior===rank)return list;
      if(prior<rank)break;
    }
    if(i===LIMIT)return list;
    const next=list.slice(0,i);
    next.push(p,...list.slice(i,LIMIT-1));
    return Object.freeze(next);
  }
  const copyPoint=p=>point(p.at,p.value,p.quality,p.points,p.spot,p.fut,p.support,p.resistance);
  function readRanks(x,key,sign,start,old,points,current,measure=displayed) {
    const list=x[key];
    if(!Array.isArray(list)||list.length>LIMIT)return null;
    let weakest=Infinity;
    const rows=[];
    for(const p of list){
      if(!validPoint(p,start)||p.quality<FLOOR||!rankedTime(p.at,start)||p.at>x.last)return null;
      const rank=sign*measure(p);
      if(!(rank>0&&rank<weakest))return null;
      weakest=rank;
      const seen=points.get(p.at);
      if(seen&&!samePoint(p,seen))return null;
      // A score that missed an earlier top five cannot enter later.
      if(old&&p.at<=old.last&&!old[key].some(q=>samePoint(q,p)))return null;
      const row=seen||copyPoint(p);
      if(!seen)points.set(p.at,row);
      rows.push(row);
    }
    // The original first observation must survive unless five strictly
    // stronger scores have displaced it. Time order is irrelevant to rank.
    if(old&&old[key].some(p=>!rows.some(q=>samePoint(p,q))&&
       (rows.length<LIMIT||sign*measure(p)>=weakest)))return null;
    if(rankedTime(current.at,start)&&current.quality>=FLOOR){
      const rank=sign*measure(current);
      if(rank>0&&(rows.length<LIMIT||rank>=weakest)&&!rows.some(p=>sign*measure(p)===rank))return null;
    }
    return Object.freeze(rows);
  }
  function create() {
    let scope=null, saved=null, watermark=0;
    function reset(){scope=saved=null;watermark=0;}
    function observe(s,a) {
      const k=session(s,scope);
      if(!k)return null;
      const t=s.published_s;
      if(t<watermark||t===watermark&&k!==scope)return k===scope?saved:null;
      if(k!==scope){scope=k;saved=null;}
      watermark=t;
      if(!inside(t,k.start)||t===saved?.last||a?.at!==t||
         (a.side!=='CE'&&a.side!=='PE')||!eligible(s,k.start))return saved;
      const r=a.rows?.[4];
      if(!validScore(r)||r.id!=='structure'||r.budget!==15)return saved;
      // Futures zones are already in Nifty orientation. Never swap support
      // and resistance on a PUT or substitute untested up/down candidates.
      const d=r.reactions?.FUT, sign=a.side==='PE'?-1:1;
      const sup=validZone(d?.support)?d.support:null, res=validZone(d?.resistance)?d.resistance:null;
      if(sup&&res&&sup.level>res.level)return saved;
      const current=sample(s,r,sign,k.start,sup,res);
      let support=saved?.support||EMPTY, resistance=saved?.resistance||EMPTY;
      // Independent rankings, not a re-sort of the five raw winners. Preserve
      // the raw lists for the existing paper book. The score with less coverage
      // can win the raw list and still rank lower by contribution.
      let supportPoints=saved?.supportPoints||EMPTY, resistancePoints=saved?.resistancePoints||EMPTY;
      // Daily ranks close at 15:00 just like the separate extrema tracker.
      // The header may continue to receive verified readings after that.
      if(rankedTime(t,k.start)&&current.quality>=FLOOR){
        const score=displayed(current);
        if(score>0)support=insert(support,current,score,1);
        if(score<0)resistance=insert(resistance,current,-score,-1);
        const pts=weighted(current);
        if(pts>0)supportPoints=insert(supportPoints,current,pts,1,weighted);
        if(pts<0)resistancePoints=insert(resistancePoints,current,-pts,-1,weighted);
      }
      saved=pack(k,current,support,resistance,supportPoints,resistancePoints);
      return saved;
    }
    function restore(x,s) {
      const k=session(s,scope);
      if(!k||s.published_s<watermark||s.published_s===watermark&&k!==scope||
         x?.v!==VERSION||x.side!==undefined||!same(x,k)||
         !inside(x.last,k.start)||x.last>=k.start+CASH&&(s.fo_close!=='15:45'||s.w0<=k.day)||
         x.last>s.published_s||!Array.isArray(x.rows)||x.rows.length!==1)return false;
      const old=k===scope?saved:null, p=x.rows[0];
      if(!validPoint(p,k.start)||p.at!==x.last||p.quality!==x.quality||
         p.at>=k.start+CASH&&p.spot!==null||old&&(x.last<old.last||
         x.last===old.last&&!samePoint(p,old.rows[0])))return false;
      const current=copyPoint(p), points=new Map([[p.at,current]]);
      const support=readRanks(x,'support',1,k.start,old,points,current);
      const resistance=readRanks(x,'resistance',-1,k.start,old,points,current);
      if(!support||!resistance)return false;
      // Old raw-only snapshots cannot reconstruct the other winners. Never
      // infer them from the raw five or discard a newer points history.
      const legacy=k.day<'2026-12-29' && x.supportPoints===undefined && x.resistancePoints===undefined &&
        !old?.supportPoints.length && !old?.resistancePoints.length;
      const supportPoints=legacy?EMPTY:readRanks(x,'supportPoints',1,k.start,old,points,current,weighted);
      const resistancePoints=legacy?EMPTY:readRanks(x,'resistancePoints',-1,k.start,old,points,current,weighted);
      if(!supportPoints||!resistancePoints)return false;
      scope=k; watermark=s.published_s;
      saved=pack(k,current,support,resistance,supportPoints,resistancePoints);
      return true;
    }
    // Count only fresh readings that could enter either ranking, including ties.
    const rankableAt=t=>saved?.last===t&&saved.quality>=FLOOR&&rankedTime(t,scope.start);
    return Object.freeze({observe,restore,snapshot:()=>saved,rankableAt,reset});
  }
  window.ApexSRHistory=Object.freeze({create,extended});
})();
