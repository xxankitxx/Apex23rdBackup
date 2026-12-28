// Daily S/R records are based on the signed card value, independent of grade, selection
// and quantity. Keep one market orientation (+ = bullish) and mirror it for a put view.
(() => {
  'use strict';
  const V=1, IST=19800, START=9*3600+15*60, STOP=15*3600;
  const finite=Number.isFinite, positive=x=>finite(x)&&x>0;
  const fresh=x=>finite(x)&&x>=0&&x<=5;
  const date=/^\d{4}-\d\d-\d\d$/, stamp=/^\d{4}-\d\d-\d\d (?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$/;
  function validDay(d){
    const m=+d.slice(5,7),n=+d.slice(8),y=+d.slice(0,4);
    const leap=y%4===0&&(y%100!==0||y%400===0);
    return m>=1&&m<=12&&n>=1&&n<=(m===2?(leap?29:28):[4,6,9,11].includes(m)?30:31);
  }
  const inside=(t,start)=>finite(t)&&t>start+START&&t<start+STOP;
  const clock=t=>new Date(Math.floor(t*1000)+IST*1000).toISOString().slice(11,23);
  const validScore=r=>r&&finite(r.value)&&Math.abs(r.value)<=100&&positive(r.quality)&&r.quality<=1&&
    finite(r.points)&&Math.abs(r.points-15*r.quality*r.value/100)<1e-8;
  function session(s) {
    if(typeof s?.now!=='string'||!stamp.test(s.now)||!positive(s.published_s)||
       typeof s.mode!=='string'||!s.mode||typeof s.w0!=='string'||!date.test(s.w0))return null;
    const day=s.now.slice(0,10),start=Date.parse(day+'T00:00:00+05:30')/1000,t=s.published_s;
    if(!finite(start)||!validDay(day)||!validDay(s.w0)||s.w0<day||t<start||t>=start+86400||
       Math.abs(t-start-(+s.now.slice(11,13)*3600 + +s.now.slice(14,16)*60 + +s.now.slice(17)))>2)return null;
    return {day,mode:s.mode,expiry:s.w0,start,t};
  }
  const same=(x,y)=>x&&x.day===y.day&&x.mode===y.mode&&x.expiry===y.expiry;
  const point=(at,value,quality,points,spot,fut)=>Object.freeze({at,clock:clock(at),value,quality,points,spot,fut});
  function sample(s,r,sign,t,start) {
    const spot=positive(s.spot)&&fresh(s.spot_range?.age)&&t-s.spot_range.age>=start+START?s.spot:null;
    const ft=s.fut_trade_stamp_s;
    // Store actual last trade only. The future midpoint and a later price are not substitutes.
    const fut=positive(s.fut_ltp)&&fresh(s.fut_age)&&fresh(s.fut_trade_age_s)&&
      t-s.fut_trade_age_s>=start+START&&(ft===undefined||finite(ft)&&ft>=start+START&&fresh(t-ft))?s.fut_ltp:null;
    return point(t,sign*r.value||0,r.quality,sign*r.points||0,spot,fut);
  }
  function readPoint(r,x,start) {
    if(!validScore(r)||!inside(r.at,start)||r.at<x.first||r.at>x.last||r.clock!==clock(r.at)||
       !(r.spot===null||positive(r.spot))||!(r.fut===null||positive(r.fut)))return null;
    return point(r.at,r.value,r.quality,r.points,r.spot,r.fut);
  }
  const pack=(k,first,last,n,high,low)=>Object.freeze({
    v:V,day:k.day,mode:k.mode,expiry:k.expiry,first,last,n,high,low
  });
  const conflict=(a,b)=>a.at===b.at&&(a.value!==b.value||a.points!==b.points||a.quality!==b.quality||
    a.spot!==b.spot||a.fut!==b.fut);
  function create() {
    let saved=null, key=null, watermark=0;
    function reset(){saved=key=null;watermark=0;}
    function restore(x,s) {
      const k=session(s);
      if(!k||x?.v!==V||x.side!==undefined||!same(x,k)||!inside(x.first,k.start)||!inside(x.last,k.start)||
         x.last>k.t||x.first>x.last||!Number.isSafeInteger(x.n)||x.n<1||(x.first===x.last)!==(x.n===1)||
         (key&&!same(key,k)&&k.t<watermark))return false;
      const high=readPoint(x.high,x,k.start),low=readPoint(x.low,x,k.start);
      if(!high||!low||high.value<low.value||new Set([x.first,x.last,high.at,low.at]).size>x.n||
         (high.value===low.value?(high.at!==x.first||low.at!==x.first||high.spot!==low.spot||
          high.fut!==low.fut||high.quality!==low.quality||high.points!==low.points):high.at===low.at))return false;
      // Never roll back an existing tracker or lose a previously seen high/low.
      if(same(saved,k)&&(saved.last>x.last||saved.first<x.first||saved.high.value>high.value||
         saved.low.value<low.value||saved.n>x.n||conflict(saved.high,high)||conflict(saved.low,low)||
         conflict(saved.high,low)||conflict(saved.low,high)||
         saved.high.value===high.value&&saved.high.at<high.at||
         saved.low.value===low.value&&saved.low.at<low.at))return false;
      saved=pack(k,x.first,x.last,x.n,high,low);
      // A tab opened after 15:00 must stay frozen even if its first snapshot ended earlier.
      watermark=same(key,k)?Math.max(watermark,k.t):k.t;
      key=k;
      return true;
    }
    function observe(s,a) {
      const k=session(s);
      if(!k)return null;
      const {t,start}=k;
      if(t<watermark)return same(key,k)?saved:null;
      if(!same(key,k)){saved=null;key=k;}
      watermark=t;
      if(!inside(t,start)||t===saved?.last||a?.at!==t||!['CE','PE'].includes(a.side)||
         s.phase==='PRE'||s.phase==='CLOSED'||s.feed==='DONE'||s.blackout?.on||s.conductor?.inputs?.paused||
         s.pos?.adjustment||s.pos?.unresolved||s.pos?.stale||
         k.mode==='live'&&(s.feed!=='LIVE'||!finite(s.health?.lag_s)||Math.abs(s.health.lag_s)>5))return saved;
      const r=a.rows?.[4];
      if(!validScore(r)||r.id!=='structure'||r.budget!==15)return saved;
      const sign=a.side==='PE'?-1:1,value=sign*r.value;
      const up=!saved||value>saved.high.value,down=!saved||value<saved.low.value;
      // Strict comparisons retain the first time and its own prices, including a missing price.
      const mark=up||down?sample(s,r,sign,t,start):null;
      saved=pack(k,saved?.first??t,t,(saved?.n??0)+1,up?mark:saved.high,down?mark:saved.low);
      return saved;
    }
    return {observe,restore,reset,snapshot:()=>saved};
  }
  const flip=r=>point(r.at,-r.value||0,r.quality,-r.points||0,r.spot,r.fut);
  function view(x,side='CE'){
    if(!x||!['CE','PE'].includes(side))return null;
    return side==='CE'?x:Object.freeze({...x,side,high:flip(x.low),low:flip(x.high)});
  }
  window.ApexExtremes=Object.freeze({create,view});
})();
