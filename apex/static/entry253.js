// Doc 251 §6 / 252. One prospective, paired 60-second question in the detached
// observer. Independent all-in probes deliberately have NO combined account.
// Their results never alter which observations or controls get selected.
((root)=>{
  'use strict';
  const {createHash}=require('node:crypto');
  const num=Number.isFinite, positive=x=>num(x)&&x>0, count=x=>Number.isSafeInteger(x)&&x>=0;
  const units=x=>count(x)&&x>0, fresh=(x,max=3)=>num(x)&&x>=0&&x<=max;
  const money=x=>Math.round((x+Number.EPSILON)*100)/100;
  const clock=x=>typeof x==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(x);
  const directions=['CE','PE'];
  const sideOf=rr=>rr==='CE'?1:-1;
  function eligible(s,settings){
    if(s.champion!=='conductor'||s.conductor?.policy!=='pair'||s.conductor.fault)return 'pairUnavailable';
    if(s.pos||s.pos_pending||s.conductor.owner||s.conductor.src)return 'pairPriority';
    const hh=s.now.slice(11,16), until=[s.conductor.buys_until,s.voice?.buys_until].find(clock)||'14:45';
    if(!clock(hh)||!clock(settings.entry)||hh<settings.entry||hh>=until||
       (s.w0===s.now.slice(0,10)&&(!clock(settings.zeroEnd)||hh>=settings.zeroEnd)))return 'hours';
    return null;
  }
  function freshFuture(s,t){
    const p=s.fut_trade_stamp_s;
    return positive(s.fut_ltp)&&positive(p)&&fresh(t-p)&&fresh(s.fut_trade_age_s)&&
      fresh(s.fut_age)&&Math.abs(t-p-s.fut_trade_age_s)<=.00051;
  }

  // weather.breadth uses the 5-minute change over positive Nifty weights.
  // Tiles are a 15-second move and cannot substitute for this calculation.
  // Only use already received, dated dashboard equity samples.
  function basket(s){
    if(!Array.isArray(s.eq))return null;
    const v=new Map(),ids=new Set();
    for(const e of s.eq){
      if(!positive(e?.wn))continue;
      if(!e.sym||typeof e.sym!=='string'||v.has(e.sym)||!count(e.id)||ids.has(e.id)||
          !fresh(e.age_s,5)||!positive(e.ltp))return null;
      ids.add(e.id);
      v.set(e.sym,[e.id,e.wn,e.ltp]);
    }
    return v.size===14?v:null;
  }
  function breadth(s,ring,rr){
    const t=s.published_s;
    let prior;
    for(let j=Math.floor(t-300);j>=Math.floor(t-305);j--){
      const a=ring[j%ring.length];
      if(a&&a.at<=t-300&&a.at>=t-305){prior=a;break;}
    }
    if(!prior?.prices)return null;
    const now=basket(s);
    if(!now)return null;
    let total=0,withSide=0;
    const components=[];
    for(const [sym,[id,w,px]] of now){
      const p=prior.prices.get(sym);
      if(!p||p[0]!==id||p[1]!==w)return null;
      total+=w;
      if(sideOf(rr)*(px-p[2])>0)withSide+=w;
      components.push([sym,id,w,p[2],px]);
    }
    components.sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
    return {pct:100*withSide/total,weight:total,components,reference:prior.at};
  }
  function paired(a,b){
    return a.components.every(([sym,id,w],i)=>{
      const next=b.components[i];
      return sym===next[0]&&id===next[1]&&w===next[2];
    });
  }
  function decision(s,frame,heroes,rr,b){
    if(!positive(s.spot)||!fresh(s.spot_range?.age,5))return 'spot';
    const strike=Math.ceil((s.spot-25)/50)*50, expiry=s.w0;
    // A missing nearest strike never falls through to an unrelated model ATM.
    const h=heroes.get(strike+rr),key='NIFTY|OPT|'+expiry+'|'+strike+'|'+rr;
    if(!units(strike)||!h||!count(h.id)||h.strike!==strike||h.rr!==rr||
        !fresh(h.age_s)||!positive(h.bid)||!num(h.ask)||h.ask<h.bid)return 'atmQuote';
    const f=frame?.candidates?.get(key)??[frame?.current,frame?.other].find(x=>x?.strike===strike&&x.side===rr);
    const anchor=f?.rows?.[0],a=anchor?.setup;
    if(f?.at!==s.published_s||f.side!==rr||f.strike!==strike||f.quoteId!==h.id||f.holdReason||
        f.pending!==false||anchor?.id!=='anchor'||anchor.confirmation!==1||a?.v!==1||
        a.state!=='confirmed'||a.qualified!==true||a.seq!==1||a.follow!==true||
        a.held!==true||!a.prior15||!a.bounce||(rr==='CE'?a.ce:a.pe)!==strike)return 'avwap';
    return {signal:s.published_s,rr,expiry,strike,instrument:h.id,key,spread:200*(h.ask-h.bid)/(h.ask+h.bid),
      bid:h.bid,ask:h.ask,spot:s.spot,fut:s.fut_ltp,print:s.fut_trade_stamp_s,
      lot:s.lot_size,slice:s.slice_limit,setup:a,weight:b.weight,supportNow:b.pct,
      components:b.components,reference:b.reference};
  }
  function match(id,d,controls){
    let best=null,hash=null;
    for(const c of controls){
      const age=d.signal-c.signal;
      if(c.used||c.rr!==d.rr||c.expiry!==d.expiry||age<240||age>900||
         Math.abs(c.spread-d.spread)>.20+1e-10)continue;
      const digest=createHash('sha256').update(id+'|'+String(c.signal)).digest('hex');
      if(hash===null||digest<hash){best=c;hash=digest;}
    }
    if(best)best.used=true;
    return {control:best?.id??null,controlStamp:best?String(best.signal):null,rank:hash};
  }
  // Preserve the executable offer ladder so reviewers can verify that one
  // more lot could not be funded. The production all-in sweep decides size.
  function fillProof(s,h,q,api,cash){
    const depth=root.ApexLevels.source(s)?.a?.context?.depth?.[h.strike+'|'+h.rr];
    if(!depth||!Array.isArray(depth.asks)||depth.stamp!==q.depthAt)return null;
    const asks=depth.asks.map(([p,n],i)=>[p,i?n:Math.min(n,h.aqty)]);
    if(!asks.length||api.affordable(cash,s.lot_size,s.slice_limit,asks)!==q.qty||
       api.sweep(asks,q.qty,true)!==q.price)return null;
    const n=q.qty+s.lot_size,avg=api.sweep(asks,n,true),floor=asks[0][0];
    const debit=p=>money(n*p+money(api.fees(n,n*p,true,s.slice_limit)));
    return {asks,topAsk:floor,visibleAskQty:asks.reduce((v,a)=>v+a[1],0),
      nextLotFloorDebit:debit(floor),nextLotDebit:positive(avg)?debit(avg):null};
  }
  function create(settings){
    const api=root.ApexResearch,cash=settings.start;
    if(!positive(cash)||!api?.shadowQuote||!api?.fees||!root.ApexFlows?.heroRows)throw Error('Entry study unavailable');
    const n={minutes:0,complete:0,windows:0,controls:0,breaches:0,recoveries:0,signals:0,filled:0,unfilled:0,
      wins:0,losses:0,flat:0,unknown:0,matched:0};
    const x={trial:null,at:0,day:null,ended:false,waiting:0,status:'Awaiting observations',counts:n,refused:{}};
    const pending=[],controls=[],bars=[],ring=new Array(308),lastSignal=new Map();
    let probe=null,stream=null,bar=null,lastPrint=0,level=null,priorSide=null,watchFrom=Infinity;
    function clear(){
      ring.fill(null);controls.length=bars.length=0;
      probe=stream=bar=level=priorSide=null;
      lastPrint=0;watchFrom=Infinity;
    }
    function step(s,frame,{terminal=false,sequenceBreak=false,ready=false,heroes=null}={}){
      const rows=[],t=s.published_s;
      if(x.ended||!positive(t)||t<=x.at)return {rows,x};
      x.trial??=ready===true;
      const day=s.now.slice(0,10),seen=x.at;
      x.at=t;x.day=day;
      const emit=(kind,details={})=>rows.push({kind,trial:x.trial,...details});
      function refuse(why){
        x.refused[why]=(x.refused[why]||0)+1;
      }
      function reject(why,details={}){
        refuse(why);emit('fbReject',{why,...details});
      }
      function result(u,verdict,why,details={}){
        const item={id:u.d.id,verdict,why,net:null,returnPct:null,overlap:!!u.overlap,...details};
        if(!u.control){
          n[verdict==='win'?'wins':verdict==='loss'?'losses':verdict]++;
          if(why)refuse(why);
        }
        emit('fbResult',item);
      }
      function done(msg,auction=false){
        x.waiting=pending.length;
        x.status=(x.trial?'Prospective · ':'Calibration only · ')+msg;
        return {rows,x,auction};
      }
      const tag=[day,s.w0,s.reconnects,s.blackout?.gaps_today,s.lot_size,s.slice_limit].join('/');
      // At 15:30 the phase leaves CTS for the closing auction while the feed stays
      // healthy. That is the end of this study's day, not interrupted evidence.
      const shut=s.phase==='CAS-ENTRY'||s.phase==='CAS-MATCH'||s.phase==='POST';
      const healthy=s.mode==='live'&&(s.phase==='CTS'||shut)&&s.feed==='LIVE'&&s.blackout?.on===false&&
        count(s.reconnects)&&count(s.blackout.gaps_today)&&s.conductor&&!s.conductor.inputs?.paused&&
        num(s.health?.lag_s)&&Math.abs(s.health.lag_s)<=5&&units(s.lot_size)&&units(s.slice_limit)&&
        /^\d{4}-\d\d-\d\d$/.test(s.w0)&&s.w0>=day;
      const stateOK=healthy&&!shut;
      const over=healthy&&shut&&!sequenceBreak&&stream===tag&&t-seen<=4.5;
      if(terminal||!stateOK||sequenceBreak||stream&&(stream!==tag||t-seen>4.5)){
        const why=terminal||over?'closed':!stateOK?'noData':sequenceBreak?'sequence':stream!==tag?'stream':'publicationGap';
        if(stream){
          if(probe)reject(why,{rr:probe.rr,level:probe.level,breach:probe.at});
          for(const u of pending)result(u,'unknown',why);
          pending.length=0;
          if(!terminal&&!over){emit('fbBreak',{why});refuse('continuity');}
          clear();
        }
        if(terminal){x.ended=true;return done('Day closed');}
        if(!stateOK)return done(healthy?'Trading hours over':'Waiting for reliable market data',over);
      }
      stream=tag;
      watchFrom=Math.min(watchFrom,t);
      const gate=eligible(s,settings);
      const read=()=>heroes??=root.ApexFlows.heroRows(s);

      // An identified option continues to have a price even during a
      // futures pause. Never invalidate a 60-second bid on that basis.
      let kept=0;
      for(const u of pending){
        const d=u.d,code=d.strike+d.rr;
        // A row ID substituted and then restored before the deadline
        // still breaks this observation's chain of identity. Out-of-band
        // absence alone is not proof of a different instrument.
        const h=read().get(code);
        if(h?h.id!==d.instrument:read().has(code)){
          result(u,'unknown','instrumentChanged');continue;
        }
        if(!u.fill){
          if(gate||t-d.signal>5){
            result(u,'unfilled',gate||'noFullAsk',{detail:u.lastAsk});continue;
          }
          const q=h&&api.shadowQuote(s,d,d.signal,cash);
          if(positive(q?.price)){
            const proof=fillProof(s,h,q,api,cash);
            const fee=money(api.fees(q.qty,q.price*q.qty,true,d.slice)),debit=money(q.qty*q.price+fee);
            if(!proof||!(debit>0&&debit<=cash)||!units(q.qty)||q.qty%d.lot||
               (proof.nextLotDebit!=null&&proof.nextLotDebit<=cash)){
              result(u,'unknown','sizeUnverified');continue;
            }
            u.fill={id:d.id,fill:t,qty:q.qty,price:q.price,fee,debit,quoteAt:q.quoteAt,depthAt:q.depthAt,
              instrument:h.id,key:d.key,...proof};
            if(!u.control)n.filled++;
            emit('fbFill',u.fill);
          }else{
            u.lastAsk=q?.why||'No verified ask';
            if(t-d.signal>=5){result(u,'unfilled','noFullAsk',{detail:u.lastAsk});continue;}
          }
        }else{
          if(gate==='pairPriority')u.overlap=true;
          const due=u.fill.fill+60;
          if(t>=due){
            const qty=u.fill.qty;
            const q=t<=due+3&&h&&api.shadowQuote(s,{...d,id:d.instrument,qty},due,0);
            if(positive(q?.price)&&q.qty===qty){
              const fee=money(api.fees(qty,q.price*qty,false,d.slice));
              const net=money(q.price*qty-fee-u.fill.debit);
              result(u,net>0?'win':net<0?'loss':'flat',null,{qty,price:q.price,fee,net,
                returnPct:100*net/u.fill.debit,fill:u.fill.fill,due,exit:t,quoteAt:q.quoteAt,
                depthAt:q.depthAt,instrument:h.id,key:d.key});
              continue;
            }
            if(t>=due+3){result(u,'unknown','noFullBid',{due,detail:q?.why||u.lastBid});continue;}
            u.lastBid=q?.why||'Contract unavailable';
          }
        }
        pending[kept++]=u;
      }
      pending.length=kept;
      const sec=Math.floor(t),index=sec%ring.length;
      if(Math.floor(ring[index]?.at)!==sec)ring[index]={at:t,prices:basket(s)};
      if(!freshFuture(s,t)||s.fut_trade_stamp_s<lastPrint){
        // A verified quiet trade clock on a still-current receipt is not
        // a publication gap. Keep the original extreme and both deadlines.
        // This packet cannot update a bar, create a breach or prove recovery.
        if(probe){
          const p=s.fut_trade_stamp_s,age=s.fut_trade_age_s;
          const quiet=positive(s.fut_ltp)&&positive(p)&&p>=lastPrint&&fresh(s.fut_age)&&
            num(age)&&age>3&&Math.abs(t-p-age)<=.00051;
          const why=gate||(t-probe.at>30?'expired':!quiet?'futuresPause':null);
          if(why){reject(why,{rr:probe.rr,level:probe.level,breach:probe.at});probe=null;}
          else refuse('quietWhileWaiting');
        }
        // A packet carrying an older trade cannot rewrite a closed minute.
        // A break in the publication stream itself is handled above.
        if(positive(s.fut_trade_stamp_s)&&s.fut_trade_stamp_s<lastPrint)refuse('regressedPrint');
        refuse('staleFutures');
        return done('Waiting for a fresh futures print');
      }
      const p=s.fut_trade_stamp_s,px=s.fut_ltp,start=60*Math.floor(p/60);
      lastPrint=p;
      if(!bar||start>bar.start){
        // Continuity is measured on publications, not on trade frequency.
        // A quiet interval is not a missing publication. The stream must
        // cover the boundary and the minute must have real fresh prints.
        // Never fill a missing minute or extend a setup through a bad mark.
        if(bar&&start-bar.start===60&&watchFrom<=bar.start){
          bars.push(bar);n.complete++;
          if(bars.length>5)bars.shift();
        }else{
          if(bar&&start-bar.start>60)refuse('missingMinute');
          bars.length=0;
        }
        // Frozen from completed sampled prints only. No access to the
        // current minute's eventual range or to exchange intratick wicks.
        level=bars.length===5?{lo:Math.min(...bars.map(r=>r.lo)),hi:Math.max(...bars.map(r=>r.hi)),
          minutes:bars.slice()}:null;
        if(level)n.windows++;
        bar={start,lo:px,hi:px,first:p,last:p,n:1};
        priorSide=null;n.minutes++;
        while(controls.length&&t-controls[0].signal>900)controls.shift();
        for(const [k,at] of lastSignal)if(t-at>=60)lastSignal.delete(k);
        if(gate)refuse('minute_'+gate);
        else if(!level)refuse('minute_warmup');
        else for(const rr of directions){
          const b=breadth(s,ring,rr);
          const d=b?decision(s,frame,read(),rr,b):'basket';
          if(typeof d==='string'){refuse('minute_'+d);continue;}
          const id='control/'+day+'/'+start+'/'+rr;
          const data={...d,id,cash};
          controls.push({id,rr,signal:t,expiry:s.w0,spread:d.spread,used:false});
          pending.push({d:data,control:true});
          n.controls++;
          emit('fbControl',data);
        }
      }else{
        bar.lo=Math.min(bar.lo,px);bar.hi=Math.max(bar.hi,px);
        if(p!==bar.last)bar.n++;
        bar.last=p;
      }
      if(!level)return done('Collecting five complete futures minutes');
      const rr=px<=level.lo-5?'CE':px>=level.hi+5?'PE':null;
      const first=rr&&priorSide!==rr;
      priorSide=rr;
      if(probe&&(gate||p-probe.print>30||t-probe.at>30)){
        reject(gate||'expired',{rr:probe.rr,level:probe.level,breach:probe.at});
        probe=null;
      }
      if(probe&&rr&&rr!==probe.rr){
        reject('opposing',{rr:probe.rr,level:probe.level,breach:probe.at});
        probe=null;
        return done('Opposing breaks');
      }
      if(probe&&p>probe.print&&sideOf(probe.rr)*(px-probe.level)>=5){
        const a=probe;probe=null;n.recoveries++;
        const b=breadth(s,ring,a.rr);
        const detail={rr:a.rr,level:a.level,breach:a.at,breachFut:a.px,breachPrint:a.print,
          supportBefore:a.b.pct,supportNow:b?.pct??null,side:sideOf(a.rr)};
        const fail=!b||!paired(a.b,b)?'basketChanged':b.pct+1e-9<60?'breadth':
          b.pct-a.b.pct+1e-9<10?'improvement':null;
        if(fail){reject(fail,detail);return done('Recovery failed the breadth check');}
        const d=decision(s,frame,read(),a.rr,b);
        if(typeof d==='string'){reject(d,detail);return done('Awaiting '+d+' evidence');}
        const key=a.rr+'/'+a.level;
        if(t-lastSignal.get(key)<60){reject('duplicate',detail);return done('Repeat suppressed');}
        lastSignal.set(key,t);
        const id='signal/'+day+'/'+a.rr+'/'+a.level+'/'+t;
        const data={...d,id,cash,...detail,minutes:a.minutes,componentsBefore:a.b.components,referenceBefore:a.b.reference,
          ...match(id,d,controls)};
        n.signals++;if(data.control)n.matched++;
        emit('fbSignal',data);
        pending.push({d:data,control:false});
        return done('Recovery confirmed, awaiting a later full ask');
      }
      if(!probe&&first){
        const edge=rr==='CE'?level.lo:level.hi;
        n.breaches++;
        const b=!gate&&breadth(s,ring,rr);
        if(!b)reject(gate||'basket',{rr,level:edge});
        else probe={rr,level:edge,b,at:t,px,print:p,minutes:level.minutes};
      }
      return done(gate==='pairPriority'?'Pair has priority':gate?'Entry unavailable':
        probe?'Waiting for recovery':'Watching five-minute extremes');
    }
    return {step};
  }
  root.ApexEntry253=Object.freeze({create});
})(window);
