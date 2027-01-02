// Loaded only by the detached observer. No market connections, timers or account writes.
((root)=>{
  'use strict';
  const sources=['apex_edge','spot_orb45'];
  function waiting(s,settings){
    const minute=s.now.slice(11,16),until=s.conductor?.buys_until||s.voice?.buys_until||'14:45';
    if(s.conductor?.policy!=='pair'||s.pos||s.pos_pending||s.conductor.owner||
       minute<settings.entry||minute>=until||s.w0===s.now.slice(0,10)&&minute>=settings.zeroEnd)return null;
    const ready=s.feed==='LIVE'&&s.phase==='CTS'&&s.blackout?.on===false&&!s.conductor.inputs?.paused;
    const books=Array.isArray(s.voice?.books)?s.voice.books:[];
    // These are the books' published descriptions, not a reconstruction of their internals.
    return {kind:'pair_wait',minute,mode:s.voice?.mode||'unknown',books:sources.map(book=>{
      const b=books.find(z=>z?.book===book);
      return {book,state:ready?b?.state||'unknown':'paused',side:b?.side||null,
        points:Number.isFinite(b?.points)?b.points:null,why:String(b?.text||'').slice(0,190)};
    })};
  }
  function create(settings,day,build,tail,progress,partial,method){
    const policy='observations-253-v1';
    const gate=progress?.studyGate;
    const ready=!!(method&&gate?.method===method&&gate.policy===policy&&progress.day<day&&gate.proof<=progress.day&&
      gate.proof>='2027-01-04'&&gate.cash===settings.start&&gate.proof&&
      !progress.round?.review_pending);
    const entry=root.ApexEntry253.create(settings),exit=root.ApexExit253.create();
    const auctionAt=Date.parse(day+'T15:30:00+05:30')/1000;
    let auctionSeen=false,finalizedAt=0,firstAfterCloseGap=0,afterCloseGaps=0;
    let first=true,last=tail?.at||0,minute='',minutes=0,unknown=0,broken=0;
    const resumed=tail?exit.resume(tail.exitCarry):[];
    let latest=null;
    function step(s,f,terminal,sequenceBreak,heroes){
      const at=s.published_s,rows=[];
      if(at<=last)return {rows};
      const interrupted=!!(last&&(sequenceBreak||at-last>4.5));
      if(first){
        rows.push({kind:'start',policy,method,build,cash:settings.start,settings,trial:ready,
          proof:ready?gate.proof:null,partial:!!(partial||tail),close:s.fo_close||'15:45'},...resumed);
        first=false;
      }
      last=at;
      if(!terminal&&minute!==s.now.slice(11,16)){
        minute=s.now.slice(11,16);
        const wait=waiting(s,settings);
        if(wait){
          minutes++;
          if(wait.books.some(b=>b.state==='unknown'))unknown++;
          latest=wait;
          rows.push(wait);
        }
      }
      const a=entry.step(s,f,{terminal,sequenceBreak:interrupted,ready,heroes});
      const b=exit.step(s,f,terminal,interrupted,heroes);
      // Both observers always see the real interruption. Exempt a gap only
      // *after* a healthy auction handoff and final outcomes on the prior frame.
      // A gap into the auction, or while a sale is settling, still costs the day.
      if(a.auction&&at>=auctionAt&&s.now.slice(11,16)>='15:30')auctionSeen=true;
      if(s.phase==='CTS')auctionSeen=false;
      const done=auctionSeen&&!s.pos&&!s.pos_pending&&!a.x.waiting&&!b.x.active&&
        b.x.opened===b.x.matched+b.x.unchanged+b.x.unknown;
      if(!done&&finalizedAt){
        // If work reopens, the prior gaps no longer qualify for exemption.
        broken+=afterCloseGaps;
        finalizedAt=firstAfterCloseGap=afterCloseGaps=0;
      }
      if(interrupted){
        if(finalizedAt){afterCloseGaps++;firstAfterCloseGap||=at;}
        else broken++;
      }
      if(done)finalizedAt||=at;
      rows.push(...a.rows,...b.rows);
      const x={day,at,trial:ready,proof:ready?gate.proof:null,prior:ready?gate.enrolled:0,
        changed:!!(gate?.proof&&method!==gate.method),partial:!!(partial||tail),ended:terminal,
        entry:a.x,exit:b.x,minutes,unknown,broken,afterCloseGaps,latest};
      if(terminal){
        if(afterCloseGaps)Object.assign(x,{finalizedAt,firstAfterCloseGap});
        rows.push({kind:'finish',summary:x});
      }
      else if(rows.length)rows.at(-1).exitCarry=exit.checkpoint();
      return {rows,x};
    }
    return {step};
  }
  root.ApexStudies253=Object.freeze({create});
})(window);
