// Isolated observer experiment. No broker, subscriptions or strategy callbacks.
// Signals are recorded at the first observed ranking, never at a backdated peak.
((root)=>{
  'use strict';
  const positive=x=>Number.isFinite(x)&&x>0, units=n=>Number.isSafeInteger(n)&&n>0;
  const cash=x=>Math.round((x+Number.EPSILON)*100)/100;
  const dir=leg=>leg.rr==='CE'?1:-1;
  const key=p=>'NIFTY|OPT|'+p.expiry+'|'+p.strike+'|'+p.rr;
  const dayOf=t=>new Date((t+19800)*1000).toISOString().slice(0,10);
  const signed=p=>p?Number(p.value.toFixed(2)):0;
  // The observer publishes one immutable state to every book. Resolve the
  // same full-size price once, never reuse orders, positions or cash balances.
  // Only one request per publication, without keeping market snapshots alive.
  // A new publication,
  // depth packet, contract, decision clock, size or balance invalidates it.
  let lastQuote=new WeakMap();
  function quote(s,p,after,balance){
    const prev=lastQuote.get(s), source=root.niftyBreadth?.[0], api=root.ApexResearch;
    if(prev&&prev.t===s.published_s&&prev.source===source&&prev.fn===api.shadowQuote&&
       prev.key===p.key&&prev.strike===p.strike&&prev.rr===p.rr&&prev.expiry===p.expiry&&prev.id===p.id&&
       prev.after===after&&prev.balance===balance&&prev.qty===p.qty)return prev.result;
    const result=api.shadowQuote(s,p,after,balance);
    lastQuote.set(s,{t:s.published_s,source,fn:api.shadowQuote,key:p.key,strike:p.strike,rr:p.rr,expiry:p.expiry,
      id:p.id,after,balance,qty:p.qty,result});
    return result;
  }
  const freshReceipt=(at,after,until)=>positive(at)&&at>after+.00005&&at<=until&&until-at<=3;
  const validContract=p=>p&&units(p.strike)&&p.strike%50===0&&['CE','PE'].includes(p.rr)&&
    p.key===key(p)&&typeof p.expiry==='string'&&/^\d{4}-\d\d-\d\d$/.test(p.expiry)&&
    Number.isFinite(p.score)&&dir(p)*p.score>0&&Math.abs(p.score)<=100;
  function create(config,model=null){
    const api=root.ApexResearch;
    const {start,stop,target,hold,entry,zeroEnd,zeroFlat,flat}=config;
    const ranking=model?model.name:config.ranking??'raw';
    if(!model&&ranking!=='raw'&&ranking!=='weighted')throw Error('Invalid S/R ranking');
    if(![start,stop,target,hold].every(positive)|| ![entry,zeroEnd,zeroFlat,flat].every(t=>/^\d\d:\d\d$/.test(t))||
       !(entry<zeroEnd&&zeroEnd<zeroFlat&&zeroFlat<=flat))throw Error('Invalid S/R experiment settings');
    // The observer computes both independent rankings. Only the list used
    // to arm and retain signals changes; market confirmation, funding,
    // fill clocks and exits are shared. Preserve the legacy raw policy.
    const weighted=ranking==='weighted';
    const rules=[start,stop,target,hold,entry,zeroEnd,zeroFlat,flat];
    if(weighted||model)rules.push(ranking);
    const policy=JSON.stringify(rules);
    const high=weighted?'supportPoints':'support', low=weighted?'resistancePoints':'resistance';
    const validLeg=p=>validContract(p)&&(!weighted||
      (Number.isFinite(p.points)&&dir(p)*p.points>0&&Math.abs(p.points)<=15));
    let x, events=[], frozen=false, dayStart=0;
    function event(kind,data){
      x.revision++;
      if(events.length>=24){events.shift();warn('Details truncated while observer log was unavailable');}
      events.push({kind,at:x.at,...data});
    }
    function warn(msg){
      // Every distinct warning of the day, the newest three kept; the first one no longer hides the rest.
      const all=x.warning?x.warning.split(' | '):[];
      if(!all.includes(msg))x.warning=[...all,msg].slice(-3).join(' | ');
    }
    function validBuy(p){
      return validLeg(p)&&units(p.qty)&&positive(p.entry)&&positive(p.buyFee)&&units(p.slice)&&units(p.lot)&&
        p.qty%p.lot===0&&p.buyFee===cash(api.fees(p.qty,p.qty*p.entry,true,p.slice))&&
        positive(p.t_in)&&positive(p.fut)&&positive(p.trigger)&&positive(p.confirmation)&&
        p.trigger>=dayStart&&p.trigger<p.confirmation&&p.confirmation-p.trigger<=15&&
        p.confirmation<p.t_in&&p.t_in-p.confirmation<=5&&
        freshReceipt(p.buyQuote,p.confirmation,p.t_in)&&freshReceipt(p.buyDepth,p.confirmation,p.t_in);
    }
    function reconcile(old){
      const prior=old.prior;
      if(!prior||!Number.isFinite(prior.net)||!Number.isFinite(prior.fees)||prior.fees<0||
         ![prior.wins,prior.losses].every(n=>Number.isSafeInteger(n)&&n>=0)||
         prior.wins+prior.losses>Math.max(0,old.closed-10)||
         old.closed<=10&&(prior.net!==0||prior.fees!==0))return false;
      let money=cash(start+prior.net),paid=prior.fees,won=prior.wins,lost=prior.losses,prev=0;
      for(const r of [...old.trades].reverse()){
        if(!validBuy(r)||dayOf(r.t_in)!==old.day||r.t_in<=prev||r.qty*r.entry+r.buyFee>money+.001||
           !(positive(r.sellTrigger)&&r.sellTrigger>=r.t_in&&r.sellTrigger<r.t_out&&
             freshReceipt(r.sellQuote,r.sellTrigger,r.t_out)&&freshReceipt(r.sellDepth,r.sellTrigger,r.t_out)))return false;
        const charge=r.buyFee+api.fees(r.qty,r.qty*r.exit,false,r.slice);
        if(r.fees!==cash(charge)||r.net!==cash(r.qty*(r.exit-r.entry)-charge))return false;
        money=cash(money+r.net);paid=cash(paid+r.fees);prev=r.t_out;
        won+=Number(r.net>0);lost+=Number(r.net<0);
      }
      return old.cash===money&&old.fees===paid&&old.wins===won&&old.losses===lost&&
        (!old.pos||validBuy(old.pos)&&old.pos.t_in>prev);
    }
    function reset(day,old,at){
      events=[];frozen=false;lastQuote=new WeakMap();
      dayStart=Date.parse(day+'T00:00:00+05:30')/1000;
      x={v:1,ranking,policy,day,at:0,start,cash:start,fees:0,closed:0,wins:0,losses:0,
        signals:0,skipped:0,revision:0,arm:null,pending:null,pos:null,trades:[],
        prior:{net:0,fees:0,wins:0,losses:0},
        warning:'',why:model?'Waiting for a fresh range break':'Waiting for a new top-five score',stream:null};
      if(!old)return;
      const p=old.pos, wait=old.pending, a=old.arm;
      const valid=old.v===1&&old.policy===policy&&(old.ranking===ranking||!model&&!weighted&&old.ranking===undefined)&&
        old.day===day&&old.at===at&&old.start===start&&
        positive(old.at)&&dayOf(old.at)===day&&Number.isFinite(old.cash)&&old.cash>=0&&
        [old.fees,old.closed,old.wins,old.losses,old.signals,old.skipped,old.revision].every(n=>Number.isFinite(n)&&n>=0)&&
        [old.closed,old.wins,old.losses,old.signals,old.skipped,old.revision].every(Number.isSafeInteger)&&
        old.signals===old.closed+old.skipped+Number(!!(a||p||wait))&&
        old.wins+old.losses<=old.closed&&Array.isArray(old.trades)&&old.trades.length===Math.min(10,old.closed)&&
        old.trades.every(r=>validLeg(r)&&units(r.qty)&&positive(r.entry)&&positive(r.exit)&&
          positive(r.t_in)&&r.t_in<r.t_out&&r.t_out<=at&&Number.isFinite(r.net)&&positive(r.fees))&&
        reconcile(old)&&
        (!p||validLeg(p)&&units(p.qty)&&positive(p.entry)&&positive(p.buyFee)&&p.entry*p.qty+p.buyFee<=old.cash+.001&&
          units(p.slice)&&units(p.lot)&&p.qty%p.lot===0&&positive(p.t_in)&&p.t_in<=at&&dayOf(p.t_in)===day&&
          (p.peak===null||Number.isFinite(p.peak)))&&
        (!a||!p&&!wait&&validLeg(a)&&positive(a.at)&&a.at<=at)&&
        (!wait||validLeg(wait)&&positive(wait.at)&&wait.at<=at&&
          (p?wait.action==='sell'&&p.key===wait.key&&wait.at>=p.t_in:wait.action==='buy'));
      if(!valid){fail('Incompatible saved account · results withheld');return;}
      x=old;x.ranking=ranking;
      if(p){p.net=null;p.markAt=null;warn('Observer restarted during holding · coverage incomplete');}
      if(a||wait?.action==='buy')skip('Unfilled signal cancelled at restart');
    }
    function fail(reason){
      frozen=true;
      if(x){x.disabled=true;x.warning=reason;x.why='Experiment stopped';}
    }
    function skip(why){
      x.skipped++;x.why=why;
      if(model)x.lastSkip=why;
      event('skipped',{reason:why,signal:x.arm||x.pending});
      x.arm=x.pending=null;
    }
    function price(s,p,after){
      const q=model?model.quote(s,p,after,x.cash):quote(s,p,after,x.cash);
      if(!q||q.why||!positive(q.price)||!units(q.qty)||p.qty&&q.qty!==p.qty||
         !freshReceipt(q.quoteAt,after,s.published_s)||!freshReceipt(q.depthAt,after,s.published_s))return null;
      return q;
    }
    function held(s,point,usable,hh){
      const p=x.pos, t=x.at, pending=x.pending;
      const flatNow=hh>=(p.expiry===x.day?zeroFlat:flat);
      const due=flatNow?'Session flatten':t-p.t_in>=hold?'Holding limit':'';
      p.net=null;p.markAt=null;
      if(due&&!pending){
        x.pending={...legOf(p),action:'sell',at:t,reason:due};
        event('sell trigger',x.pending);
      }
      if(!usable||s.w0!==p.expiry||s.slice_limit!==p.slice||s.lot_size!==p.lot){
        warn('Position has missing or mismatched market data');
        x.why='Holding · current proceeds unknown';return;
      }
      const q=price(s,p,pending?pending.at:p.t_in);
      if(!q){
        if(pending&&t-pending.at>5)warn('Exit delayed · full bid unavailable');
        x.why=x.pending?'Sell pending · waiting for fresh full-size bids':'Holding · waiting for full-size bids';
        return;
      }
      const charge=p.buyFee+api.fees(p.qty,p.qty*q.price,false,p.slice);
      const net=cash(p.qty*(q.price-p.entry)-charge);
      if(pending){
        const trade={...p,t_out:t,exit:q.price,fees:cash(charge),net,reason:pending.reason,
          sellTrigger:pending.at,sellQuote:q.quoteAt,sellDepth:q.depthAt};
        x.cash=cash(x.cash+net);x.fees=cash(x.fees+trade.fees);x.closed++;
        x.wins+=Number(net>0);x.losses+=Number(net<0);
        x.trades.unshift(trade);
        if(x.trades.length>10){
          const prior=x.prior, first=x.trades.pop();
          prior.net=cash(prior.net+first.net);prior.fees=cash(prior.fees+first.fees);
          prior.wins+=Number(first.net>0);prior.losses+=Number(first.net<0);
        }
        x.pos=x.pending=null;x.why='Sold · '+pending.reason;event('sold',{trade});
        return;
      }
      p.net=net;p.markAt=Math.min(q.quoteAt,q.depthAt);
      if(p.peak===null||net>p.peak){p.peak=net;p.peakAt=t;}
      if(x.pending){x.why='Sell pending · '+x.pending.reason;return;}
      const capital=p.entry*p.qty+p.buyFee;
      const reversal=!model&&point&&dir(p)*signed(point)<0&&
        (dir(p)>0?point.resistance:point.support)&&positive(point.fut)&&dir(p)*(point.fut-p.fut)<0;
      const reason=net<=-capital*stop/100?'Net stop':net>=capital*target/100?'Net target':
        model?model.protect(s,p,net):
        p.peak>=capital*stop/100&&net<=p.peak/2?'Half of net peak returned':
        reversal?'Opposite level and futures reversal':'';
      if(reason){
        x.pending={...legOf(p),action:'sell',at:t,reason};
        x.why='Sell pending · '+reason;event('sell trigger',x.pending);
      }else x.why='Holding · marked at full-size bids';
    }
    function legOf(p){
      const {key,strike,expiry,rr,score,points}=p;
      return {key,strike,expiry,rr,score,points};
    }
    function observe(s,ranks,terminal){
      const t=s.published_s;
      if(!x||!positive(t)||t<=x.at||s.mode!=='live'||!(t>=dayStart&&t<dayStart+86400))return;
      if(x.disabled)frozen=true;
      const prev=x.at, stream=`${s.reconnects??''}/${s.blackout?.gaps_today??''}`;
      const gap=prev&&(t-prev>4.5||stream!==x.stream);
      x.at=t;x.stream=stream;
      if(frozen)return;
      const hh=s.now.slice(11,16);
      if(!prev&&hh>=entry)warn('Started after the entry window opened · partial day');
      if(terminal){
        if(x.arm||x.pending?.action==='buy')skip('Session ended');
        if(x.pos){x.pos.net=x.pos.markAt=null;warn('Unresolved holding at session close');}
        if(!x.ended){x.ended=true;x.why=x.pos?'Closed with unpriced position':'Session closed';event('end',{});}
        return;
      }
      if(x.ended)return;
      const ok=s.feed==='LIVE'&&!s.blackout?.on&&!s.conductor?.inputs?.paused&&Number.isFinite(s.health?.lag_s)&&
        Math.abs(s.health.lag_s)<=5&&units(s.slice_limit)&&units(s.lot_size)&&s.w0>=x.day;
      const point=!model&&ranks?.day===x.day&&ranks.expiry===s.w0&&ranks.last===t&&
        ranks.rows?.[0]?.at===t&&(!ranks.mode||ranks.mode===s.mode)?ranks.rows[0]:null;
      if(x.pos){
        if(gap)warn('Observation gap while holding');
        if(model&&(s.pos||s.pos_pending||s.conductor?.owner))x.pos.liveConflict=true;
        held(s,point,ok,hh);return;
      }
      const ready=model||point&&Array.isArray(ranks[high])&&Array.isArray(ranks[low]);
      const until=model?model.until(s):'15:00';
      const active=ok&&ready&&hh>=entry&&hh<until&&(s.w0!==x.day||hh<zeroEnd);
      let wait=x.pending||x.arm;
      if(wait){
        const blocked=model&&model.guard(s,wait);
        const interrupted=!active||gap||wait.expiry!==s.w0||(model?blocked:dir(wait)*signed(point)<=0);
        const list=!model&&active&&ranks[dir(wait)>0?high:low];
        const timedOut=t-wait.at>(x.pending?5:15);
        if(interrupted||timedOut||!model&&!list.some(v=>v.at===wait.signal)){
          skip(blocked||(interrupted?'Signal interrupted, changed side or expired':timedOut?
            (x.pending?'No fresh full-size ask within five seconds':'No confirmation within 15 seconds'):
            'Signal left the top five'));
          if(gap||!active)return;
          wait=null;
        }
      }
      if(wait){
        if(x.pending){
          const q=price(s,wait,wait.at);
          if(!q){x.why='Buy pending · waiting for a new full-size ask';return;}
          const fee=cash(api.fees(q.qty,q.qty*q.price,true,s.slice_limit));
          if(q.qty%s.lot_size||q.qty*q.price+fee>x.cash+.00001){skip('Fee-funded quantity unavailable');return;}
          if(model){
            wait.fillTest=model.check(s,wait,x.cash,wait.at);
            const e=wait.fillTest.econ;
            if(!wait.fillTest.why&&(e.bid<=wait.ask||dir(wait)*(s.fut_ltp-wait.fut)<=0)){
              skip('Bid or futures confirmation faded before fill');return;
            }
            if(wait.fillTest.why||e.ask!==q.price||e.qty!==q.qty){
              skip(wait.fillTest.why||'Inconsistent fill estimate');return;
            }
          }
          x.pos={...legOf(wait),qty:q.qty,entry:q.price,t_in:t,buyFee:fee,lot:s.lot_size,slice:s.slice_limit,
            net:null,peak:null,markAt:null,trigger:wait.signal,confirmation:wait.at,fut:wait.fut,quality:wait.quality,
            buyQuote:q.quoteAt,buyDepth:q.depthAt};
          if(model)x.pos.test=wait.fillTest;
          x.pending=null;x.why='Bought · awaiting full-size bid';event('bought',{position:{...x.pos}});return;
        }
        const fut=model?s.fut_ltp:point.fut;
        if(!positive(fut)||!(s.fut_trade_stamp_s>wait.at)||dir(wait)*(fut-wait.fut)<=0)return;
        if(model){
          const q=price(s,{...wait,qty:wait.test.econ.qty},wait.at);
          if(!q||q.price<=wait.ask)return;
          x.pending={...wait,action:'buy',at:t,reason:'Futures advanced and full bid cleared the signal ask',
            confirmBid:q.price,confirmFut:fut,confirmQuote:q.quoteAt,confirmDepth:q.depthAt};
          x.arm=null;x.why='Confirmed · waiting for a later quote';event('confirmed',x.pending);return;
        }
        const q=quote(s,wait,null,x.cash);
        if(!positive(q?.bid)||!(q.quoteAt>wait.at+.00005)||q.bid<=wait.ask)return;
        x.pending={...wait,action:'buy',at:t,reason:'Futures moved and the bid cleared the original ask',
          confirmBid:q.bid,confirmFut:point.fut};
        x.arm=null;x.why='Confirmed · waiting for a later quote';event('confirmed',x.pending);return;
      }
      if(model){
        const c=model.candidate();
        if(!c||c.signal!==t){
          x.why=!active?'Outside existing buying window':model.guard(s)||'Watching for a new range break';return;
        }
        x.signals++;
        // The sign is the direction only. No S/R rank or calibrated score is implied.
        x.arm={key:c.key,strike:c.strike,expiry:c.expiry,rr:c.rr,score:dir(c),signal:t,at:t,
          fut:c.fut,boundary:c.boundary,points:null,quality:null};
        const blocked=model.guard(s,c);
        if(!active||blocked||!validLeg(x.arm)){
          skip(blocked||(!active?'Outside existing buying window':'Missing ATM contract'));return;
        }
        const test=model.check(s,x.arm,x.cash,null);
        x.arm.test=test;
        if(test.why){skip(test.why);return;}
        x.arm.ask=test.econ.ask;x.why='Break observed · waiting for bid and futures confirmation';
        event('armed',x.arm);return;
      }
      if(!active){
        x.why=hh>='15:00'?'Rankings frozen':hh<entry?'Collecting opening scores':
          s.w0===x.day&&hh>=zeroEnd?'Expiry entry window ended':
          point&&!ready?'Waiting for '+ranking+' rankings':'Waiting for a current score';return;
      }
      const score=signed(point),list=ranks[score>0?high:low];
      if(!score||!list.some(v=>v.at===t)){
        if(x.why==='Collecting opening scores'||x.why==='Waiting for a current score'||
            x.why==='Waiting for '+ranking+' rankings')x.why='Waiting for a new top-five score';
        return;
      }
      x.signals++;
      // Until five scores stand on a side every new one is an insertion, however weak: none of them is an extreme.
      // With five standing, the new one must also beat at least one of the others.
      if(list.length<5||list[list.length-1].at===t){skip('Not above an established top five on this side');return;}
      const points=Number.isFinite(point.points)?Number(point.points.toFixed(2)):null;
      const p={expiry:s.w0,strike:s.atm,rr:score>0?'CE':'PE',at:t,signal:t,score,points,quality:point.quality,fut:point.fut};
      p.key=key(p);
      if(!validLeg(p)||!positive(p.fut)||!positive(s.fut_trade_stamp_s)){
        skip('Missing fresh futures or ATM contract');return;
      }
      const q=quote(s,p,null,x.cash);
      if(!positive(q?.ask)){skip('No fresh reference ask');return;}
      x.arm={...p,ask:q.ask};x.why='Watching futures and the option bid';event('armed',x.arm);
    }
    return {reset,observe,fail,snapshot:()=>x,events:()=>events,logged:()=>{events=[];},
      active:()=>!!(x&&(x.arm||x.pending||x.pos))};
  }
  root.ApexSRPaper=Object.freeze({create:config=>create(config),createResearch:create,quote});
})(window);
