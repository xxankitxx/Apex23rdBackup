// Read-only study of the lead account's actual all-in purchases. Every observed
// purchase has one disposition, including gaps and unpriced controls. No orders,
// portfolio, timers or inferred fills between publications.
((root)=>{
  'use strict';
  const num=Number.isFinite, positive=x=>num(x)&&x>0;
  const count=x=>Number.isSafeInteger(x)&&x>=0, units=x=>count(x)&&x>0;
  const money=x=>Math.round((x+Number.EPSILON)*100)/100;
  const matches=(a,b)=>num(a)&&num(b)&&Math.abs(a-b)<=.005001;
  const priced=x=>x==='sweep'||x==='touch';
  // Match evolution_accounts._runner (paid premium, before entry charges).
  const runner=(n,c)=>num(n)&&positive(c.entry)&&units(c.qty)?n>=.2*c.qty*c.entry-1e-7:null;
  const lifetime=3;    // Trigger publication, then the first later full bid within 3s.
  const protocol='lead-retention-v1';
  const counters=['opened','signalled','filled','matched','unchanged','unknown','estimated',
    'futuresPauses','segmented','segmentedFills'];
  const post=(stamp,t,after)=>positive(stamp)&&stamp>after+.00005&&stamp<=t&&t-stamp<=3;
  const sameBuy=(p,c)=>p.key===c.key&&p.t_in===c.t_in&&p.strike===c.strike&&p.rr===c.rr&&
    p.src===c.src&&(p.trigger_t??null)===(c.trigger_t??null)&&p.qty===c.qty&&p.lots===c.lots&&
    p.entry_bid===c.entryBid&&p.entry_ask===c.entryAsk&&
    p.true_fill===true&&p.fill_entry===c.entry&&p.buy_fee===c.buyFee&&p.fill_in===c.fillIn&&
    !p.unpriced&&!p.adjustment&&!p.unresolved;

  function future(s,last){
    const t=s.published_s,p=s.fut_trade_stamp_s,a=s.fut_trade_age_s,b=s.fut_age;
    return positive(s.fut_ltp)&&positive(p)&&p>=last&&p<=t&&t-p<=3&&
      num(a)&&a>=0&&a<=3&&num(b)&&b>=0&&b<=3&&Math.abs(t-p-a)<=.00051?s.fut_ltp:null;
  }
  function pressure(frame,c,t){
    const f=frame?.current;
    if(f?.at!==t||f.strike!==c.strike||f.side!==c.rr||
       f.expiry!=null&&f.expiry!==c.expiry||f.key!=null&&f.key!==c.key)return null;
    const row=Array.isArray(f.rows)&&f.rows.find(r=>r?.id==='flow');
    return row&&num(row.value)&&Math.abs(row.value)<=100&&positive(row.quality)&&row.quality<=1?
      money(row.value*row.quality):null;
  }

  function create(){
    const api=root.ApexResearch;
    const x={protocol,at:0,active:0,ended:false,status:'Waiting for a purchase'};
    for(const k of counters)x[k]=0;
    let h=null,through=0,stream=null;
    function costs(c,price){
      const charge=c.buyFee+api.fees(c.qty,c.qty*price,false,c.slice);
      return {fees:money(charge),net:money(c.qty*(price-c.entry)-charge)};
    }
    function open(s,p,rows,reason){
      const t=s.published_s;
      const {key,t_in,strike,rr,expiry,src,trigger_t,qty,lots,entry_bid:entryBid}=p;
      const c={id:String(t_in)+'/'+key,protocol,key,t_in,strike,rr,expiry,src,trigger_t:trigger_t??null,qty,lots,
        lot:s.lot_size,slice:s.slice_limit,instrument:p.id,cash:s.book?.capital_exact,
        entry:p.fill_entry,buyFee:p.buy_fee,fillIn:p.fill_in,entryBid,entryAsk:p.entry_ask};
      const basis=api.heldBasis(p,qty,c.slice);
      if(!sameBuy(p,c)||!units(c.lot)||!units(c.slice)||!units(qty)||!units(lots)||qty!==lots*c.lot||
        !positive(c.cash)||!count(c.instrument)||!units(strike)||strike%50||!['CE','PE'].includes(rr)||
        !positive(t_in)||t_in>t||trigger_t!=null&&(!positive(trigger_t)||trigger_t>t_in)||
        !src||expiry!==s.w0||key!==['NIFTY','OPT',expiry,strike,rr].join('|')||
        basis.kind!=='account'||basis.unpriced||!priced(c.fillIn)||basis.debit>c.cash+.005001||
        !matches(c.buyFee,api.fees(qty,qty*c.entry,true,c.slice))||!positive(entryBid)||
        !positive(p.entry_ask)||entryBid>p.entry_ask)reason||='Unverified purchase or cost';
      const start=future(s,0);
      if(!reason)c.friction=money(c.buyFee+api.fees(qty,qty*c.entry,false,c.slice)+qty*Math.max(0,c.entry-entryBid));
      h={c,start,stamp:start?s.fut_trade_stamp_s:0,best:0,noise:0,checks:0,unavailable:0,
        segmentStart:start?t:null,segmentPeak:null,segmentAt:null,
        peak:null,peakAt:null,invalid:reason,quoteAt:0,depthAt:0,futuresPauses:0,lastHeld:t};
      x.opened++;x.active=1;
      if(positive(t_in))through=Math.max(through,t_in);
      rows.push({kind:'protect_open',...c,observed:t,future:start,
        reason:reason||(!start?'Missing opening futures price':null)});
    }
    function receipt(s,c){
      if(!Array.isArray(s.trades))return null;
      // Exactly one receipt is required. A second match invalidates both
      // even when only one would have passed the cost checks below.
      let r;
      for(let i=0;i<s.trades.length;i++){
        if(!(i in s.trades))continue;
        const trade=s.trades[i];
        if(trade?.key!==c.key||trade.t_in!==c.t_in)continue;
        if(r)return null;
        r=trade;
      }
      if(!r||!sameBuy(r,c)||!priced(r.fill_out)||!positive(r.fill_exit)||
        !positive(r.t_out)||r.t_out<=h.lastHeld||r.t_out>s.published_s||
        r.exit_trigger_t!=null&&(!positive(r.exit_trigger_t)||r.exit_trigger_t<c.t_in||r.exit_trigger_t>r.t_out))
        return null;
      const fees=c.buyFee+api.fees(c.qty,c.qty*r.fill_exit,false,c.slice);
      if(!matches(fees,r.fees_rs)||!matches((r.fill_exit-c.entry)*c.qty-fees,r.net_rs)||
         !matches(c.cash+r.net_rs,r.capital_after))return null;
      return {t_out:r.t_out,sellTrigger:r.exit_trigger_t??r.t_out,exit:r.fill_exit,fees:r.fees_rs,
        baseNet:r.net_rs,fillOut:r.fill_out};
    }
    function finish(rows,s,problem=''){
      const {c,signal,fill,peak,peakAt,checks,unavailable}=h;
      const base=s?receipt(s,c):null;
      const estimated=c.fillIn!=='sweep'||!!base&&base.fillOut!=='sweep';
      const segmented=!!h.futuresPauses;
      const reason=problem||h.invalid||(!base?'Control receipt unavailable or changed':
        segmented&&!signal?'Interrupted futures path, no subsequent trigger':
        !checks?'No qualifying full bids':signal&&!fill?'No later full bid before control exit':
        fill&&fill.altOut>=base.sellTrigger?'Control exit already decided':'');
      const state=reason?'unknown':fill?'filled':'unchanged';
      const altNet=reason?null:fill?.altNet??base.baseNet;
      const baseRunner=runner(base?.baseNet,c),altRunner=runner(altNet,c);
      const delta=reason?null:money(altNet-base.baseNet);
      rows.push({kind:'protect_end',...c,...base,...fill,state,
        reason:reason||(fill?'First subsequent full bid':'No protection trigger'),
        estimated,altTrigger:signal??null,altNet,delta,peak,peakAt,checks,unavailable,
        futuresPauses:h.futuresPauses??0,firstPause:h.firstPause??null,segmented,
        segmentStart:h.segmentStart??null,segmentPeak:h.segmentPeak??null,segmentAt:h.segmentAt??null,
        baseRunner,peakRunner:runner(peak,c),altRunner,
        runnerLost:reason?null:baseRunner&&!altRunner});
      if(estimated)x.estimated++;
      if(segmented){x.segmented++;if(state==='filled')x.segmentedFills++;}
      x[state==='filled'?'matched':state]++;
      h=null;x.active=0;x.status=reason||'Purchase compared';
    }
    function observe(s,p,frame,heroes,rows){
      const c=h.c,t=s.published_s,stamp=s.fut_trade_stamp_s;
      h.lastHeld=t;
      if(h.invalid)return;
      if(!sameBuy(p,c)||p.id!==c.instrument||p.expiry!==c.expiry||s.book?.capital_exact!==c.cash)
        {h.invalid='Purchase changed';return;}
      if(h.signal&&!h.fill&&t-h.signal>lifetime){h.invalid='Full bid deadline expired';return;}
      if(p.pending||h.controlPending){
        // Once the lead has requested a sale this proposal can no longer
        // precede it, even if a later view omits the pending flag.
        h.controlPending=true;
        if(h.signal&&!h.fill)h.invalid='Control exit already pending';
        return;
      }
      const code=c.strike+c.rr;
      const map=heroes??root.ApexFlows.heroRows(s);
      // Off-band quotes require the exact expiry and independent depth. An
      // explicit rejection or changed instrument never earns that fallback.
      if(map.has(code)&&map.get(code)?.id!==c.instrument){h.invalid='Instrument unverified';return;}
      let move;
      if(!h.signal){
        const fut=future(s,h.stamp);
        if(!fut){
          // Never join two pieces of a path. Preserve the whole-trade bid
          // peak for reporting only, reset ALL decision memory, and wait for
          // independently dated prices strictly after the break.
          h.firstPause??=t;h.lastPause=t;
          h.start=h.previous=h.segmentStart=h.segmentAt=h.segmentPeak=null;
          h.best=h.noise=0;
          h.futuresPauses++;x.futuresPauses++;
        }else{
          h.stamp=stamp;
          if(!h.start){
            if(stamp>h.lastPause&&t-s.fut_age>h.lastPause){
              h.start=fut;h.segmentStart=t;
            }
          }else if(stamp>c.t_in){
            move=(c.rr==='CE'?1:-1)*(fut-h.start);
            h.best=Math.max(h.best,move);
          }
        }
      }
      if(p.stale||p.mark_stale){h.unavailable++;return;}
      const after=h.signal&&!h.fill?h.signal:c.t_in;
      const q=api.shadowQuote(s,p,after,0);
      if(!positive(q?.price)||q.why||q.qty!==c.qty||!post(q.quoteAt,t,after)||!post(q.depthAt,t,after)){
        h.unavailable++;return;
      }
      // Hero ages round to 100 microseconds. Neither clock may move
      // backwards and a repeated receipt may not manufacture a crossing.
      if(q.quoteAt<h.quoteAt-.0001||q.depthAt<h.depthAt-.0001){
        // An older ladder can appear after a newer, stand-alone top bid.
        // Never rewind the path or revoke an already priced exit.
        h.unavailable++;return;
      }
      if(q.quoteAt<=h.quoteAt+.0001&&q.depthAt<=h.depthAt+.0001)return;
      h.quoteAt=Math.max(h.quoteAt,q.quoteAt);h.depthAt=Math.max(h.depthAt,q.depthAt);
      const {net,fees}=costs(c,q.price);
      h.checks++;
      if(h.peak==null||net>h.peak){h.peak=net;h.peakAt=t;}
      // Keep measuring later peaks after filling for the runner-harm audit.
      // Never replace a fill even if a much better price appears later.
      if(h.signal){
        if(h.fill)return;
        h.fill={altTrigger:h.signal,altOut:t,altExit:q.price,altFees:fees,altNet:net,
          altSellQuote:q.quoteAt,altSellDepth:q.depthAt};
        x.filled++;
        rows.push({kind:'protect_fill',...c,...h.fill,segmented:!!h.futuresPauses});
        return;
      }
      // Same single hypothesis as execution234. Only prior changes inform
      // the noise allowance. Missing flow provides no extra tightening.
      if(!num(move)||h.lastPause&&Math.min(q.quoteAt,q.depthAt)<=h.segmentStart+.00005)return;
      if(h.segmentPeak==null||net>h.segmentPeak){h.segmentPeak=net;h.segmentAt=t;}
      if(h.segmentPeak>c.friction&&h.best>0&&move<h.best){
        const retrace=Math.min(1,(h.best-move)/h.best),flow=pressure(frame,c,t);
        const retain=.35+.35*retrace+.15*Math.max(0,-(flow??0)/100);
        const floor=money(Math.max(0,h.segmentPeak*retain-.25*h.noise));
        if(net<=floor){
          h.signal=t;x.signalled++;
          rows.push({kind:'protect_signal',...c,altTrigger:t,deadline:t+lifetime,
            peak:h.segmentPeak,peakAt:h.segmentAt,segmentPeak:h.segmentPeak,segmentAt:h.segmentAt,
            segmentStart:h.segmentStart,segmented:!!h.futuresPauses,allPeak:h.peak,
            bid:q.price,quote:q.quoteAt,depth:q.depthAt,
            net,move,bestMove:h.best,futAt:stamp,noise:h.noise,pressure:flow,retrace,retain,floor});
        }
      }
      if(num(h.previous))h.noise=.8*h.noise+.2*Math.abs(net-h.previous);
      h.previous=net;
    }
    function step(s,frame,terminal=false,sequenceBreak=false,heroes=null){
      const rows=[],t=s.published_s,p=s.pos,last=x.at;
      if(x.ended||!terminal&&t===last)return {rows,x};
      if(!positive(t)||t<=last){
        if(h)h.invalid||='Out-of-order publication';
        if(terminal){if(h)finish(rows,null,'Closed without receipt');x.ended=true;}
        return {rows,x};
      }
      x.at=t;
      const id=[s.now?.slice(0,10),s.w0,s.reconnects,s.blackout?.gaps_today,s.lot_size,s.slice_limit,s.champion].join('/');
      const broken=sequenceBreak||last>0&&(stream!==id||t-last>4.5);
      stream=id;
      const fault=broken?'Continuity break':!terminal&&(s.mode!=='live'||s.phase!=='CTS'||s.feed!=='LIVE'||
        s.champion!=='conductor'||s.conductor?.policy!=='pair'||s.conductor.fault||
        s.conductor.inputs?.paused||s.blackout?.on!==false||!count(s.blackout.gaps_today)||
        !count(s.reconnects)||!num(s.health?.lag_s)||Math.abs(s.health.lag_s)>5)?'Market data unavailable':'';
      if(h&&(fault||terminal||!p||p.key!==h.c.key||p.t_in!==h.c.t_in)){
        if(fault)h.invalid||=fault;
        if(terminal||!p||p.key!==h.c.key||p.t_in!==h.c.t_in)finish(rows,s);
      }
      if(terminal){x.ended=true;return {rows,x};}
      if(p&&!h&&!(positive(p.t_in)&&p.t_in<=through)){
        const started=(last?p.t_in>last:p.t_in===t)&&p.t_in<=t;
        open(s,p,rows,fault||(!started?'Purchase already in progress':''));
      }
      if(h){
        observe(s,p,frame,heroes,rows);
        x.status=h.invalid||(h.fill?'Alternative priced · waiting for control exit':
          h.signal?'Waiting for a later full bid':!h.start?'Waiting for a fresh futures reference':
          h.futuresPauses?'Fresh segment only · previous futures gap':'Tracking full-size sale values');
      }
      return {rows,x};
    }
    // Resume totals and invalidate the unfinished comparison exactly once.
    // A worker restart never carries a hypothetical position into the market.
    function checkpoint(){
      return {protocol,through,counts:counters.map(k=>x[k]),open:h?{...h.c}:null,
        coverage:h?{futuresPauses:h.futuresPauses,firstPause:h.firstPause??null}:null};
    }
    function resume(carry){
      if(!carry)return [];
      if(x.at||x.opened||carry.protocol!==protocol||!num(carry.through)||carry.through<0||
        !Array.isArray(carry.counts)||carry.counts.length!==counters.length||!carry.counts.every(count))
        throw Error('Invalid protection checkpoint');
      const c=carry.open;
      if(c&&(!positive(c.t_in)||c.t_in!==carry.through||c.id!==String(c.t_in)+'/'+c.key||
         c.protocol!==protocol))throw Error('Invalid open comparison');
      counters.forEach((k,i)=>x[k]=carry.counts[i]);
      if(x.opened!==x.matched+x.unchanged+x.unknown+Number(!!c)||x.estimated>x.opened||
        x.matched>x.filled||x.filled>x.signalled||x.signalled>x.opened||x.segmented>x.opened||
        x.segmentedFills>x.segmented||x.segmentedFills>x.matched)throw Error('Invalid protection counters');
      through=carry.through;
      const rows=[];
      if(c){
        const {firstPause,futuresPauses}=carry.coverage||{};
        if(!count(futuresPauses)||futuresPauses>x.futuresPauses||
          (futuresPauses?(!positive(firstPause)||firstPause<c.t_in):firstPause!==null))
          throw Error('Invalid protection coverage');
        h={c,peak:null,peakAt:null,checks:0,unavailable:0,firstPause,futuresPauses};
        finish(rows,null,'Worker restart');
      }
      return rows;
    }
    return {step,checkpoint,resume};
  }
  root.ApexExit253=Object.freeze({create});
})(window);
