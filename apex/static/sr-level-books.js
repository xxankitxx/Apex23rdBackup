// Three isolated paper books on TESTED futures levels (29 Dec). Observer only:
// no broker, subscription, vote, Shadow 24 or strategy callback. A signal price
// is never a fill: a buy needs a LATER full-size ask, a sale a later full-size bid.
//   level  "Buy at the level"       futures comes to a tested level (strength 60+) -> buy the bounce
//   agree  "Level and score agree"  the same, only when the Nifty S/R score points the same way
//   trap   "Failed break"           a tested level (40+) breaks by 6, price comes back within 5 min
// One morning of evidence stands behind these rules. They are experiments, not proof.
((root)=>{
  'use strict';
  const positive=x=>Number.isFinite(x)&&x>0, units=n=>Number.isSafeInteger(n)&&n>0;
  const cash=x=>Math.round((x+Number.EPSILON)*100)/100;
  const dayOf=t=>new Date((t+19800)*1000).toISOString().slice(0,10);
  const keyOf=p=>'NIFTY|OPT|'+p.expiry+'|'+p.strike+'|'+p.rr;
  const dir=p=>p.rr==='CE'?1:-1;
  // Futures points, seconds, score points, coverage share, percent of capital.
  const BAND=3, REARM=7.5, BREAK=6, RECLAIM=300, SCORE=15, COVER=.4, ASK_WAIT=5, KEEP=6, PEAK=10;
  const MODES=Object.freeze({
    level:Object.freeze({mode:'level',field:'srLevel',prefix:'sr-level-',name:'Buy at the level',min:60}),
    agree:Object.freeze({mode:'agree',field:'srAgree',prefix:'sr-agree-',name:'Level and score agree',min:60}),
    trap:Object.freeze({mode:'trap',field:'srTrap',prefix:'sr-trap-',name:'Failed break',min:40})});
  // Count observed price events even with an account busy or flat outside its entry
  // window. These are copies of the same market observations across the three
  // accounts. Never add them together or count the stages as separate attempts.
  // The futures book supplies no signed trades. A rebound cannot prove absorption.
  function market(){
    return {since:null,episodes:0,counts:{approach:0,touch:0,rejection:0,break:0,acceptance:0,
      failedBreak:0,reclaim:0,retest:0,invalidation:0},absorption:'unverified',
      last:null,gaps:0,lastGap:null,status:'Waiting for fresh futures'};
  }
  const fresh=(age,limit)=>Number.isFinite(age)&&age>=0&&age<=limit;
  const freshReceipt=(at,after,until)=>positive(at)&&at>after+.00005&&at<=until&&until-at<=3;
  function verifiedFuture(s){
    const stamp=s.fut_trade_stamp_s;
    return positive(s.fut_ltp)&&fresh(s.fut_age,5)&&fresh(s.fut_trade_age_s,3)&&
      (stamp===undefined||positive(stamp)&&fresh(s.published_s-stamp,3))?s.fut_ltp:null;
  }
  function create(config){
    const api=root.ApexResearch;
    const {start,stop,target,hold,entry,zeroEnd,zeroFlat,flat,mode}=config;
    const kind=Object.hasOwn(MODES,mode)?MODES[mode]:null;
    if(!kind)throw Error('Invalid S/R level book');
    if(![start,stop,target,hold].every(positive)|| ![entry,zeroEnd,zeroFlat,flat].every(t=>/^\d\d:\d\d$/.test(t))||
       !(entry<zeroEnd&&zeroEnd<zeroFlat&&zeroFlat<=flat))throw Error('Invalid S/R experiment settings');
    const trap=mode==='trap', agree=mode==='agree', min=kind.min, book=kind.field;
    const policy=JSON.stringify([mode,start,stop,target,hold,entry,zeroEnd,zeroFlat,flat,
      min,BAND,REARM,BREAK,RECLAIM,SCORE,COVER,PEAK]);
    const idle=trap?'Waiting for a tested level to break':'Waiting for futures at a tested level';
    // Only a fresh rank can introduce a tested level. A verified futures print
    // can still resolve a known price path when the score goes missing.
    const sup=[], res=[], hit={m:null,sign:0,extreme:0,brokeAt:0,near:null,nearSign:0,gap:Infinity};
    const WINDOW=new Set(['Waiting for live market data','Before the entry window','Expiry entry window ended',
      'Entry window ended']);
    let x, events=[], frozen=false, interrupted=false, expiry=null, stamp=0, dayStart=0;
    function event(kind,data){
      x.revision++;
      if(events.length>=24){events.shift();warn('Details truncated while observer log was unavailable');}
      events.push({kind,at:x.at,...data});
    }
    function warn(msg){
      const all=x.warning?x.warning.split(' | '):[];
      if(!all.includes(msg))x.warning=[...all,msg].slice(-3).join(' | ');
    }
    function validLeg(p){
      return !!p&&units(p.strike)&&p.strike%50===0&&(p.rr==='CE'||p.rr==='PE')&&p.key===keyOf(p)&&
        typeof p.expiry==='string'&&/^\d{4}-\d\d-\d\d$/.test(p.expiry)&&
        positive(p.level)&&Number.isInteger(p.strength)&&p.strength>=min&&p.strength<=100&&
        (p.side==='support'||p.side==='resistance')&&(p.side==='support')===(p.rr==='CE')&&
        Number.isFinite(p.score)&&Math.abs(p.score)<=100&&positive(p.quality)&&p.quality<=1&&positive(p.fut)&&
        positive(p.line)&&(!agree||dir(p)*p.score>=SCORE&&p.quality>=COVER)&&dir(p)*(p.fut-p.level)>=0&&
        (trap?positive(p.extreme)&&positive(p.breakAt)&&p.line===p.extreme&&dir(p)*(p.level-p.extreme)>=BREAK:
          p.line===p.level-dir(p)*BREAK&&dir(p)*(p.fut-p.level)<=BAND);
    }
    function validBuy(p){
      return validLeg(p)&&units(p.qty)&&positive(p.entry)&&positive(p.buyFee)&&units(p.slice)&&units(p.lot)&&
        p.qty%p.lot===0&&p.buyFee===cash(api.fees(p.qty,p.qty*p.entry,true,p.slice))&&
        positive(p.t_in)&&positive(p.trigger)&&p.trigger>=dayStart&&p.trigger<p.t_in&&p.t_in-p.trigger<=ASK_WAIT&&
        (!trap||p.breakAt>=dayStart&&p.breakAt<p.trigger&&p.trigger-p.breakAt<=RECLAIM)&&
        freshReceipt(p.buyQuote,p.trigger,p.t_in)&&freshReceipt(p.buyDepth,p.trigger,p.t_in);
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
           !positive(r.exit)||!(r.t_out>r.t_in)||typeof r.reason!=='string'||
           !(positive(r.sellTrigger)&&r.sellTrigger>=r.t_in&&r.sellTrigger<r.t_out&&
             freshReceipt(r.sellQuote,r.sellTrigger,r.t_out)&&freshReceipt(r.sellDepth,r.sellTrigger,r.t_out)))return false;
        const charge=r.buyFee+api.fees(r.qty,r.qty*r.exit,false,r.slice);
        if(r.fees!==cash(charge)||r.net!==cash(r.qty*(r.exit-r.entry)-charge))return false;
        money=cash(money+r.net);paid=cash(paid+r.fees);prev=r.t_out;
        won+=Number(r.net>0);lost+=Number(r.net<0);
      }
      return old.cash===money&&old.fees===paid&&old.wins===won&&old.losses===lost&&
        (!old.pos||validBuy(old.pos)&&old.pos.t_in>prev&&old.pos.qty*old.pos.entry+old.pos.buyFee<=money+.001);
    }
    function reset(day,old,at){
      events=[];frozen=false;sup.length=res.length=0;
      dayStart=Date.parse(day+'T00:00:00+05:30')/1000;
      interrupted=false;expiry=null;stamp=0;
      x={v:1,book,name:kind.name,policy,day,at:0,start,cash:start,fees:0,closed:0,wins:0,losses:0,
        signals:0,skipped:0,revision:0,pending:null,pos:null,trades:[],
        prior:{net:0,fees:0,wins:0,losses:0},warning:'',why:idle,stream:null,watch:null,market:market()};
      if(!old)return;
      const p=old.pos, wait=old.pending;
      let valid=false;
      try{
        valid=old.v===1&&old.book===book&&old.policy===policy&&old.day===day&&old.at===at&&old.start===start&&
          positive(old.at)&&dayOf(old.at)===day&&Number.isFinite(old.cash)&&old.cash>=0&&
          [old.fees,old.closed,old.wins,old.losses,old.signals,old.skipped,old.revision].every(n=>Number.isFinite(n)&&n>=0)&&
          [old.closed,old.wins,old.losses,old.signals,old.skipped,old.revision].every(Number.isSafeInteger)&&
          old.signals===old.closed+old.skipped+Number(!!(p||wait))&&
          old.wins+old.losses<=old.closed&&Array.isArray(old.trades)&&old.trades.length===Math.min(10,old.closed)&&
          old.trades.every(r=>r&&r.t_out<=at&&Number.isFinite(r.net)&&positive(r.fees))&&
          reconcile(old)&&
          (!p||p.t_in<=at&&dayOf(p.t_in)===day&&(p.peak===null||Number.isFinite(p.peak)))&&
          (!wait||validLeg(wait)&&positive(wait.at)&&wait.at<=at&&
            (p?wait.action==='sell'&&p.key===wait.key&&wait.at>=p.t_in:wait.action==='buy'));
      }catch{valid=false;}
      if(!valid){fail('Incompatible saved account · results withheld');return;}
      x=old;x.watch=null;
      // A checkpoint can preserve counts, never an unfinished price path. A
      // missing/invalid optional summary cannot disable a reconciled account.
      const prior=x.market, next=market(), last=prior?.last;
      const count=n=>Number.isSafeInteger(n)&&n>=0;
      if(prior&&positive(prior.since)&&prior.since<=at&&dayOf(prior.since)===day&&
         count(prior.episodes)&&count(prior.gaps)&&Object.keys(next.counts).every(k=>
           count(prior.counts?.[k])&&prior.counts[k]<=prior.episodes)&&
         (!prior.episodes?last===null:last&&Object.hasOwn(next.counts,last.kind)&&
           units(last.episode)&&last.episode<=prior.episodes&&positive(last.level)&&
           (last.side==='support'||last.side==='resistance')&&(last.fut===null||positive(last.fut))&&
           Number.isFinite(last.at)&&last.at>=prior.since&&last.at<=at&&typeof last.reason==='string'&&last.reason.length<=100)){
        next.since=prior.since;next.episodes=prior.episodes;next.gaps=prior.gaps;
        for(const k of Object.keys(next.counts))next.counts[k]=prior.counts[k];
        if(last)next.last={kind:last.kind,episode:last.episode,level:last.level,side:last.side,
          at:last.at,fut:last.fut,reason:last.reason};
      }
      x.market=next;
      if(!x.ended)interrupt(next.since?'Observer restarted':'Earlier market counts unavailable',true);
      else next.status='Session closed';
      if(p){p.net=null;p.markAt=null;p.bid=null;warn('Observer restarted during holding · coverage incomplete');}
      if(wait?.action==='buy')skip('Unfilled signal cancelled at restart',wait);
    }
    function fail(reason){
      frozen=true;
      if(x){x.disabled=true;x.warning=reason;x.why='Experiment stopped';}
    }
    function skip(why,signal){
      x.skipped++;x.why=why;
      event('skipped',{reason:why,signal});
      x.pending=null;
    }
    function price(s,p,after){
      const q=root.ApexSRPaper?.quote?root.ApexSRPaper.quote(s,p,after,x.cash):api.shadowQuote(s,p,after,x.cash);
      if(!q||q.why||!positive(q.price)||!units(q.qty)||p.qty&&q.qty!==p.qty||
         !freshReceipt(q.quoteAt,after,s.published_s)||!freshReceipt(q.depthAt,after,s.published_s))return null;
      return q;
    }
    function mark(m,kind,fut,reason){
      const a=x.market;
      if(!m.episode)m.episode=++a.episodes;
      a.counts[kind]++;
      a.last={kind,reason,at:x.at,episode:m.episode,level:m.level,side:m.side,fut};
    }
    function invalidate(m,reason,fut=null){
      if(m.episode)mark(m,'invalidation',fut,reason);
    }
    function interrupt(reason,restart=false){
      if(!interrupted&&(x.market.since!==null||restart)){
        x.market.gaps++;x.market.lastGap={at:x.at,reason};
        for(const m of sup)invalidate(m,reason);
        for(const m of res)invalidate(m,reason);
      }
      interrupted=true;sup.length=res.length=0;x.watch=null;
      x.market.status=reason;
    }
    // Cap unconfirmed levels at the existing five-minute reclaim horizon.
    // A break has its own deadline, fixed at its first observed crossing.
    function remember(list,z,sign,fut,t){
      const tested=z&&positive(z.level)&&Number.isInteger(z.strength)&&z.strength>=0&&
        z.strength<=100&&z.tested!==false&&(z.count===undefined||units(z.count))&&sign*(fut-z.level)>=0;
      let match=null;
      for(let i=list.length-1;i>=0;i--){
        const m=list[i];
        if(!m.brokeAt&&t-m.seen>RECLAIM){
          invalidate(m,'Tested level no longer current');list.splice(i,1);
        }else if(tested&&Math.abs(m.level-z.level)<=BAND)match=m;
      }
      if(!tested)return;
      // One visit per band. Neither a neighbouring quote nor a changing score
      // may move an open episode's reference line, restart its clock or rearm it.
      if(match){
        if(Math.abs(match.level-z.level)<=.5&&sign*(fut-match.level)>=0){
          match.seen=t;
          if(!match.brokeAt)match.strength=z.strength;
        }
        return;
      }
      // When the same band switches from support to resistance (or back),
      // resolve the existing visit before watching it from the other side.
      for(const other of sign>0?res:sup)
        if(Math.abs(other.level-z.level)<=BAND&&(other.brokeAt||t-other.seen<=RECLAIM))return;
      if(list.length>=KEEP){
        let old=0;
        for(let i=1;i<list.length;i++)if(list[i].seen<list[old].seen)old=i;
        invalidate(list[old],'Older level left the watch list');
        list.splice(old,1);
      }
      const d=sign*(fut-z.level);
      list.push({level:z.level,side:sign>0?'support':'resistance',strength:z.strength,seen:t,
        prev:d,armed:d>BAND,episode:0,touched:false,retest:false,brokeAt:0,extreme:0});
    }
    // Resolve a visit once, independently of whether this particular account
    // can trade it. A jump through the level does not manufacture a touch.
    function scan(list,sign,fut,t,point){
      for(let i=list.length-1;i>=0;i--){
        const m=list[i], d=sign*(fut-m.level);
        if(m.brokeAt){
          if(t-m.brokeAt>RECLAIM){
            if(d<0)mark(m,'acceptance',fut,'Still beyond the level after five minutes');
            else invalidate(m,'No return observed inside five minutes',fut);
            list.splice(i,1);continue;
          }
          if(d>=0){
            mark(m,'failedBreak',fut,'Break reversed within five minutes');
            mark(m,'reclaim',fut,'Back on the original side of the level');
            if(trap&&point&&m.strength>=min&&!hit.m){
              hit.m=m;hit.episode=m.episode;hit.sign=sign;hit.extreme=m.extreme;hit.brokeAt=m.brokeAt;
            }
            m.brokeAt=0;
          }else if(sign*(fut-m.extreme)<0)m.extreme=fut;
        }else if(m.extreme){
          // Keep the line disarmed even if another score arrives inside the
          // band. Another failed break requires a separate departure first.
          if(m.episode&&sign*(fut-m.extreme)<0){
            invalidate(m,'Price passed the failed break’s extreme',fut);
            m.episode=0;
          }
        }else if(d<=-BREAK){
          m.brokeAt=t;m.extreme=fut;m.armed=false;
          mark(m,'break',fut,'At least six points through the level');
        }else if(d<0)m.armed=false;
        else if(m.armed){
          if(!m.episode&&d<REARM&&d<m.prev)mark(m,'approach',fut,'Futures moved closer to the level');
          if(d<=BAND){
            if(!m.touched){
              mark(m,'touch',fut,'Futures entered the three-point band');
              if(m.retest)mark(m,'retest',fut,'Returned after moving 7.5 points clear');
              m.touched=true;
            }
            // A current weak level may strengthen in the band. A missed touch
            // cannot become a delayed entry when rankings resume.
            if(m.seen!==t||m.strength>=MODES.level.min){
              m.armed=false;
              if(!trap&&m.seen===t&&(!hit.m||m.strength>hit.m.strength)){
                hit.m=m;hit.episode=m.episode;hit.sign=sign;
              }
            }
          }
        }
        if(d>=REARM){
          if(m.touched&&!m.extreme)mark(m,'rejection',fut,'Moved 7.5 points clear after a touch');
          else if(m.episode&&!m.extreme)invalidate(m,'Turned away before testing the level',fut);
          if(m.touched||m.extreme)m.retest=true;
          m.armed=true;m.touched=false;m.episode=0;m.extreme=0;
        }
        m.prev=d;
        if(m.strength>=min&&(trap&&m.brokeAt||!m.extreme&&point)){
          const away=m.brokeAt?-1:Math.abs(d);                        // a broken level being watched comes first
          if(away<hit.gap){hit.gap=away;hit.near=m;hit.nearSign=sign;}
        }
      }
    }
    const gone=(p,fut)=>trap?dir(p)*(fut-p.extreme)<0:dir(p)*(fut-p.level)<=-BREAK;
    function request(reason){
      const p=x.pos;
      x.pending={key:p.key,strike:p.strike,expiry:p.expiry,rr:p.rr,level:p.level,strength:p.strength,side:p.side,
        score:p.score,quality:p.quality,fut:p.fut,line:p.line,...(trap?{extreme:p.extreme,breakAt:p.breakAt}:{}),
        action:'sell',at:x.at,reason};
      x.why='Sell pending · '+reason;event('sell trigger',x.pending);
    }
    function held(s,fut,usable,hh){
      const p=x.pos, t=x.at;
      p.net=null;p.markAt=null;p.bid=null;
      // The idea itself failed. Known from futures alone, so it never waits for an option quote.
      if(!x.pending&&fut!==null&&gone(p,fut))request(trap?'Break low or high passed':'Level broken');
      const ready=usable&&s.w0===p.expiry&&s.slice_limit===p.slice&&s.lot_size===p.lot;
      const pending=x.pending, q=ready?price(s,p,pending?pending.at:p.t_in):null;
      if(q){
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
        p.net=net;p.bid=q.price;p.markAt=Math.min(q.quoteAt,q.depthAt);
        if(p.peak===null||net>p.peak){p.peak=net;p.peakAt=t;p.high=q.price;}
        if(p.trough===null||net<p.trough){p.trough=net;p.troughAt=t;p.low=q.price;}
        const capital=p.entry*p.qty+p.buyFee;
        const reason=net>=capital*target/100?'Net target':net<=-capital*stop/100?'Net stop':
          p.peak>=capital*PEAK/100&&net<=p.peak/2?'Half of net peak returned':'';
        if(reason){request(reason);return;}
      }else if(!ready)warn('Position has missing or mismatched market data');
      else if(pending&&t-pending.at>5)warn('Exit delayed · full bid unavailable');
      if(!x.pending){
        const due=t-p.t_in>=hold?'Holding limit':hh>=(p.expiry===x.day?zeroFlat:flat)?'Session flatten':'';
        if(due){request(due);return;}
      }
      x.why=x.pending?'Sell pending · '+x.pending.reason:
        q?'Holding · marked at full-size bids':'Holding · waiting for full-size bids';
    }
    function observe(s,ranks,terminal){
      const t=s.published_s;
      if(!x||!positive(t)||t<=x.at||s.mode!=='live'||!(t>=dayStart&&t<dayStart+86400))return;
      if(x.disabled)frozen=true;
      const prev=x.at, stream=`${s.reconnects??''}/${s.blackout?.gaps_today??''}`;
      const gap=prev&&(t-prev>4.5||stream!==x.stream||expiry!==null&&expiry!==s.w0);
      expiry=s.w0;
      x.at=t;x.stream=stream;
      if(frozen)return;
      const hh=s.now.slice(11,16);
      if(!prev&&hh>=entry)warn('Started after the entry window opened · partial day');
      if(terminal){
        x.market.status='Session closed';
        if(x.pending?.action==='buy')skip('Session ended',x.pending);
        if(x.pos){x.pos.net=x.pos.markAt=x.pos.bid=null;warn('Unresolved holding at session close');}
        if(!x.ended){x.ended=true;x.watch=null;x.why=x.pos?'Closed with unpriced position':'Session closed';event('end',{});}
        return;
      }
      if(x.ended)return;
      const live=s.feed==='LIVE'&&!s.blackout?.on&&!s.conductor?.inputs?.paused&&Number.isFinite(s.health?.lag_s)&&
        Math.abs(s.health.lag_s)<=5&&s.w0>=x.day;
      const ok=live&&units(s.slice_limit)&&units(s.lot_size);
      if(gap)stamp=0;
      const fut=live&&!(s.fut_trade_stamp_s<stamp)?verifiedFuture(s):null;
      const row=ranks?.day===x.day&&ranks.expiry===s.w0&&ranks.last===t&&
        (ranks.mode===undefined||ranks.mode===s.mode)?ranks.rows?.[0]:null;
      const point=fut!==null&&row?.at===t&&row.fut===fut&&Number.isFinite(row.value)&&
        Math.abs(row.value)<=100&&positive(row.quality)&&row.quality<=1?row:null;
      hit.m=hit.near=null;hit.gap=Infinity;
      if(gap)interrupt('Stream, expiry or publication gap');
      if(fut===null)interrupt(live?'Missing or stale futures price':'Market data interrupted');
      else{
        interrupted=false;
        if(positive(s.fut_trade_stamp_s))stamp=s.fut_trade_stamp_s;
        x.market.since??=t;
        x.market.status=point?'Futures and S/R current':'Futures only · no current S/R reading';
        remember(sup,point?.support,1,fut,t);remember(res,point?.resistance,-1,fut,t);
        if(sup.length)scan(sup,1,fut,t,point);
        if(res.length)scan(res,-1,fut,t,point);
      }
      if(x.pos){
        if(gap||fut===null)warn('Observation gap while holding');
        if(x.watch)x.watch=null;
        held(s,fut,ok,hh);return;
      }
      const active=ok&&fut!==null&&hh>=entry&&hh<flat&&(s.w0!==x.day||hh<zeroEnd);
      const wait=x.pending;
      if(wait){
        const why=!active||gap||wait.expiry!==s.w0?'Signal interrupted or expired':
          fut!==null&&gone(wait,fut)?'Level gave way before a fill':
          t-wait.at>ASK_WAIT?'No fresh full-size ask within five seconds':'';
        if(why){skip(why,wait);return;}
        const q=price(s,wait,wait.at);
        if(!q){x.why='Buy pending · waiting for a new full-size ask';return;}
        const fee=cash(api.fees(q.qty,q.qty*q.price,true,s.slice_limit));
        if(q.qty%s.lot_size||q.qty*q.price+fee>x.cash+.00001){skip('Fee-funded quantity unavailable',wait);return;}
        const {action,at,reason,...leg}=wait;
        x.pos={...leg,qty:q.qty,entry:q.price,t_in:t,buyFee:fee,lot:s.lot_size,slice:s.slice_limit,
          net:null,bid:null,peak:null,trough:null,markAt:null,trigger:at,why:reason,buyQuote:q.quoteAt,buyDepth:q.depthAt};
        x.pending=null;x.watch=null;x.why='Bought · awaiting full-size bid';event('bought',{position:{...x.pos}});return;
      }
      const near=hit.near;
      if(!near){if(x.watch)x.watch=null;}
      else{
        const side=hit.nearSign>0?'support':'resistance', state=near.brokeAt?'broken':trap||near.armed?'ready':'close';
        const w=x.watch;
        if(!w||w.level!==near.level||w.side!==side||w.strength!==near.strength||w.state!==state)
          x.watch={level:near.level,side,strength:near.strength,state};
      }
      if(!active){
        x.why=!ok||fut===null?'Waiting for live market data':hh<entry?'Before the entry window':
          s.w0===x.day&&hh>=zeroEnd?'Expiry entry window ended':'Entry window ended';return;
      }
      const m=hit.m;
      if(!m){if(WINDOW.has(x.why))x.why=idle;return;}
      const up=hit.sign>0, side=up?'support':'resistance', score=Number(point.value.toFixed(2));
      const seen={level:m.level,strength:m.strength,side,score,quality:point.quality,fut:point.fut};
      x.signals++;
      if(agree&&(up?score:-score)<SCORE){skip('Score does not agree with the level',seen);return;}
      if(agree&&!(point.quality>=COVER)){skip('Coverage below 40%',seen);return;}
      const p={expiry:s.w0,strike:s.atm,rr:up?'CE':'PE',episode:hit.episode,...seen,
        line:trap?hit.extreme:m.level-(up?BREAK:-BREAK),...(trap?{extreme:hit.extreme,breakAt:hit.brokeAt}:{})};
      p.key=keyOf(p);
      if(!validLeg(p)){skip('Missing ATM contract or S/R reading',seen);return;}
      x.pending={...p,action:'buy',at:t,reason:trap?(up?'Support reclaimed after a break':'Resistance lost again after a break'):
        (up?'Futures came down to support':'Futures came up to resistance')};
      x.why='Buy pending · waiting for a new full-size ask';event('signal',x.pending);
    }
    return {reset,observe,fail,snapshot:()=>x,events:()=>events,logged:()=>{events=[];},
      active:()=>!!(x&&(x.pending||x.pos))};
  }
  root.ApexSRLevelBooks=Object.freeze({create,MODES,
    rules:Object.freeze({BAND,REARM,BREAK,RECLAIM,SCORE,COVER,ASK_WAIT,PEAK})});
})(window);
