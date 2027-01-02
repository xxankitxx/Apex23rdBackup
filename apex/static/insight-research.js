/* Session research. Reads only the already published time slice. All values are
 * diagnostics. No changes to position size, orders, or the six factor weights. */
(() => {
  'use strict';
  const ok=Number.isFinite, positive=x=>ok(x)&&x>0;
  // +x.toFixed(3) without printing and parsing the number again. The scaled value must be
  // clearly nearer one integer; a near tie or a huge number takes the old way.
  const price=x=>{
    if(!ok(x))return null;
    const r=x*1000,n=Math.round(r);
    return Math.abs(r-n)<.4999&&Math.abs(n)<1e11?(x===0?0:n/1000):+x.toFixed(3);
  };
  const age=(t,u,max)=>positive(u)&&t>=u&&t-u<=max;
  const id=(k,rr)=>k+'|'+rr;
  const contract=(s,h)=>'NIFTY|OPT|'+s.w0+'|'+h.strike+'|'+h.rr;
  const validQuote=h=>h&&positive(h.bid)&&h.ask>=h.bid&&positive(h.ask)&&ok(h.age_s)&&h.age_s>=0&&h.age_s<=3;
  const sign=rr=>rr==='CE'?1:-1;
  const requested=atm=>positive(atm)?[
    id(atm,'CE'),id(atm-50,'CE'),id(atm-100,'CE'),id(atm+50,'CE'),
    id(atm,'PE'),id(atm+50,'PE'),id(atm+100,'PE'),id(atm-50,'PE')]:[];
  const rights=['CE','PE'];
  const units=n=>Number.isSafeInteger(n)&&n>0;
  const freshContract=(s,h)=>validQuote(h)&&units(h.strike)&&h.strike%50===0&&rights.includes(h.rr)&&
    (h.expiry==null||h.expiry===s.w0)&&(h.key==null||h.key===contract(s,h));
  const wideSources=new WeakMap();
  function heroMap(s){
    const frame=window.observerInputs;
    if(frame && frame.state===s && frame.quotes)return frame.quotes;
    const byKey=new Map();
    // A wide observer frame can have hundreds of rejected keys. Leave
    // these in the validated input map instead of rebuilding each key
    // with a separator. heldQuote checks both maps before any fallback.
    const raw=window.ApexFlows?.heroRows?.(s);
    const wide=frame?.state===s && raw instanceof Map && raw.size>16;
    if(wide)wideSources.set(byKey,raw);
    // A wide immutable observer frame has already checked every row.
    // Keep the original map above to distinguish a rejection from absence.
    const source=wide && raw===frame.heroes && frame.heroActive || raw;
    for(const [leg,h] of source||[]){
      if(wide && h===null)continue;
      if(typeof leg!=='string'||!/^\d+(CE|PE)$/.test(leg))continue;
      byKey.set(leg.slice(0,-2)+'|'+leg.slice(-2),freshContract(s,h)?h:null);
    }
    if(frame && frame.state===s)frame.quotes=byKey;
    return byKey;
  }

  // Only a display horizon. Never block a trade or shorten the exchange session.
  function minutesLeft(s){
    const day=s.now?.slice(0,10);
    if(!day||!s.w0||s.w0<day||!positive(s.published_s))return null;
    const close=day===s.w0?(s.expiry_close||'15:30'):(s.fo_close||'15:45');
    const t=Date.parse(day+'T'+close+':00+05:30')/1000;
    return ok(t)?(t-s.published_s)/60:null;
  }
  const fees=(n,value,buy,slice)=>1.18*(20*Math.ceil(n/slice)+value*.0003563)+value*(buy ? .00003 : .0015);
  function total(a,i){
    let value=0;
    for(const row of a)value+=row[i];
    return value;
  }

  function sweep(ladder,n,buy){
    if(!Array.isArray(ladder)||!Number.isSafeInteger(n)||n<=0)return null;
    let left=n, money=0, last;
    for(let i=0,end=Math.min(ladder.length,5);i<end;i++){
      const row=ladder[i];
      if(!Array.isArray(row))return null;
      const [p,q]=row;
      if(!positive(p)||!Number.isSafeInteger(q)||q<=0||last!=null&&(buy?p<=last:p>=last))return null;
      const filled=Math.min(left,q);
      money+=filled*p; left-=filled;last=p;
      if(!left)return money/n;
    }
    return null;
  }
  // Partial walk of a displayed ladder. Unlike sweep(), also reports what the
  // visible levels fill when they cannot fill everything. Never invents depth.
  function walk(ladder,n,buy){
    if(!Array.isArray(ladder)||!ladder.length||!units(n))return null;
    let left=n,money=0,last,levels=0;
    for(let i=0,end=Math.min(ladder.length,5);i<end;i++){
      const row=ladder[i];
      if(!Array.isArray(row))return null;
      const [p,q]=row;
      if(!positive(p)||!units(q)||last!=null&&(buy?p<=last:p>=last))return null;
      const filled=Math.min(left,q);
      money+=filled*p;left-=filled;last=p;levels++;
      if(!left)break;
    }
    return {filled:n-left,left,money,levels,last,shown:Math.min(ladder.length,5)};
  }
  // Idea 3 (docs 181). Sale of the WHOLE quantity: the top quote alone
  // beside the visible ladder. Display only. Verdicts: 'top' the best bid
  // takes everything, 'sweep' the visible levels do, 'short' they do not,
  // 'unknown' the top is too small and no matching ladder is visible.
  function proceeds(bids,qty,slice,ladder){
    const out={qty:units(qty)?qty:null,verdict:'unknown',top:null,sweep:null,unfilled:null,walk:null};
    const leg=(n,money)=>{
      const f=units(slice)&&n>0?fees(n,money,false,slice):null;
      return {units:n,avg:n?price(money/n):null,gross:price(money),fees:f==null?null:price(f),
        net:f==null?null:price(money-f)};
    };
    if(!units(qty)||!Array.isArray(bids)||!Array.isArray(bids[0]))return out;
    const [p,q]=bids[0];
    if(!positive(p)||!units(q))return out;
    const n=Math.min(qty,q);
    out.top={...leg(n,n*p),price:p,shown:q,left:qty-n};
    if(n===qty){out.verdict='top';out.unfilled=0;out.walk=0;}
    if(!ladder)return out;
    const w=walk(bids,qty,false);
    if(!w)return out;
    out.sweep={...leg(w.filled,w.money),levels:w.levels,worst:w.last,left:w.left,shown:w.shown};
    out.unfilled=w.left;
    if(w.left)out.verdict='short';
    else{
      // Rupees given up against selling everything at the best bid.
      out.walk=price(qty*p-w.money);
      if(out.verdict!=='top')out.verdict='sweep';
    }
    return out;
  }

  // Mirror funded_buy's affordability rule. Prove depth for the upper
  // fee-funded quantity before reducing for a more expensive sweep. Never
  // report a smaller quantity because a required book is thin.
  function affordable(cash,lot,slice,asks){
    if(!positive(cash)||!units(lot)||!units(slice)||!positive(asks?.[0]?.[0]))return null;
    const top=asks[0][0];
    const fits=(n,px)=>positive(px)&&n*px+fees(n,n*px,true,slice)<=cash+1e-8;
    const maxLots=(limit,quote)=>{
      let lo=0,hi=limit+1;
      while(hi-lo>1){
        const mid=Math.floor((hi+lo)/2);
        if(fits(mid*lot,quote(mid*lot)))lo=mid;else hi=mid;
      }
      return lo;
    };
    const limit=Math.floor(cash/(lot*top)+1e-10);
    if(!Number.isSafeInteger(limit))return null;
    const hi=maxLots(limit,()=>top);
    if(!hi)return 0;
    const avg=sweep(asks,hi*lot,true);
    if(!positive(avg))return null;
    return fits(hi*lot,avg)?hi*lot:maxLots(hi,n=>sweep(asks,n,true))*lot;
  }

  function greek(s,h){
    return validQuote(h)&&ok(s.greek_age_s)&&s.greek_age_s>=0&&s.greek_age_s<=2&&
      ok(h.delta)&&ok(h.gamma)&&ok(h.theta)&&ok(h.vega)&&ok(h.iv)&&sign(h.rr)*h.delta>0&&
      Math.abs(h.delta)<=1&&h.gamma>=0&&h.vega>0&&h.iv>0&&h.theta<=0;
  }
  // Integrate the local delta slope only up to |delta|=1.
  function projected(delta,gamma,call,x,carry,vol){
    let d=x;
    if(gamma) {
      const bound=x>0?(call?1:0):(call?0:-1);
      const excess=delta+gamma*x-bound;
      if(Math.abs(excess)>0 && excess*x>0)d=(bound-delta)/gamma;
    }
    return delta*d+.5*gamma*d*d+(delta+gamma*d)*(x-d)+carry+vol;
  }
  function move(h,x,minutes,iv){
    return projected(h.delta,h.gamma,h.rr==='CE',x,h.theta*(375/1440)*minutes,h.vega*iv);
  }
  function required(h,cost,minutes,iv){
    const {delta,gamma,rr}=h,dir=sign(rr),carry=h.theta*(375/1440)*minutes,vol=h.vega*iv;
    if(projected(delta,gamma,rr==='CE',dir*0,carry,vol)>=cost)return 0;
    if(projected(delta,gamma,rr==='CE',dir*200,carry,vol)<cost)return null;
    return bisect(delta,gamma,dir,carry,vol,cost,0,200,15);
  }
  function bisect(delta,gamma,dir,carry,vol,cost,lo,hi,steps){
    for(let i=0;i<steps;i++){
      const m=(lo+hi)/2;
      if(projected(delta,gamma,dir===1,dir*m,carry,vol)>=cost)hi=m;else lo=m;
    }
    return Math.ceil(hi*10)/10;
  }
  // The template definitions never contain a price or leave this closure.
  // Positive quantities close on the bid, negative quantities on the ask.
  const scenarioLegs=[];
  const scenarioTemplates=Object.entries({
      'Short call':[[0,'CE',-1]],'Short put':[[0,'PE',-1]],
      'Straddle':[[0,'CE',-1],[0,'PE',-1]],
      'Strangle':[[-1,'PE',-1],[1,'CE',-1]],
      'Call credit spread':[[0,'CE',-1],[1,'CE',1]],
      'Put credit spread':[[0,'PE',-1],[-1,'PE',1]],
      'Iron condor':[[-2,'PE',1],[-1,'PE',-1],[1,'CE',-1],[2,'CE',1]],
      'Iron butterfly':[[-1,'PE',1],[0,'PE',-1],[0,'CE',-1],[1,'CE',1]],
      'Call ratio 1×2':[[0,'CE',1],[1,'CE',-2]],
      'Put ratio 1×2':[[0,'PE',1],[-1,'PE',-2]],
      'Asymmetric short strangle':[[0,'PE',-1],[2,'CE',-1]],
      'Delta-hedged straddle':[[0,'CE',-1],[0,'PE',-1]]
  }).map(([name,list])=>{
    const protectedSpread=/credit spread|condor|butterfly/.test(name);
    const parts=list.map(([step,rr,n])=>{
      let slot=scenarioLegs.findIndex(v=>v.step===step&&v.rr===rr);
      if(slot<0)slot=scenarioLegs.push({step,rr})-1;
      const hedge=protectedSpread&&n<0?list.findIndex(v=>v[1]===rr&&v[2]>0):-1;
      return {slot,n,hedge};
    });
    return {name,parts,protectedSpread};
  });
  function scenarios(s,byKey,ctx,old){
    return projectScenarios(s,byKey,ctx,old,minutesLeft(s));
  }
  function projectScenarios(s,byKey,ctx,old,remaining){
    const at=s.atm,horizon=remaining!=null&&remaining>=5;
    // The futures move already observed over the last minute, or null.
    const last=positive(s.fut_ltp)&&ok(s.fut_trade_age_s)&&s.fut_trade_age_s>=0&&s.fut_trade_age_s<=3?s.fut_ltp:null;
    const moved=last!=null&&positive(old?.px)&&old.t<=s.published_s?price(last-old.px):null;
    const shifts=[-100,-50,50,100], result=[],losses=[0,0,0,0],observed=[0,0,0,0];
    // Match the observed move to the nearest 50-point column once.
    const column=moved==null||Math.abs(moved)<5?null:shifts.indexOf(moved>0?50:-50);
    const exposed=[];
    let complete=0;
    // The Greek projection belongs to the contract, not the template.
    // A long closes on the bid, a short on the ask. Clamp each separately
    // even when they use the same unrounded move in this publication.
    const projected=scenarioLegs.map(({step,rr})=>{
      const k=id(at+50*step,rr),h=byKey.get(k);
      if(!horizon||!greek(s,h))return {k};
      const bid=[],ask=[];
      for(const x of shifts){
        const change=move(h,x,5,1);
        bid.push(Math.max(-h.bid,change));
        ask.push(Math.max(-h.ask,change));
      }
      return {k,h,bid,ask};
    });
    for(const {name,parts,protectedSpread} of scenarioTemplates){
      let covered=horizon,net=0;
      const legs=[];
      for(const {slot,n} of parts){
        const {k,h}=projected[slot];
        legs.push([k,n]);
        if(!h)covered=false;
        else net+=n*h.delta;
      }
      if(!covered)net=null;
      const pnl=shifts.map((x,i)=>{
        if(!covered)return null;
        let change=0;
        for(const {slot,n} of parts){
          const leg=projected[slot],delta=n>0?leg.bid[i]:leg.ask[i];
          if(!ok(delta))return null;
          change+=n*delta;
        }
        // Independent local expansions can invert a protected spread.
        // Allow the observed spread uncertainty, never extrapolate beyond it.
        if(protectedSpread)for(const {slot,hedge} of parts)if(hedge>=0){
          const first=projected[slot],second=projected[parts[hedge].slot];
          const h=first.h,long=second.h,px=h.ask+first.ask[i],lx=long.bid+second.bid[i];
          const uncertainty=h.ask-h.bid+long.ask-long.bid;
          if(px-lx < -uncertainty || px-lx>Math.abs(long.strike-h.strike)+uncertainty)return null;
        }
        const value=price(change-(name==='Delta-hedged straddle'?x*net:0));
        if(ok(value)){observed[i]++;if(value<0)losses[i]++;}
        return value;
      });
      if(pnl.every(ok))complete++;
      if(column!=null&&ok(pnl[column])&&pnl[column]<0)exposed.push(name);
      result.push({name,pnl,legs,
        initialDelta:price(net),why:!horizon?'Five minutes exceed session or expiry':!covered?'Missing fresh leg':
          pnl.some(x=>x==null)?'Projection outside spread bounds':null});
    }
    // An outright calendar needs a second live maturity. Use only the
    // short-leg mark with the *observed* matched farther leg over 60s.
    // Which templates lose if the move already seen extends to the nearest
    // 50-point column. A projection from templates, never an observed position.
    return {at,shifts,result,losses,observed,n:complete,horizon,
      moved,column,exposed,basis:'Hypothetical templates · no seller position is observed'};
  }
  // docs/183 C-02. What the held quantity cost, and on whose price.
  // On a true-fill day the published position carries the account's own
  // average price (fill_entry) and the buy charge it booked (buy_fee, rupees)
  // beside `entry`, which stays the SOURCE book's reference price. The debit
  // is then fill_entry × qty + buy_fee: the paid price and the booked charge,
  // each exactly once. Without a true fill the older estimate is kept and
  // named as one. A true fill whose price or charge is not published stays
  // unknown. No estimate is put in its place.
  // Docs 195. The average sale price, for the WHOLE quantity, that gives back exactly what was paid: the purchase, its
  // charge and the charge of selling. That charge is a fixed part and a share of the sale, both read from fees().
  function evenPrice(debit,qty,slice){
    if(!positive(debit)||!units(qty)||!units(slice))return null;
    const fixed=fees(qty,0,false,slice),share=(fees(qty,1e6,false,slice)-fixed)/1e6;
    return (debit+fixed)/(qty*(1-share));
  }
  const SOURCE_BASIS='basis: source reference price, modelled charges · estimate, not the account’s own fill';
  const fillWords={sweep:'order-book sweep',touch:'best ask',ltp:'source print · unpriced'};
  // Parenthesized function expressions let V8 prepare first-fill code
  // at setup. No function is called and no market state is created here.
  const heldBasis=(function heldBasis(p,qty,slice){
    const src=positive(p?.entry)?p.entry:null,fine=units(qty)&&units(slice);
    const out={kind:'unknown',basis:'basis: unknown · held quantity or fill unavailable',entry:null,buyFee:null,debit:null,
      sourceEntry:src,sourceDebit:fine&&src!=null?src*qty+fees(qty,src*qty,true,slice):null,
      trueFill:p?.true_fill===true,fillIn:typeof p?.fill_in==='string'?p.fill_in:null,unpriced:false,estimate:true,
      why:'Held quantity or fill unavailable'};
    if(!p||!fine)return out;
    if(p.true_fill===true){
      if(!positive(p.fill_entry)||!ok(p.buy_fee)||p.buy_fee<0){
        out.basis='basis: unknown · account fill price or buy charge not published · no estimate substituted';
        out.why='Account fill price or buy charge not published';
        return out;
      }
      out.kind='account';out.entry=p.fill_entry;out.buyFee=p.buy_fee;
      out.debit=p.fill_entry*qty+p.buy_fee;
      out.unpriced=p.fill_in==='ltp'||p.unpriced===true;
      out.even=out.unpriced?null:evenPrice(out.debit,qty,slice);
      out.estimate=out.unpriced||p.fill_in!=='sweep';out.why=null;
      out.basis='basis: account fill ('+(fillWords[p.fill_in]||'method not stated')+
        ')'+(p.fill_in==='sweep'?'':' · estimated')+', buy charge as booked, modelled sell charges';
      return out;
    }
    if(src==null)return out;
    out.kind='source';out.entry=src;out.buyFee=out.sourceDebit-src*qty;
    out.debit=out.sourceDebit;out.why=null;out.basis=SOURCE_BASIS;
    return out;
  });
  // Profit for selling `qty` for `gross` rupees with `sellFees` modelled
  // charges. Proceeds stay separate from profit. netRs is null unless the
  // basis is known. sourceRs is the source book's points on the account's
  // quantity with no charges: the figure the engine's source P&L shows.
  const heldResult=(function heldResult(hb,qty,gross,sellFees){
    const known=hb&&ok(gross)&&ok(sellFees),net=known&&hb.debit!=null?gross-sellFees-hb.debit:null;
    const srcNet=known&&hb.sourceDebit!=null?gross-sellFees-hb.sourceDebit:null;
    return {basis:hb?.basis??null,basisKind:hb?.kind??null,proceeds:known?price(gross):null,sellFees:known?price(sellFees):null,
      proceedsNet:known?price(gross-sellFees):null,debit:price(hb?.debit),buyFee:price(hb?.buyFee),even:price(hb?.even),
      netRs:price(net),netPct:net==null?null:price(100*net/hb.debit),
      sourceBuy:price(hb?.sourceEntry),sourceRs:known&&hb.sourceEntry!=null&&units(qty)?price(gross-hb.sourceEntry*qty):null,
      sourceNetRs:price(srcNet),sourceNetPct:srcNet==null?null:price(100*srcNet/hb.sourceDebit),
      trueFill:!!hb?.trueFill,fillIn:hb?.fillIn??null,unpriced:!!hb?.unpriced};
  });
  // Cost-to-target context that needs no grade: one lot bought at the
  // displayed ask and sold at the displayed bid, or the held fill itself.
  function costContext(s,byKey,keys){
    return costRows(s,byKey,keys);
  }
  function costRows(s,byKey,keys,pricing){
    const remaining=pricing?pricing.remaining:minutesLeft(s),lot=s.lot_size,slice=s.slice_limit,p=s.pos;
    return keys.map(k=>{
      const h=byKey.get(k);
      if(!h)return {k,why:'No unique fresh quote'};
      if(!units(lot)||!units(slice))return {k,why:'Lot or order slice size unavailable'};
      const held=p&&id(p.strike,p.rr)===k;
      const qty=held?p.qty:lot,hb=held?pricing?.basis??heldBasis(p,qty,slice):null,entry=held?hb.entry:h.ask;
      // A true fill with no published price is unknown. The source price is shown beside it, never in its place.
      if(held&&hb.kind==='unknown'&&hb.trueFill)
        return {k,qty:units(qty)?qty:null,held:true,buy:null,bid:price(h.bid),nowPct:null,basis:hb.basis,basisKind:'unknown',
          sourceBuy:price(hb.sourceEntry),why:hb.why};
      if(!units(qty)||!positive(entry))return {k,why:'Held quantity or fill unavailable'};
      const debit=held?hb.debit:entry*qty+fees(qty,entry*qty,true,slice);
      // Each displayed-bid row has one price and one quantity. Use its
      // exact proceeds and fee for both cost bases, never for the depth sweep.
      const gross=h.bid*qty,fee=fees(qty,gross,false,slice);
      const row={k,qty,buy:price(entry),bid:price(h.bid),held:!!held,
        nowPct:price((gross-fee-debit)/debit*100),
        basis:held?hb.basis:'basis: one lot at the displayed ask, modelled charges',basisKind:held?hb.kind:'hypothetical',
        debit:price(debit),proceeds:price(gross),sellFees:price(fee)};
      if(held){
        row.sourceBuy=price(hb.sourceEntry);row.trueFill=hb.trueFill;row.fillIn=hb.fillIn;row.unpriced=hb.unpriced;
        row.sourceNowPct=hb.sourceDebit==null?null:price((gross-fee-hb.sourceDebit)/hb.sourceDebit*100);
      }
      if(remaining==null||remaining<5){row.why='Five minutes exceed session or expiry';return row;}
      if(!greek(s,h)){row.why='Need current Greeks';return row;}
      // The cost row always compares the displayed bid. The separate
      // full-size sweep can share its six projections only when the
      // unrounded execution price and this exact quote coincide.
      row.needs=held&&pricing?.targetQuote===h?pricing.targets.map(r=>r.slice()):
        targets(h,debit,qty,slice,h.bid);
      row.why=null;
      return row;
    });
  }
  function targets(h,debit,qty,slice,bid){
    const fixed=fees(qty,0,false,slice);
    // All six searches start at 0, 200 and the same midpoint. IV is
    // added last in projected(), so share only the part before that
    // addition. Keep all 15 midpoint comparisons and the same rounding.
    const {delta,gamma,rr,vega}=h,dir=sign(rr),carry=h.theta*(375/1440)*5;
    const low=projected(delta,gamma,dir===1,dir*0,carry,0);
    const high=projected(delta,gamma,dir===1,dir*200,carry,0);
    const half=projected(delta,gamma,dir===1,dir*100,carry,0);
    const search=(cost,vol)=>{
      if(low+vol>=cost)return 0;
      if(high+vol<cost)return null;
      const upper=half+vol>=cost;
      return bisect(delta,gamma,dir,carry,vol,cost,upper?0:100,upper?100:200,14);
    };
    const out=[];
    for(let p=10;p<=30;p+=10){
      const cost=((debit*(1+p/100)+fixed)/qty)/(1-1.18*.0003563-.0015)-bid;
      // The two IV cases often follow the same first few bisections.
      // Compare each independently, including the original addition of
      // the IV adjustment. Never move that adjustment across the inequality.
      const upper=half>=cost;
      if(!(h.iv>1 && low<cost && low-vega<cost && high>=cost && high-vega>=cost &&
          upper===(half-vega>=cost))){
        out.push([p,search(cost,0),h.iv>1?search(cost,-vega):null]);
        continue;
      }
      let lo=upper?0:100,hi=upper?100:200;
      for(let left=13;left>=0;left--){
        const m=(lo+hi)/2,v=projected(delta,gamma,dir===1,dir*m,carry,0);
        const base=v>=cost,adverse=v-vega>=cost;
        if(base!==adverse){
          out.push([p,bisect(delta,gamma,dir,carry,0,cost,base?lo:m,base?m:hi,left),
            bisect(delta,gamma,dir,carry,-vega,cost,adverse?lo:m,adverse?m:hi,left)]);
          break;
        }
        if(base)hi=m;else lo=m;
        if(!left){
          const value=Math.ceil(hi*10)/10;
          out.push([p,value,value]);
        }
      }
    }
    return out;
  }
  // One row per contract for field OI against its own quote over the same
  // minute. Classes are readings consistent with the two changes. Display
  // only: the REST poll change is scored once, in the open-interest factor.
  const oiNames={'1,1':'Long build-up','1,-1':'Short build-up','-1,1':'Short covering','-1,-1':'Long unwinding'};
  function writers(s,c,old,px){
    const t=s.published_s,rows=[];
    const previous=old?.oi?.[s.w0];
    if(!previous)return rows;
    const move=positive(px)&&positive(old?.px)?px-old.px:null;
    const good=(q,at,made)=>Array.isArray(q)&&positive(q[0])&&ok(q[1])&&q[1]>=q[0]&&age(at,q[2],3)&&q[2]<=made;
    for(const [k,v] of Object.entries(c?.oi?.[s.w0]||{})){
      const before=previous[k];
      if(!before||!validOI(v,t,c.made)||!validOI(before,old.t,old.made)||v[1]<=before[1]||v[0]===before[0])continue;
      const then=historyTerm(old,s.w0,k),now=c.terms?.[s.w0]?.[k],rr=k.slice(-2),d=v[0]-before[0];
      const quoted=good(now,t,c.made)&&good(then,old.t,old.made)&&
        Math.abs(now[2]-v[1])<=2&&Math.abs(then[2]-before[1])<=2;
      const row={k,oi:d,pct:price(100*d/before[0]),at:v[1],from:before[1],mid:null,through:null,
        cls:(d>0?'OI up':'OI down')+' · no matched quote',checks:null,of:null,cover:null,volume:null,
        move:price(move),scored:false};
      if(quoted){
        const mid=((now[0]+now[1])-(then[0]+then[1]))/2,noise=(now[1]-now[0]+then[1]-then[0])/4+.05;
        const prem=mid>noise?1:mid< -noise?-1:0;
        row.mid=price(mid);
        row.through=now[0]>then[1]?'ask':now[1]<then[0]?'bid':null;
        row.cls=prem?oiNames[Math.sign(d)+','+prem]:(d>0?'OI up':'OI down')+' · premium flat';
        const a=c.depth?.[k],b=historyBook(old.depth,k);
        if(ok(a?.volume)&&ok(b?.volume)&&a.volume>=b.volume&&a.stamp>b.stamp)row.volume=a.volume-b.volume;
        if(d<0){
          const tests=[true,row.through==='ask',move==null?null:move*sign(rr)>=5,row.volume==null?null:row.volume>0];
          row.checks=tests.filter(x=>x===true).length;row.of=tests.length;
          row.cover=prem<0?'conflict':row.checks>=3&&prem>0?'plausible':'weak';
          if(row.through==='ask')row.bid=price(now[0]-then[1]);
        }
      }
      rows.push(row);
    }
    rows.sort((x,y)=>Math.abs(y.oi)-Math.abs(x.oi));
    return rows;
  }
  // Both clocks are needed. A print, quote receipt and ladder are distinct.
  const aligned=(d,t,made=t,limit=3)=>d&&age(t,d.stamp,limit)&&age(t,d.received,limit)&&d.received<=made&&d.stamp<=made;
  // A queue event also needs order counts. A sale estimate only needs
  // the prices and sizes. Never reject the latter on a count alone.
  function ladderOK(book,buy,sums){
    if(!Array.isArray(book)||book.length<1||book.length>5)return false;
    let size=0,orders=0;
    for(let i=0;i<book.length;i++){
      const r=book[i];
      if(!Array.isArray(r)||!positive(r[0])||!units(r[1])||
          i&&!(buy?r[0]>book[i-1][0]:r[0]<book[i-1][0]))return false;
      if(sums){
        if(!Number.isSafeInteger(r[2])||r[2]<0)return false;
        size+=r[1];orders+=r[2];
      }
    }
    if(sums){
      if(buy){sums.askSize=size;sums.askOrders=orders;}
      else{sums.bidSize=size;sums.bidOrders=orders;}
    }
    return true;
  }
  // Only the detached observer owns an immutable frame. Its flow reader
  // and journal have independent event histories, but see the same source
  // ladders. Share only validated totals for the exact depth object.
  // Each caller still checks both clocks and its own quote and size.
  function eventDepth(d,verified){
    const known=verified?.get(d);
    if(known)return known;
    const sums={bidSize:0,askSize:0,bidOrders:0,askOrders:0};
    if(!ladderOK(d.bids,false,sums)||!ladderOK(d.asks,true,sums)||d.asks[0][0]<d.bids[0][0])return null;
    if(verified)verified.set(d,sums);
    return sums;
  }
  function matchesDepth(depth,t,made,h,limit=3){
    if(!aligned(depth,t,made,limit))return false;
    const frame=window.observerInputs;
    if(!(frame?.state?.published_s===t&&frame.verifiedDepth?.has(depth))&&
       (!ladderOK(depth.asks,true)||!ladderOK(depth.bids,false)||depth.asks[0][0]<depth.bids[0][0]))return false;
    return !(Math.abs(depth.asks[0][0]-h.ask)>.011||Math.abs(depth.bids[0][0]-h.bid)>.011);
  }
  function capped(book,quote,depth){
    if(quote!==undefined&&!units(quote)||depth!==undefined&&!units(depth))return null;
    const n=Math.min(book[0][1],quote??Infinity,depth??Infinity);
    return n===book[0][1]?book:[[book[0][0],n],...book.slice(1)];
  }
  // The same bid-side tests as priceCandidate, without its entry, cash or
  // projection logic. A ladder is used only if it matches the current quote.
  function bidLadder(s,h,depth,made=s.published_s,qty){
    const t=s.published_s;
    if(!freshContract(s,h))return {why:'No unique fresh quote'};
    const heroAt=t-h.age_s,depthAt=ok(h.depth_age_s)?t-h.depth_age_s:null;
    const matching=age(t,depthAt,3)&&positive(h.depth_bid)&&Math.abs(h.depth_bid-h.bid)<=.011&&units(h.depth_bqty);
    const top=!h.offBand&&matching&&units(h.bqty)?[[h.depth_bid,Math.min(h.bqty,h.depth_bqty)]]:null;
    const one=why=>({why,top,quoteAt:top?heroAt:null,depthAt:top?depthAt:null});
    if(!depth)return one('Five-level ladder not visible for this contract');
    if(!matchesDepth(depth,t,made,h))return one('Ladder missing, stale or changed');
    if(depthAt!=null&&depthAt>=depth.stamp-.00005&&!matching)return one('Newer depth differs from quote');
    if(!h.offBand&&!units(h.bqty))return one('Displayed quantity unavailable');
    const bids=capped(depth.bids,h.bqty,matching?h.depth_bqty:undefined);
    if(!bids)return one('Displayed quantity changed or invalid');
    // A newer, smaller top cannot borrow the lower levels of an older ladder.
    if((heroAt>depth.received+.00005&&h.bqty<depth.bids[0][1]||
        depthAt>depth.stamp+.00005&&h.depth_bqty<depth.bids[0][1])&&units(qty)&&bids[0][1]<qty)
      return one('Top size fell · waiting for an updated ladder');
    return {bids,top,quoteAt:Math.min(heroAt,depth.received),depthAt:depth.stamp};
  }
  function exitView(s,h,qty,depth,made,after){
    const none=why=>({...proceeds(null,qty,null,false),why,source:null});
    if(!h)return none('No unique fresh quote');
    if(!units(qty))return none('No full quantity to compare');
    const lad=bidLadder(s,h,depth,made,qty);
    const bids=lad.bids||lad.top;
    if(!bids)return none(lad.why||'No matching fresh bid and depth size');
    if(after!=null&&(!positive(after)||lad.quoteAt<after||lad.depthAt<after))
      return none('Waiting for a post-fill quote and depth');
    return {...proceeds(bids,qty,s.slice_limit,!!lad.bids),why:lad.bids?null:lad.why,
      basis:'Sale proceeds at displayed bids after modelled sell charges · not profit',source:lad.bids?'Observer ladder':'Engine top bid',levels:lad.bids?Math.min(lad.bids.length,5):1,
      quoteAt:lad.quoteAt,depthAt:lad.depthAt,validUntil:Math.min(lad.quoteAt,lad.depthAt)+3};
  }

  function priceCandidate(s,h,a,depth,wall,stress,made=s.published_s,term){
    return priceRow(s,h,a,depth,wall,stress,made,term);
  }
  function priceRow(s,h,a,depth,wall,stress,made=s.published_s,term,pricing){
    const k=id(h.strike,h.rr),t=s.published_s,held=s.pos,ix=h.rr==='CE'?2:1;
    if(!a||!freshContract(s,h)||a.at!==undefined&&a.at!==t||a.side!=null&&a.side!==h.rr||
       a.strike!=null&&a.strike!==h.strike)
      return {k,why:'Need current quote and reading for this contract'};
    if(held&&(held.key!==contract(s,h)||held.strike!==h.strike||held.rr!==h.rr||held.qty!==a.qty||
        held.unresolved||held.adjustment||held.mark_stale||held.expiry!=null&&held.expiry!==s.w0||
        held.id!=null&&(!Number.isSafeInteger(held.id)||held.id<0||!h.offBand&&held.id!==h.id)||
        !positive(held.entry)||!positive(held.t_in)||held.t_in>t||
        held.trigger_t!=null&&(!positive(held.trigger_t)||held.trigger_t>held.t_in)))
      return {k,why:'Holding identity or fill invalid'};
    const cand={k,q:a?.qty??null,coverage:price(a?.coverage),net:a?.coverage?price(a.net):null,
      flow:price(a?.rows?.[2]?.value),grade:a?.score==null?null:(a.strictGrade??a.grade),confirmed:a?.pending===false &&
        (a.rows?.[0]?.setup ? a.rows[0].setup.qualified===true : a.rows?.[0]?.confirmation!==-1),
      wing:price(a?.rows?.[5]?.value),rank:null,stress:stress.observed?.[ix]?stress.losses[ix]:null,
      offBand:h.offBand===true};
    // This candidate belongs to one row. Finish it in place, including
    // partial estimates carried with an unavailable projection.
    const finish=why=>{cand.why=why;return cand;};
    if(!Number.isSafeInteger(s.lot_size)||s.lot_size<=0)return finish('Lot size unavailable');
    if(!Number.isSafeInteger(a.qty)||a.qty<=0||a.qty%s.lot_size)return finish('Need a valid all-in lot quantity');
    if(!Number.isSafeInteger(s.slice_limit)||s.slice_limit<=0)
      return finish('Quantity '+a.qty+' known · order slice limit unavailable for cost estimates');
    const heroAt=t-h.age_s;
    const depthAt=ok(h.depth_age_s)?t-h.depth_age_s:null;
    const matching=age(t,depthAt,3)&&positive(h.depth_bid)&&Math.abs(h.depth_bid-h.bid)<=.011&&units(h.depth_bqty);
    const qty=a.qty;
    let bids,asks;
    // The engine independently publishes a one-level bid and its own
    // receipt. This can cover an entire holding, never a hypothetical buy.
    if(depth===undefined&&held&&!h.offBand&&held.id!=null&&matching&&units(h.bqty)&&
       Math.min(h.bqty,h.depth_bqty)>=qty&&(!term||term[2]<heroAt||
       (term[2]<=made&&positive(term[0])&&positive(term[1])&&
        Math.abs(term[0]-h.bid)<=.011&&Math.abs(term[1]-h.ask)<=.011))){
      bids=[[h.depth_bid,Math.min(h.bqty,h.depth_bqty)]];
      cand.quoteAt=heroAt;cand.depthAt=depthAt;
      cand.source='Engine top bid';
    }else{
      if(!matchesDepth(depth,t,made,h))return finish('Depth missing, stale or changed');
      // Engine ages are rounded to 0.0001 s. A newer top cannot borrow the
      // lower levels of an earlier, larger ladder to complete a sweep.
      if(depthAt!=null&&depthAt>=depth.stamp-.00005&&!matching)return finish('Newer depth differs from quote');
      if(!h.offBand&&(!units(h.bqty)||!held&&!units(h.aqty)))return finish('Displayed quantity unavailable');
      bids=capped(depth.bids,h.bqty,matching?h.depth_bqty:undefined);
      if(!held)asks=capped(depth.asks,h.aqty);
      if(!bids||!held&&!asks)return finish('Displayed quantity changed or invalid');
      if((heroAt>depth.received+.00005&&h.bqty<depth.bids[0][1]||
          depthAt>depth.stamp+.00005&&h.depth_bqty<depth.bids[0][1])&&bids[0][1]<qty||
          !held&&heroAt>depth.received+.00005&&h.aqty<depth.asks[0][1]&&asks[0][1]<qty)
        return finish('Top size fell · waiting for an updated ladder');
      cand.quoteAt=Math.min(heroAt,depth.received);cand.depthAt=depth.stamp;
      cand.source='Observer ladder';
    }
    cand.validUntil=Math.min(cand.quoteAt,cand.depthAt)+3;
    if(held&&(cand.quoteAt<held.t_in||cand.depthAt<held.t_in))return finish('Waiting for post-fill quote and depth');
    cand.topQty=bids[0][1];cand.topBid=bids[0][0];
    const exact=s.book?.capital_exact!==undefined;
    const cash=exact?s.book.capital_exact:s.book?.capital;
    if(held)cand.cashBasis='Paper entry';
    else{
      cand.cashBasis=!positive(cash)?'Missing paper cash':exact?'Paper cash':'Rounded paper cash';
      cand.fundedQty=affordable(cash,s.lot_size,s.slice_limit,asks);
      cand.carriedQty=affordable(s.book?.funded_cash,s.lot_size,s.slice_limit,asks);
    }
    // docs/183 C-02. A held row is priced on what the ACCOUNT paid (true
    // fill) or, on older sessions, on the source reference and named so.
    const hb=held?pricing?.basis??heldBasis(held,qty,s.slice_limit):null;
    const entry=held?hb.entry:sweep(asks,qty,true);
    const exit=sweep(bids,qty,false);
    // Only this exact exit price can use these unrounded sweep values.
    // Each projected sale below still pays its own charges.
    const gross=positive(exit)?exit*qty:null;
    const fee=gross===null?null:fees(qty,gross,false,s.slice_limit);
    if(held){
      cand.basis=hb.basis;cand.basisKind=hb.kind;
      if(positive(exit))Object.assign(cand,heldResult(hb,qty,gross,fee),{bid:price(exit)});
      if(hb.kind==='unknown'){cand.buy=null;return finish(positive(exit)?hb.why:'Insufficient full-size depth');}
    }else{cand.basis='basis: hypothetical buy sweeping the displayed asks, modelled charges';cand.basisKind='hypothetical';}
    if(!positive(entry)||!positive(exit))return finish('Insufficient full-size depth');
    const debit=held?hb.debit:entry*qty+fees(qty,entry*qty,true,s.slice_limit);
    const result=gross-fee-debit,pct=result/debit*100;
    cand.buy=price(entry);cand.bid=price(exit);cand.debit=price(debit);
    cand.netRs=price(result);cand.netPct=price(pct);
    if(!held){cand.proceeds=price(gross);cand.sellFees=price(fee);cand.proceedsNet=price(gross-fee);}
    cand.friction=held?null:price(-pct);
    if(h.offBand)return finish('Held outside hero band · full-size bid estimate only');
    if(!depth)return finish('Held position · full size at engine top bid only');
    if(!held&&(!positive(cash)||debit>cash+1e-8))return finish('Full-size sweep plus costs exceeds cash');
    const tau=5,remaining=pricing?pricing.remaining:minutesLeft(s);
    if(remaining==null||remaining<tau)return finish('Five minutes exceed session or expiry');
    // Preserve a verified exit value even if no projection is defensible.
    if(!greek(s,h))return finish('Need current Greeks');
    if(h.iv<=1)return finish('IV down one would be nonpositive');
    cand.needs=targets(h,debit,qty,s.slice_limit,exit);
    if(held&&pricing&&exit===h.bid){
      pricing.targetQuote=h;pricing.targets=cand.needs;
    }
    const near=h.rr==='CE'?wall?.resistance:wall?.support;
    const ceiling=a.rows[4].reactions?.[k]?.resistance;
    const travel=near?.distance;
    if(!positive(travel)||travel>200)return finish('No tested futures barrier in local range');
    cand.room=price(travel);
    if(ceiling&&(!positive(ceiling.level)||ceiling.level<exit))return finish('Premium barrier needs a fresh retest');
    const project=iv=>{
      const projected=exit+move(h,sign(h.rr)*travel,tau,iv);
      const sale=Math.max(0,ceiling?Math.min(ceiling.level,projected):projected)*qty;
      return price((sale-fees(qty,sale,false,s.slice_limit)-debit)/debit*100);
    };
    cand.base=project(0);cand.adverse=project(-1);
    cand.binding=!ceiling?'Futures only · premium barrier unknown':
      ceiling.level<=exit+move(h,sign(h.rr)*travel,tau,-1)?'Premium cap ₹'+price(ceiling.level):'Futures barrier';
    if(held)return finish('Held position');
    if(cand.topQty<qty)return finish('Sweep available, top bid insufficient');
    if(a.score==null)return finish('Combined grade withheld');
    if(!cand.confirmed || (a.strictGrade??a.grade)!=='Well supported')return finish('Confirmation or support incomplete');
    if(!positive(cand.adverse))return finish('No positive adverse-IV room');
    return finish('Eligible for comparison');
  }

  // A held position outside ATM ±2 sometimes still has a matching book.
  // Allow an exit estimate only. Never put this row into heroes or scores.
  const heldQuote=(function heldQuote(s,byKey,c,made){
    const p=s.pos,k=id(p.strike,p.rr);
    if(byKey.has(k))return byKey.get(k);
    const raw=wideSources.get(byKey);
    if(raw && /^\d+\|(CE|PE)$/.test(k) && raw.get(k.replace('|',''))===null)return null;
    if(!positive(p.strike)||Math.abs(p.strike-s.atm)<=100||!rights.includes(p.rr)||
        p.key!==contract(s,p)||p.expiry&&p.expiry!==s.w0||
        s.heroes?.some(h=>h?.key===p.key||p.id!=null&&p.id===h?.id))return null;
    const q=c?.terms?.[s.w0]?.[k],d=c?.depth?.[k];
    if(!q||!aligned(d,s.published_s,made)||q[2]!==d.received)return null;
    return {rr:p.rr,strike:p.strike,key:p.key,expiry:s.w0,bid:q[0],ask:q[1],
      age_s:s.published_s-q[2],offBand:true};
  });

  // The S/R observer has its own capital and holding. Never borrow a price,
  // quantity, expiry or account balance from the lead book. An answer with
  // "why" may describe a fresh reference quote, but it is never a fill.
  function shadowQuote(s,leg,after,cash,includeWorst=false,display=false){
    let ref={};
    const fail=why=>({...ref,why});
    try{
      const t=s?.published_s,day=s?.now?.slice(0,10),buy=leg?.qty===undefined;
      if(!positive(t)||!day||s.mode!=='live'||s.feed!=='LIVE'||s.blackout?.on||
         s.phase==='CLOSED'||s.phase==='PRE'||s.conductor?.inputs?.paused)
        return fail('Waiting for live market data');
      if(!leg||!units(leg.strike)||leg.strike%50!==0||!rights.includes(leg.rr)||
         typeof leg.expiry!=='string'||!/^\d{4}-\d\d-\d\d$/.test(leg.expiry)||
         leg.expiry!==s.w0||leg.expiry<day||leg.key!==contract(s,leg)||!(minutesLeft(s)>0)||
         new Date(leg.expiry+'T00:00:00Z').toISOString().slice(0,10)!==leg.expiry||
         new Date((t+19800)*1000).toISOString().slice(0,10)!==day)
        return fail('Contract or expiry unavailable');
      const k=id(leg.strike,leg.rr),byKey=heroMap(s);
      const src=window.ApexLevels?.source?.(s)?.a;
      const usable=src?.expiry===leg.expiry&&src.day===day&&src.generation===s.reconnects&&age(t,src.made,3.5);
      const c=usable?src.context:null,d=c?.depth?.[k];
      const h=buy?byKey.get(k):heldQuote({...s,pos:leg},byKey,c,src?.made);
      if(!freshContract(s,h))return fail('No unique fresh quote');
      if(display && !h.offBand && h.id!==leg.id)return fail('Contract ID changed');
      const heroAt=t-h.age_s;
      ref={bid:h.bid,ask:h.ask,quoteAt:heroAt};
      if(!units(s.lot_size)||!units(s.slice_limit))return fail('Lot size or order slice unavailable');
      if(!buy&&(!units(leg.qty)||leg.qty%s.lot_size))return fail('Invalid held quantity');
      if(buy&&!positive(cash))return fail('No funded balance');
      // Bid and ask quantities in a later hero packet constrain older
      // ladders. Do not borrow the rest of the ladder after the top shrinks.
      const lad=bidLadder(s,h,d,src?.made,leg.qty);
      if(display){
        const best=lad.bids?.[0]||lad.top?.[0];
        if(best && lad.quoteAt>after+.00005 && lad.depthAt>after+.00005)
          Object.assign(ref,{topUnits:Math.min(leg.qty,best[1]),depthAt:lad.depthAt});
      }
      if(!lad.bids&&(buy||!lad.top))return fail(lad.why||'Depth unavailable');
      const {quoteAt,depthAt}=lad;
      // A current independent bid is usable on its own. An older top
      // cannot override conflicting evidence at the same or a later time.
      if(!lad.bids&&d&&(!positive(d.stamp)||d.stamp>=depthAt-.00005))
        return fail('Conflicting depth at or after the top bid');
      // A hero age is rounded to 100 microseconds. The entire range of
      // possible times must be later than the trigger, on both sides.
      if(after!=null&&(!positive(after)||t<=after||quoteAt<=after+.00005||depthAt<=after+.00005))
        return fail('Waiting for a new quote and depth after the decision');
      let qty=leg.qty,ladder=lad.bids||lad.top;
      if(buy){
        if(!units(h.aqty))return fail('Ask quantity unavailable');
        ladder=capped(d.asks,h.aqty);
        if(heroAt>d.received+.00005&&h.aqty<d.asks[0][1]){
          const next=(Math.floor(h.aqty/s.lot_size)+1)*s.lot_size,gross=next*ladder[0][0];
          if(gross+fees(next,gross,true,s.slice_limit)<=cash+1e-8)
            return fail('Ask size fell before the next depth update');
        }
        qty=affordable(cash,s.lot_size,s.slice_limit,ladder);
        if(!units(qty))return fail(qty===0?'One lot exceeds available cash':'Full all-in ask depth unavailable');
      }
      const px=sweep(ladder,qty,buy);
      if(!positive(px))return fail('Insufficient full-size depth');
      if(buy&&px*qty+Math.round(fees(qty,px*qty,true,s.slice_limit)*100)/100>cash+1e-8)
        return fail('Rounded buy fee exceeds available cash');
      // The detached execution comparison may additionally require every
      // consumed price level to clear its cap. The quantity and average
      // come from the normal all-in sweep above, never a partial order.
      if(includeWorst===true&&buy){
        const detail=walk(ladder,qty,true);
        if(!detail||detail.left||!positive(detail.last))return fail('No full ask ladder');
        return {...ref,quoteAt,depthAt,qty,price:px,worst:detail.last};
      }
      return {...ref,quoteAt,depthAt,qty,price:px};
    }catch{return fail('Invalid market depth or contract');}
  }

  // Idea 3 (docs 181 section 7). Follow every displayed PRICE across updates
  // instead of only an unchanged best price, so a wall that is traded
  // through, cancelled or re-posted a tick away stays one described event.
  // Classes: aggression (the side was hit and traded volume explains the
  // loss), absorption (it was hit and held), replenishment (size returned to
  // a price that had just lost it), withdrawal (size left with little or no
  // trading), repriced (similar size left one price and appeared at another
  // with little trading), build (new resting size), unknown. Volume is the
  // contract's cumulative quantity, so no fill is attributed to an order.
  // `signed` optionally maps a contract to the engine's buyer and seller
  // initiated volume rates. Without it a loss is called aggression only if
  // the opposite quote also reached the price. Thresholds describe size.
  // They are not fitted and earn no score points.
  //
  // docs/183 H-06. ONE volume budget per contract and interval. The traded
  // volume between two ladders is counted once across every price and both
  // sides: `attributed` on the events of an interval, plus the volume of its
  // shared group, never exceeds that volume. When several changes could each
  // be the execution and the volume cannot cover them all, which price traded
  // is not identifiable: they become one SHARED group (class `shared`,
  // `attributed` null, confidence never high) and each price keeps its row.
  // Kept apart on every event: the mid-price move (`priceMove`), the change in
  // the ORDER COUNT at the price (`orderDelta`, orders are not participants),
  // execution consistent with volume, and execution shown by a crossed price
  // (`execution`). The engine's buy and sell rates are averages with a ten
  // second half-life, so an older imbalance can reach into this interval:
  // where they are the only support the confidence is one step lower.
  const lowerStep=c=>c==='high'?'medium':'low';
  // The observer writes every displayed event into each second's snapshot. Which unchanging
  // event a row was made from lets it encode that part once. Not kept in a browser tab.
  const origins=new WeakMap(), origin=pulse=>origins.get(pulse);
  const RATE_BASIS='averaged buy/sell rate · 10 s half-life · not exact for this interval';
  const betterPx=(side,x,y)=>side?x<y:x>y;
  const insideBook=(book,p,side)=>book.length<5||!betterPx(side,book.at(-1)[0],p);
  function bookEvents(ctx,previous,events,t,made=t,signed){
    return trackBooks(ctx,previous,events,t,made,signed);
  }
  function dropEvent(own,events,key){
    own?.delete(key);
    events.delete(key);
  }
  function trackBooks(ctx,previous,events,t,made=t,signed,byKey){
    const now=new Map(),rows=[],group=events.size?new Map():null;
    const frame=window.observerInputs;
    const verified=frame?.state && frame.state.published_s===t ? (frame.verifiedDepth??=new Map()) : null;
    for(const [key,p] of events){
      if(!group.has(p.k))group.set(p.k,new Map());
      group.get(p.k).set(key,p);
    }
    const depth=ctx?.depth,keys=Object.keys(depth||{});
    for(const k of keys){
      const d=depth[k];
      if(!aligned(d,t,made))continue;
      const sums=eventDepth(d,verified);
      if(!sums)continue;
      const b=d.bids[0],a=d.asks[0],mid=(b[0]+a[0])/2;
      const old=previous.get(k),{bidSize,askSize}=sums,q=bidSize+askSize;
      const skew=(bidSize-askSize)/q;
      const orders=[sums.bidOrders,sums.askOrders],books=[d.bids,d.asks];
      // The private sample cursor never reads the public bookEvents
      // convenience pairs. Keep the public cursor and its ordering intact.
      const entry=byKey?{mid,orders,stamp:d.stamp,received:d.received,volume:d.volume,books}:
        {marks:[b[0],a[0]],mid,orders,top:[b[2],a[2]],qty:[b[1],a[1]],stamp:d.stamp,received:d.received,
          volume:d.volume,books};
      now.set(k,entry);
      // Quiet ladders need no per-contract index until an event is born.
      let own=group?.get(k);
      // A reordered, late or missing update breaks every tracked price here.
      if(!old||!Array.isArray(old.books)||d.stamp<old.stamp||d.received<old.received||d.stamp-old.stamp>4||
          !ok(old.volume)||!ok(d.volume)||d.volume<old.volume){
        if(own)for(const key of own.keys())dropEvent(own,events,key);
      }else if(d.stamp>old.stamp){
        const dv=d.volume-old.volume,gap=d.stamp-old.stamp;
        // Research already has a validated quote index. Read its rates only
        // for advancing books. Flow supplies its own independent signed map.
        const sg=byKey?byKey.get(k):signed?.get?.(k);
        const buy=byKey?sg?.agg_b:sg?.buy,sell=byKey?sg?.agg_s:sg?.sell;
        const rates=ok(buy)&&ok(sell)&&buy>=0&&sell>=0;
        const born=[];
        let groupBorn;
        for(let side=0;side<2;side++){
          const cur=books[side],was=old.books[side],opposite=books[1-side][0][0];
          // Order counts alone never create an event. Keep the new counts
          // on the cursor, and still check for absorption at unchanged size.
          let alignedPrices=was.length===cur.length,sameSize=true;
          for(let j=0;alignedPrices&&j<was.length;j++){
            alignedPrices=was[j][0]===cur[j][0];
            if(was[j][1]!==cur[j][1])sameSize=false;
          }
          if(alignedPrices&&sameSize&&(dv<.1*q||dv<.5*was[0][1]))continue;
          // An unchanged price grid uses the old size at each level.
          // Only a new price or a reported event needs the mean size.
          let avg=alignedPrices?null:total(was,1)/was.length;
          // Bids are consumed by seller-initiated prints, asks by buyer-initiated.
          const lead=rates?Math.sign((side?buy:sell)-(side?sell:buy)):null;
          let found;
          // Both snapshots entered through ladderOK, so each side has
          // at most five distinct prices. Visit old prices first and
          // unmatched new ones in book order, as in the original union.
          // Order matters for tied reprices and shared-volume attribution.
          let matched=0;
          const end=alignedPrices?was.length:was.length+cur.length;
          for(let i=0;i<end;i++){
            let x,y;
            if(alignedPrices){x=was[i];y=cur[i];}
            else if(i<was.length){
              x=was[i];
              for(let j=0;j<cur.length;j++)if(x[0]===cur[j][0]){
                y=cur[j];matched|=1<<j;break;
              }
            }else{
              const j=i-was.length;
              if(matched&(1<<j))continue;
              y=cur[j];
            }
            const p=x?x[0]:y[0];
            // A price that only scrolled into or out of the five visible levels is no event.
            if(!x&&!insideBook(was,p,side)||!y&&!insideBook(cur,p,side))continue;
            const size=(y?y[1]:0)-(x?x[1]:0),base=x?x[1]:avg;
            if(size&&Math.abs(size)>=.5*base&&Math.abs(size)>=.1*q)(found??=[]).push({p,size,x,y});
            else if(x&&y&&p===was[0][0]&&p===cur[0][0]&&lead===1&&dv>=.5*x[1]&&dv>=.1*q)
              (found??=[]).push({p,size,x,y,absorbed:true});
          }
          if(!found)continue;
          if(avg===null)avg=total(was,1)/was.length;
          // One re-posted wall is one event at its new price.
          for(const g of found){
            if(g.absorbed||g.size>=0||dv>=.25*-g.size)continue;
            let moved;
            for(const f of found)if(f.size>0&&!f.absorbed&&f.from==null&&Math.abs(f.size+g.size)<=.25*-g.size&&
                (!moved||Math.abs(f.p-g.p)<Math.abs(moved.p-g.p)))moved=f;
            if(moved){moved.from=g.p;g.merged=true;}
          }
          for(const f of found){
            const token=k+'#'+side+'#'+f.p,prior=own?.get(token);
            if(f.merged){dropEvent(own,events,token);continue;}
            const amount=Math.abs(f.size),explained=f.size<0?dv/amount:null;
            const through=!f.y&&(side?opposite>=f.p:opposite<=f.p);
            // `claim` is the volume this change would need to be an execution.
            let cls,confidence,defences=prior?.defences||0,claim=0;
            if(f.absorbed){cls='absorption';confidence=dv>=f.x[1]?'medium':'low';defences++;claim=dv;}
            else if(f.from!=null){cls='repriced';confidence='medium';}
            else if(f.size<0){
              if(!dv){cls='withdrawal';confidence='high';}
              else if(explained>=.5&&(lead===1||lead!==-1&&through)){
                cls='aggression';confidence=lead===1&&explained>=1?'high':'medium';claim=amount;
              }else if(explained<.25){cls='withdrawal';confidence='medium';}
              else{cls='unknown';confidence='low';}
            }else if(prior&&prior.size<0&&t-prior.at<=10){
              // The refill is judged on its own interval. A flag from the
              // earlier loss is reported separately and never inherited.
              cls='replenishment';confidence='medium';defences+=Number(prior.cls==='aggression');
            }else{cls='build';confidence=dv?'medium':'high';}
            // The averaged rates alone carry this reading: no crossed price.
            const rateOnly=claim>0&&!through;
            if(rateOnly)confidence=lowerStep(confidence);
            if(gap>2)confidence=lowerStep(confidence);
            const event={at:t,k,side,mark:f.p,kind:cls,cls,confidence,traded:dv>0,volume:dv,size:f.size,
              rel:avg>0?price((f.absorbed?dv:amount)/avg):null,basis:f.absorbed?'volume':'size',
              explained:explained==null?null:price(Math.min(explained,99)),through,from:f.from??null,
              after:cls==='replenishment'?prior.cls:null,prints:lead,
              delta:(f.y?f.y[2]:0)-(f.x?f.x[2]:0),depthDelta:orders[side]-old.orders[side],
              move:price(mid-old.mid),defences,start:mid,gap:price(gap),
              attributed:0,shared:null,alone:claim?cls:null,rateOnly,rateBasis:lead==null?null:RATE_BASIS,
              execution:!claim?null:f.absorbed?'consistent with volume · size held':through?'shown by a crossed price':'consistent with volume',
              orderDelta:(f.y?f.y[2]:0)-(f.x?f.x[2]:0),sideOrderDelta:orders[side]-old.orders[side],
              orderNote:'order counts · not participants',priceMove:price(mid-old.mid),
              best:f.p===was[0][0]||f.p===cur[0][0],words:null};
            born.push({token,event,claim,loss:f.absorbed?0:f.size<0?amount:0,prior});
          }
        }
        // The single budget. Either the volume covers every claim in full,
        // or one change claims it, or the allocation is unknown and shared.
        const claims=born.length?born.filter(m=>m.claim>0):born;
        const want=claims.length?claims.reduce((v,m)=>v+m.claim,0):0;
        let spent=0,pooled=0;
        if(claims.length>1&&want>dv){
          const loss=claims.reduce((v,m)=>v+m.loss,0),levels=claims.length;
          const share={id:k+'#'+d.stamp,at:t,k,volume:dv,levels,loss,
            sides:[...new Set(claims.map(m=>m.event.side))],
            prices:claims.map(m=>[m.event.side,m.event.mark,m.event.size]),confidence:'medium',
            words:'volume '+dv+' across '+levels+' levels · allocation unknown'};
          pooled=dv;
          for(const m of claims){
            const e=m.event;
            e.cls=e.kind='shared';e.attributed=null;e.execution='shared · allocation unknown';
            // Never high. Low when only the averaged rates point at this side.
            e.confidence=e.rateOnly||e.confidence==='low'?'low':'medium';
            if(e.confidence==='low')share.confidence='low';
            // An absorption that cannot be told from the other changes is no counted defence.
            e.defences=m.prior?.defences||0;
            if(m.loss&&loss>0)e.explained=price(Math.min(dv/loss,99));
            e.shared={id:share.id,volume:dv,levels,loss};
          }
          for(const m of claims)m.event.sharedConfidence=share.confidence;
          groupBorn=share;
        }else for(const m of claims){
          m.event.attributed=Math.min(m.claim,dv-spent);spent+=m.event.attributed;
        }
        for(const {token,event:e} of born){
          const pct=e.explained==null?null:Math.round(100*Math.min(e.explained,1));
          e.words=e.shared?'volume '+e.shared.volume+' across '+e.shared.levels+' levels · allocation unknown':
            e.cls==='aggression'?'execution '+e.execution+' · volume '+e.attributed+' of '+Math.abs(e.size)+' lost':
            e.cls==='absorption'?'volume '+e.attributed+' met the best price · size held · by averaged rate':
            e.cls==='withdrawal'?(dv?'size left · volume explains at most '+pct+'%':'size left · no volume'):
            e.cls==='repriced'?'size moved from '+e.from+' · little or no volume':
            e.cls==='replenishment'?'size returned after '+e.after:
            e.cls==='build'?'new resting size':'volume could explain '+pct+'% · side not shown';
          (own??=new Map()).set(token,e);events.set(token,e);
        }
        entry.budget={at:t,volume:dv,attributed:spent,shared:pooled,unattributed:dv-spent-pooled,gap:price(gap)};
        entry.groups=groupBorn?[groupBorn,...(old.groups||[])]:old.groups;
        if(own?.size>8)for(const [key] of [...own].sort((x,y)=>(y[1].rel??0)-(x[1].rel??0)||y[1].at-x[1].at).slice(8))dropEvent(own,events,key);
      }
      const pulses=[];
      // Dropping the current key is safe. This pass inserts no keys.
      if(own)for(const [key,p] of own){
        if(t-p.at>15){dropEvent(own,events,key);continue;}
        const book=books[p.side],row=book.find(r=>r[0]===p.mark);
        const crossed=p.side?b[0]>=p.mark:a[0]<=p.mark;
        const state=row?'resting':crossed?'traded through':insideBook(book,p.mark,p.side)?'gone':'out of view';
        const pulse={...p,response:price(mid-p.start),age:price(t-p.at),state,
          now:row?row[1]:state==='out of view'?null:0};
        if(window.evidenceObserver)origins.set(pulse,p);
        pulses.push(pulse);
      }
      if(pulses.length>1)pulses.sort((x,y)=>y.at-x.at||Math.abs(y.size)-Math.abs(x.size));
      const strongest=pulses.length>1?pulses.reduce((m,p)=>!m||(p.rel??0)>(m.rel??0)?p:m,null):pulses[0]??null;
      if(entry.budget===undefined){
        // The same ladder seen again: the last interval's budget still stands.
        const same=old&&d.stamp===old.stamp&&d.received>=old.received;
        entry.budget=same?old.budget??null:null;entry.groups=same?old.groups:null;
      }
      // Shared groups still on screen, each once.
      if(entry.groups?.length){
        const live=new Set(pulses.map(p=>p.shared?.id).filter(Boolean));
        entry.groups=entry.groups.filter(g=>live.has(g.id));
      }else entry.groups=[];
      // The legacy single `pulse`: the newest event at a best BID price, so a
      // larger change deeper in the book cannot stand in for the top of the
      // book. Otherwise the strongest event. `pulses` holds every event.
      const lead0=pulses.find(p=>p.side===0&&p.best)||strongest||pulses[0]||null;
      rows.push({k,bid:b[0],ask:a[0],orders,skew:price(100*skew),pulses,pulse:lead0,strongest,
        budget:entry.budget,shared:entry.groups,
        validUntil:Math.min(d.stamp,d.received)+3});
    }
    for(const [key,p] of events)if(!now.has(p.k)||t-p.at>15)events.delete(key);
    return byKey?{now,rows,keys}:{now,rows};
  }

  // OI has a field receipt independent of the LTP clock. The feed does
  // not reliably distinguish a literal zero from an absent observation.
  const validOI=(row,t,made=t)=>Array.isArray(row)&&units(row[0])&&age(t,row[1],5)&&row[1]<=made;
  const pairOI=(a,b,t,made)=>validOI(a,t,made)&&validOI(b,t,made)&&Math.abs(a[1]-b[1])<=5;
  function termView(ctx,t,atm,last){
    const result=[];
    if(!ok(atm))return result;
    for(const [expiry,quotes] of Object.entries(ctx?.oi||{})){
      if(quotes==null)continue;
      let dc=0,dp=0,pairs=0,matched=0,ce=0,pe=0,max=null,matchedCE=0,matchedPE=0;
      const base=last?.oi?.[expiry],migration=[];
      // A malformed, very large ATM can round k + 50 back to k.
      for(let k=atm-500;k<=atm+500&&k+50>k;k+=50){
        const callKey=id(k,'CE'),putKey=id(k,'PE');
        const call=quotes[callKey],put=quotes[putKey];
        if(!pairOI(call,put,t,ctx.made))continue;
        pairs++;ce+=call[0];pe+=put[0];
        const a=base?.[callKey],b=base?.[putKey];
        if(!a||!b||!pairOI(a,b,last.t,last.made)||call[1]<=a[1]||put[1]<=b[1])continue;
        matched++;matchedCE+=call[0];matchedPE+=put[0];
        for(let j=0;j<2;j++){
          const rr=rights[j],d=j?put[0]-b[0]:call[0]-a[0];
          if(j)dp+=d;else dc+=d;
          if(d&&(!max||Math.abs(d)>Math.abs(max.d)))max={k,rr,d};
          if(d)migration.push({k,rr,d,steps:sign(rr)*(atm-k)/50,
            oldSteps:positive(last.atm)?sign(rr)*(last.atm-k)/50:null});
        }
      }
      migration.sort((x,y)=>Math.abs(y.d)-Math.abs(x.d));
      if(pairs)result.push({expiry,ce,pe,pairs,matched,matchedCE,matchedPE,
        dc:matched?dc:null,dp:matched?dp:null,max,migration:migration.slice(0,4)});
    }
    return result;
  }

  function termChanges(ctx,s,old){
    const t=s.published_s, near=s.w0, calendars=[], shifts=[];
    if(!old || !ctx || !near || !age(t,old.t,63) || t-old.t<60)return {calendars,shifts};
    // Compare exactly the same strikes across observations. A matched offset
    // cannot identify a transfer, a participant, or the two legs of a trade.
    for(const far of new Set([s.w1,ctx.monthly])){
      if(!far || far<=near)continue;
      const frontNow=ctx.oi?.[near],backNow=ctx.oi?.[far],frontThen=old.oi?.[near],backThen=old.oi?.[far];
      for(const rr of ['CE','PE']){
        const k=id(s.atm,rr);
        const quotes=[ctx.terms?.[near]?.[k],ctx.terms?.[far]?.[k],
          historyTerm(old,near,k),historyTerm(old,far,k)];
        if(quotes.every((x,i)=>Array.isArray(x)&&positive(x[0])&&positive(x[1])&&x[1]>=x[0]&&
           age(i<2?t:old.t,x[2],3)&&x[2]<=(i<2?ctx.made??t:old.made??old.t)) &&
           [0,2].every(i=>Math.abs(quotes[i][2]-quotes[i+1][2])<=2)){
          const [short,long,oldShort,oldLong]=quotes;
          calendars.push({far,k,change:price((long[0]-short[1])-(oldLong[0]-oldShort[1]))});
        }
        // A calendar needs only quotes. A migration also needs both
        // expiries at both ends, before looking up individual strikes.
        if(!frontNow||!backNow||!frontThen||!backThen)continue;
        for(let n=-10;n<=10;n++){
          const key=id(s.atm+50*n,rr);
          const a=frontNow[key],b=backNow[key],c=frontThen[key],d=backThen[key];
          if(!pairOI(a,b,t,ctx.made)||!pairOI(c,d,old.t,old.made)||a[1]<=c[1]||b[1]<=d[1])continue;
          const front=a[0]-c[0],back=b[0]-d[0];
          if(front<0&&back>0)shifts.push({far,k:key,front,back,overlap:Math.min(-front,back)});
        }
      }
    }
    shifts.sort((a,b)=>b.overlap-a.overlap);
    return {calendars,shifts:shifts.slice(0,4)};
  }

  function contextSources(s,b){
    const t=s.published_s;
    const a=b?.anchors;
    if(b?.day!==s.now.slice(0,10)||!age(t,b.made,3.5)||a?.day!==b.day||!age(t,a.made,3.5)||
       a.made>b.made||a.expiry!==s.w0||a.generation!==s.reconnects)return {};
    return {a,c:a.context||{}};
  }

  function stockContext(s,b,c){
    const stocks=[],markets=[],seen=new Set();
    // The packet selector checks the roster length only. A malformed
    // display row must not discard the rest of the publication.
    for(const row of b?.stocks||[]){
      if(!Array.isArray(row))continue;
      const [sym,w,sector,stamp,px]=row;
      if(seen.has(sym)||!positive(w))continue;
      seen.add(sym);
      const fresh=age(s.published_s,stamp,5)&&stamp<=b.made&&positive(px);
      const av=b.av?.[sym];
      const ref=fresh && av && positive(av[1]) && av[0]<=stamp?av:null;
      const key='cash:'+sym+':'+b.stream;
      const zone=fresh?window.ApexLevels.cross(s,key,stamp,px):null;
      stocks.push({sym,w,sector,health:b.cash_health?.[sym]??null,px:fresh?px:null,line:ref?.[1]??null,from:ref?.[0]??null,
        gap:ref?price(100*(px/ref[1]-1)):null,s:zone?.support?.strength??null,r:zone?.resistance?.strength??null});
    }
    for(const [k,[px,at]] of Object.entries(c?.markets||{})){
      if(!k.endsWith('|SPOT')&&!k.endsWith('|FUT'))continue;
      const z=window.ApexLevels.cross(s,k,at,px);
      if(z)markets.push({k,...z});
    }
    return {stocks,markets};
  }

  function micro(frame,history){
    return fitMicro(frame,history,[],[],[]);
  }
  function fitMicro(frame,history,pairs,lags,mids){
    // Estimates use a sampled trade direction proxy. Only print a Roll
    // spread for negative serial covariance. No synthetic impact coefficient.
    // Compact adjacent x,y values in chronological order. Keep the
    // original two-pass centred arithmetic, including the summation
    // order, without allocating a tuple per point and a map per moment.
    // Each count starts at zero. Only the numeric prefix written by
    // this pass participates, even after a partial window or a reset.
    let paired=0,lagged=0,quoted=0;
    let prev=null,skipped=0,n=0,previous=null;
    for(const b of history){
      if(!(b.t>=frame.t-90))continue;
      const a=previous;
      previous=b;
      if(!a)continue;
      if(b.t-a.t>3||b.t<=a.t||!positive(a.px)||!positive(b.px)||
          !ok(a.vol)||!ok(b.vol)||a.vol<0||!(b.vol>a.vol)){
        prev=null;skipped++;continue;
      }
      const dx=b.px-a.px;
      if(prev!=null){lags[lagged++]=prev;lags[lagged++]=dx;}
      n++;prev=dx;
      if(!positive(a.bid)||!ok(a.ask)||!(a.ask>a.bid)||a.ask-a.bid>30||!age(a.t,a.quoteAt,3))continue;
      const side=b.px>=a.ask?1:b.px<=a.bid?-1:0;
      if(!side)continue;
      const signed=side*(b.vol-a.vol);
      pairs[paired++]=signed;pairs[paired++]=dx;
      // The same signed volume against the change in the quote midpoint,
      // which a bounce between bid and ask cannot move.
      if(positive(b.bid)&&ok(b.ask)&&b.ask>b.bid&&b.ask-b.bid<=30&&age(b.t,b.quoteAt,3)){
        mids[quoted++]=signed;mids[quoted++]=(b.bid+b.ask)/2-(a.bid+a.ask)/2;
      }
    }
    const out={n,paired:paired/2,rollPairs:lagged/2,skipped,unsigned:n-paired/2,
      midPairs:quoted/2,need:20,window:90,rollWhy:null,lambdaWhy:null,lambdaMidWhy:null};
    if(out.rollPairs>=20){
      let pre=0,post=0,cov=0;
      for(let i=0;i<lagged;i+=2){pre+=lags[i];post+=lags[i+1];}
      pre/=out.rollPairs;post/=out.rollPairs;
      for(let i=0;i<lagged;i+=2)cov+=(lags[i]-pre)*(lags[i+1]-post);
      cov/=out.rollPairs;
      if(cov<0)out.roll=price(2*Math.sqrt(-cov));
      else out.rollWhy='Serial covariance is not negative';
    }else out.rollWhy='Fewer than 20 adjacent trade changes';
    // Ordinary least-squares slope and the share of variance it explains.
    const slope=(rows,length)=>{
      const size=length/2;
      if(size<20)return {why:'Fewer than 20 signed pairs'};
      let q=0,y=0,variance=0,cov=0,spread=0;
      for(let i=0;i<length;i+=2){q+=rows[i];y+=rows[i+1];}
      q/=size;y/=size;
      for(let i=0;i<length;i+=2){
        const x=rows[i]-q,d=rows[i+1]-y;
        variance+=x**2;cov+=x*d;spread+=d**2;
      }
      variance/=size;cov/=size;spread/=size;
      if(!(variance>0))return {why:'Signed volume does not vary'};
      return {b:price(1000*cov/variance),r2:spread>0?price(cov*cov/(variance*spread)):null};
    };
    const last=slope(pairs,paired),mid=slope(mids,quoted);
    if(last.b!=null){out.lambda=last.b;out.lambdaR2=last.r2;}else out.lambdaWhy=last.why;
    if(mid.b!=null){out.lambdaMid=mid.b;out.lambdaMidR2=mid.r2;}else out.lambdaMidWhy=mid.why;
    return out;
  }
  // Square-root law used only as a COST SENSITIVITY for selling the whole
  // quantity in one order:  cost per unit = Y × σday × √(Q ÷ Vday).
  //   σday  one-day premium move from delta alone = |delta| × IV/100 × underlying ÷ √252
  //   Vday  this contract's traded quantity so far, scaled to a 375-minute session
  //   Q     the full quantity
  // Y is ASSUMED to be 1. It is not estimated from this market's fills, so
  // the result is a what-if in rupees and never a measured cost.
  const IMPACT_Y=1;
  function impact(s,h,qty,walked){
    // docs/183 H-06 note. `total` is a what-if in its own field. Nothing adds
    // it to a ladder figure: the sale estimates already carry the walk cost.
    const out={formula:'Y × σday × √(Q ÷ Vday)',Y:IMPACT_Y,assumed:true,perUnit:null,total:null,why:null,
      observedWalk:ok(walked)?walked:null,whatIf:true,addedToLadder:false,
      label:'What-if sensitivity · not added to the ladder sale figures'};
    const open=Date.parse(s.now?.slice(0,10)+'T09:15:00+05:30')/1000,elapsed=s.published_s-open;
    const ref=positive(s.spot)?s.spot:positive(s.fut)?s.fut:positive(s.atm)?s.atm:null;
    if(!units(qty))return {...out,why:'No full quantity'};
    if(!h||h.offBand||!greek(s,h))return {...out,why:'Needs current delta and IV for this contract'};
    if(!units(h.ttq))return {...out,why:'Traded quantity unavailable'};
    if(!ok(elapsed)||elapsed<900||elapsed>22500)return {...out,why:'Needs 15 minutes of session volume'};
    if(!ref)return {...out,why:'Underlying price unavailable'};
    const sigma=Math.abs(h.delta)*h.iv/100*ref/Math.sqrt(252);
    const volume=h.ttq*22500/elapsed,share=qty/volume,perUnit=IMPACT_Y*sigma*Math.sqrt(share);
    return {...out,perUnit:price(perUnit),total:price(perUnit*qty),pctOfBid:price(100*perUnit/h.bid),
      sigmaDay:price(sigma),volumeDay:Math.round(volume),share:price(100*share),qty,
      caution:share>.1?'Order is over 10% of projected day volume · outside the range the law is studied on':null};
  }
  // The six models the owner supplied. Applicability and evidence only.
  // A name earns no score points anywhere.
  function models(m,imp){
    const kyle=m?.lambdaMid??m?.lambda??null;
    return [
      {name:'Kyle lambda',status:kyle!=null?'Shown · display only':'Not valid now',value:kyle,
        unit:'pts per 1,000 signed units',n:m?.lambdaMid!=null?m.midPairs:m?.paired??0,need:20,
        evidence:kyle!=null?'Nifty futures, 90 s, slope of '+(m.lambdaMid!=null?'midpoint':'last trade')+
          ' change on quote-signed volume · R² '+(m.lambdaMid!=null?m.lambdaMidR2:m.lambdaR2):
          (m?.lambdaMidWhy||m?.lambdaWhy||'No futures samples')+'. Sampled volume, not single prints.'},
      {name:'Roll spread',status:m?.roll!=null?'Shown · display only':'Not valid now',value:m?.roll??null,
        unit:'futures points',n:m?.rollPairs??0,need:20,
        evidence:m?.roll!=null?'2√(−cov) of adjacent trade-price changes, 90 s. Valid only while the covariance is negative.':
          (m?.rollWhy||'No futures samples')+'.'},
      {name:'Square-root impact',status:imp?.perUnit!=null?'What-if · coefficient assumed':'Not available now',
        value:imp?.perUnit??null,unit:'₹ per unit to sell the full quantity',n:null,need:null,
        evidence:imp?.perUnit!=null?'Y=1 assumed, not fitted. σday ₹'+imp.sigmaDay+', projected day volume '+imp.volumeDay+
          ', order '+imp.share+'% of it. Shown beside the ladder cost, never added to it.'+(imp.caution?' '+imp.caution+'.':''):
          (imp?.why||'No inputs')+'. Calibration needs this account\'s own fills against arrival prices.'},
      {name:'Almgren–Chriss',status:'Not applicable',value:null,unit:null,n:null,need:null,
        evidence:'Chooses a schedule for splitting an order over time. The account sells all-in as one order, so there is no schedule to choose. Would need a decision to split orders plus fitted temporary and permanent impact.'},
      {name:'Avellaneda–Stoikov',status:'Not identifiable',value:null,unit:null,n:null,need:null,
        evidence:'A market maker\'s quoting rule. Needs the dealer\'s inventory and risk aversion and the arrival rate of orders by distance from mid. None is observable for other participants in this feed.'},
      {name:'Glosten–Milgrom',status:'Not identifiable',value:null,unit:null,n:null,need:null,
        evidence:'Explains the spread by the share of informed traders. Needs trade-by-trade signed prints and a later true value to estimate that share. The feed gives cumulative volume and five levels only.'}
    ];
  }
  // Only the immutable observer frame can certify both sides of a book.
  // Historical comparisons read volume and clocks. A delayed exit can
  // still need every bid, but never an order count or a validated ask.
  // Leave unverified books intact, including malformed first observations.
  const savedBids=Symbol('historical bid pairs'),savedTerms=Symbol('quoted expiry');
  function historyDepth(s,depth,keys,point){
    const frame=window.observerInputs;
    if(!depth||!window.evidenceObserver||frame?.state!==s||!frame.verifiedDepth?.size)return depth;
    // One numeric array per publication. Each offset points to the two
    // clocks, cumulative volume, level count and up to five price/size pairs.
    // A single matching expiry can share the book's key, bid and receipt
    // time. Store just the ask after the last bid pair. On any mismatch
    // retain all the original terms, including extra strikes or expiries.
    const terms=point.terms,near=terms?.[s.w0];
    let share=near&&typeof s.w0==='string'&&Object.keys(terms).length===1&&Object.keys(near).length===keys.length;
    const saved=Object.create(null);
    const values=saved[savedBids]=new Array((share?15:14)*keys.length);
    let next=0;
    for(const k of keys){
      const d=depth[k];
      if(!frame.verifiedDepth.has(d)){
        // A malformed numeric book must never be mistaken for an offset.
        if(typeof d==='number')return depth;
        share=false;
        saved[k]=d;
        continue;
      }
      saved[k]=next;
      values[next++]=d.stamp;
      values[next++]=d.received;
      values[next++]=ok(d.volume)?d.volume:NaN;
      values[next++]=d.bids.length;
      for(let j=0;j<d.bids.length;j++){
        const bid=d.bids[j];
        values[next++]=bid[0];
        values[next++]=bid[1];
      }
      if(share){
        const quote=near[k];
        if(Array.isArray(quote)&&quote[0]===d.bids[0][0]&&ok(quote[1])&&quote[2]===d.received)
          values[next++]=quote[1];
        else share=false;
      }
    }
    if(share){
      saved[savedTerms]=s.w0;
      point.terms=null;
    }
    return saved;
  }
  function historyTerm(point,expiry,k){
    if(point.terms)return point.terms[expiry]?.[k];
    const depth=point.depth,i=depth?.[k];
    if(typeof i!=='number'||!depth[savedTerms]||depth[savedTerms]!==expiry)return;
    const v=depth[savedBids];
    return [v[i+4],v[i+4+2*v[i+3]],v[i+1]];
  }
  function historyBook(depth,k,withBids=false){
    const i=depth?.[k];
    if(typeof i!=='number'||!depth[savedBids])return i;
    const v=depth[savedBids],book={stamp:v[i],received:v[i+1],volume:v[i+2]};
    if(withBids){
      const bids=book.bids=[];
      for(let j=i+4,end=j+2*v[i+3];j<end;j+=2)bids.push([v[j],v[j+1]]);
    }
    return book;
  }
  function exits(s,hist,ledger){
    // Supplemental analysis only. Use the FIRST observed complete book
    // snapshot at or after the decision, even if its quantity is insufficient.
    // A missing / stale observation must not be replaced by a better price.
    const t=s.published_s;
    for(const name of s.conductor?.parallel||[]){
      const x=name?.accounting?.pending;
      if(!name?.active||!x || !units(x.qty)||!units(s.lot_size)||x.qty%s.lot_size||!units(s.slice_limit)||
          !positive(x.depth_buy)||!positive(x.t_in)||!positive(x.exit_trigger_t)||!positive(x.t_out)||
          x.exit_trigger_t<x.t_in||x.exit_trigger_t>x.t_out||x.t_out>t)continue;
      const prefix='NIFTY|OPT|'+s.w0+'|';
      if(typeof x.key!=='string'||!x.key.startsWith(prefix))continue;
      const k=x.key.slice(prefix.length);
      if(!/^[1-9]\d*\|(CE|PE)$/.test(k))continue;
      const id=[name.book,x.key,x.t_in,x.exit_trigger_t].join('#');
      if(ledger.some(v=>v.id===id))continue;
      const item={id,book:name.book,k,decision:x.exit_trigger_t,qty:x.qty};
      const stop=x.exit_trigger_t+5;
      const option=hist.find(v=>{
        if(!(v.t>=x.exit_trigger_t&&v.t<=stop&&v.t<=t))return false;
        const d=historyBook(v.depth,k);
        return aligned(d,v.t,v.made)&&d.stamp>=x.exit_trigger_t&&d.received>=x.exit_trigger_t&&d.received<=v.t;
      });
      if(!option && t<=stop)continue;
      if(option){
        const d=historyBook(option.depth,k,true);
        item.stamp=d.stamp;
        item.quoteAt=d.received;
        item.observedAt=option.t;
        const bids=d.bids;
        const valid=ladderOK(bids,false)&&(d.asks===undefined||
          ladderOK(d.asks,true)&&d.asks[0][0]>=bids[0][0]);
        const px=valid?sweep(bids,x.qty,false):null;
        if(px){
          item.price=price(px);
          item.net=price((px-x.depth_buy)*x.qty-fees(x.qty,px*x.qty,false,s.slice_limit)-
            fees(x.qty,x.depth_buy*x.qty,true,s.slice_limit));
        }else item.reason=valid?'First observed book too thin':'First observed book invalid';
      }else item.reason='No qualifying observation within 5s';
      ledger.push(item);
      if(ledger.length>24)ledger.shift();
    }
    return ledger;
  }

  const emptyCounts=()=>({n:0,expected:0,full:0,complete:0,depth:0,any:0,paused:0,
    factors:[0,0,0,0,0,0],longest:0,streak:0,last:null,firstFull:null});
  const isReading=a=>Array.isArray(a?.rows)&&a.rows.length===6&&a.rows.every(r=>
    ok(r?.quality)&&r.quality>=0&&r.quality<=1&&(!r.quality||ok(r.value)&&Math.abs(r.value)<=100));
  function record(c,a,sec,paused){
    if(c.last!=null&&c.last>=sec)return;
    const complete=isReading(a)&&!paused,full=complete&&ok(a.score);
    c.n++;
    c.expected++;
    c.streak=full?0:(c.last===sec-1?c.streak:0)+1;
    c.longest=Math.max(c.longest,c.streak);
    c.last=sec;
    if(!complete){c.paused++;return;}
    if(full){
      c.full++;
      if(c.firstFull==null)c.firstFull=sec;
    }
    c.depth+=Number(a.essential===true);c.any+=Number(a.coverage>0);
    c.complete+=Number(a.rows.every(r=>r.quality>0));
    a.rows.forEach((r,i)=>{c.factors[i]+=Number(r.quality>0);});
  }
  // Every cause that holds at this publication, the one shown on the screen first. The day's record keeps
  // the whole list (session_evidence.cjs): one cause can hide another.
  function pauseCauses(s,a){
    const out=[],p=s.pos;
    if(!positive(s.published_s)||!positive(s.atm))out.push('Market clock or ATM unavailable');
    if(s.blackout?.on)out.push('Data guard · '+(window.ApexEvidence?.guardCause?.(s.blackout.why)||'waiting for clean inputs'));
    if(s.feed!=='LIVE')out.push('Feed interrupted');
    if(!ok(s.health?.lag_s)||s.health.lag_s< -5||s.health.lag_s>5)out.push('Feed delay outside range');
    if(s.conductor?.inputs?.paused)out.push('Conductor inputs paused');
    if(p?.unresolved)out.push('Held instrument unresolved');
    if(p?.mark_stale||p?.adjustment)out.push('Current holding unavailable');
    // Without a reading the last two say nothing new when a cause above already explains it.
    if(!isReading(a)||a.at!==s.published_s){if(!out.length)out.push('Current evidence incomplete');}
    else if(p&&(p.rr!==a.side||p.strike!==a.strike||p.qty!==a.qty||
       !rights.includes(p.rr)||p.key!==contract(s,p)||
       p.expiry!=null&&p.expiry!==s.w0||!positive(p.t_in)||p.t_in>s.published_s||
       p.trigger_t!=null&&(!positive(p.trigger_t)||p.trigger_t>p.t_in)))
      out.push('Held reading does not match current fill');
    // The detached recorder checks this same reading before history.sample.
    // Remember just the first reason, never an externally mutable list.
    const frame=window.observerInputs;
    if(frame?.state===s){frame.pauseReading=a;frame.pauseReason=out[0]??null;}
    return out;
  }
  function pauseReason(s,a){
    const frame=window.observerInputs;
    return frame?.state===s&&frame.pauseReading===a&&frame.pauseReason!==undefined
      ?frame.pauseReason:pauseCauses(s,a)[0]??null;
  }
  // Idea 3 summary for the selected or held contract. Display and journal only.
  function queueView(s,a,c,made,byKey,books,m,pricing){
    const p=s.pos,side=p?p.rr:a?.side,strike=p?p.strike:a?.strike;
    const k=units(strike)&&rights.includes(side)?id(strike,side):null,qty=p?p.qty:a?.qty;
    const h=!k?null:p?pricing.quote:byKey.get(k)||null;
    const mismatch=p&&h&&(p.key!==contract(s,h)||p.id!=null&&!h.offBand&&p.id!==h.id);
    const exit=mismatch?{...proceeds(null,qty,null,false),why:'Holding identity does not match the quote',source:null}:
      exitView(s,h,qty,k?c?.depth?.[k]:undefined,made,p?p.t_in:undefined);
    let book,strongestAny=null;
    for(const r of books){
      if(!book&&r.k===k)book=r;
      if(r.strongest&&(!strongestAny||(r.strongest.rel??0)>(strongestAny.rel??0)))strongestAny=r.strongest;
    }
    const cost=impact(s,h,qty,exit.walk);
    // docs/183 C-02. Profit for the held quantity on the account's own
    // basis, only where the displayed bids take all of it. The impact
    // what-if is never part of this figure.
    const leg=exit.verdict==='top'?exit.top:exit.verdict==='sweep'?exit.sweep:null;
    const hb=pricing.basis;
    const result=!p?null:{...heldResult(hb,qty,leg?.gross??null,leg?.fees??null),via:leg?exit.verdict:null,
      why:leg?hb.kind==='unknown'?hb.why:null:'Displayed bids do not take the whole quantity'};
    return {k,qty:units(qty)?qty:null,held:!!p,offBand:h?.offBand===true,exit,result,impact:cost,
      events:(book?.pulses||[]).slice(0,8),strongest:book?.strongest||null,
      strongestAny,
      tracked:!!book,models:models(m,cost),gate:a?.sizeBasis==='sweep'?
        (s.now?.slice(0,10)>='2026-12-29'?'Full visible quantity':'Verified bid'):'Top bid only'};
  }
  // Private sample history clears on a backwards whole second. Quotes
  // can be out of order within a second. Skip only whole seconds that
  // cannot possibly qualify, then search in original reverse arrival order.
  function minuteAgo(hist,t){
    const limit=t-60,after=Math.floor(limit)+1;
    if(!hist.length||Math.floor(hist[0].t)>limit)return;
    let lo=0,hi=hist.length;
    while(lo<hi){
      const m=lo+Math.floor((hi-lo)/2);
      if(hist[m].t<after)lo=m+1;else hi=m;
    }
    for(let i=lo-1;i>=0;i--){
      const p=hist[i];
      if(p.t<=limit&&t-p.t<=63)return p;
    }
  }
  function create(){
    let token=null,prev=new Map(),events=new Map(),hist=[],lastSec=0,series=[],peak=null,counts=null,ledger=[];
    // Private numeric work space for ordinary windows. Larger histories
    // still use every point, without retaining the larger buffers.
    const pairs=[],lags=[],mids=[];
    let markerTimes=[],revision=0;
    function sample(s,frame,b,restore){
      const t=s.published_s,sec=Math.floor(t);
      const day=s.now.slice(0,10),open=Date.parse(day+'T09:15:00+05:30')/1000;
      const desiredKeys=requested(s.atm),entry=s.pos;
      const group=JSON.stringify([s.mode,day,s.w0,s.champion,s.conductor?.policy,
        [...(s.conductor?.features||[])].sort(),!!s.conductor?.fault]);
      const key=group+'|'+[s.reconnects,s.blackout?.gaps_today].join('|');
      const pointer=entry?JSON.stringify([entry.key,entry.t_in,entry.trigger_t,entry.src,entry.qty,entry.entry]):null;
      if(!counts || counts.group!==group){
        counts={...emptyCounts(),group,first:sec,last:sec-1,open,
          byReference:{CE:emptyCounts(),PE:emptyCounts(),held:emptyCounts()},fill:null};
        series=[];peak=null;ledger=[];markerTimes=[];token=null;
        if(restore?.counts?.group===group&&restore.counts.byReference?.held&&restore.counts.last<=sec){
          counts=restore.counts;series=restore.series||[];peak=restore.peak;ledger=restore.ledger||[];
          markerTimes=restore.markers||[];revision=restore.revision||0;
        }
      }
      if(key!==token||sec<lastSec||sec-lastSec>5){
        token=key;prev=new Map();events.clear();hist=[];revision++;
      }
      lastSec=sec;
      const a=frame?.current,reason=pauseReason(s,a);
      // One first publication per wall second. ATM CE and PE are parallel
      // observations when flat. Never attribute unobserved seconds to a side.
      if(sec>counts.last){
        record(counts,a,sec,reason);
        counts.expected=ok(open)?Math.max(counts.n,sec-open+1):counts.n;
        counts.missing=counts.expected-counts.n;
      }
      // One second may contain both a flat reading and a fill. Each
      // reference gets its first sample, but the session counts it once.
      if(entry)record(counts.byReference.held,a,sec,reason);
      else for(const rr of rights){
        const candidate=frame?.candidates?.get(contract(s,{strike:s.atm,rr}))||
          [frame?.current,frame?.other].find(x=>x?.strike===s.atm&&x?.side===rr);
        const exact=candidate?.at===t&&candidate.side===rr&&candidate.strike===s.atm?candidate:null;
        record(counts.byReference[rr],exact,sec,reason);
        if(!Number.isSafeInteger(s.atm)||s.atm<=0)continue;
        const recent=counts.flatStrikes??=[];
        if(recent.at(-1)?.strike!==s.atm){
          recent.push({strike:s.atm,start:sec,CE:emptyCounts(),PE:emptyCounts()});
          if(recent.length>12)recent.shift();
        }
        record(recent.at(-1)[rr],exact,sec,reason);
      }
      // A fill during this second still gets its own independent first reading.
      if(!pointer)counts.fill=null;
      else{
        if(counts.fill?.key!==pointer)counts.fill={...emptyCounts(),key:pointer,start:entry.t_in};
        record(counts.fill,a,sec,reason);
        if(positive(entry.t_in)&&entry.t_in<=t)counts.fill.expected=sec-Math.floor(entry.t_in)+1;
        counts.fill.missing=Math.max(0,counts.fill.expected-counts.fill.n);
      }
      if(!pointer||pointer!==peak?.key)peak=null;
      if(reason){
        token=null;
        const rows=entry?[{k:id(entry.strike,entry.rr),why:reason}]:[];
        return {counts,series,ledger,desiredKeys,markers:markerTimes,revision,paused:true,reason,peak,rows};
      }
      const selected=window.ApexLevels?.source?.(s);
      // The selector may retain a different expiry for futures context.
      // Its unqualified strike/side ladder cannot price this week's options.
      const envelope=selected?selected.a:contextSources(s,b).a;
      const source=s.w0 && envelope?.expiry===s.w0 ? envelope : null;
      if(selected)b=selected.b;
      const raw=source?.context;
      // Older files stamped OI with last-trade time. Never trust such rows.
      const c=raw&&{...raw,made:source.made,oi:raw.oiClock==='field'?raw.oi:null};
      const byKey=heroMap(s);
      const q=trackBooks(c,prev,events,t,source?.made,null,byKey);prev=q.now;
      const wall=a.rows[4].reactions?.FUT;
      const present=!!raw;
      const old=minuteAgo(hist,t);
      const terms=termView(c,t,s.atm,old),matched=termChanges(c,s,old);
      const market=stockContext(s,b?.day===s.now.slice(0,10)&&age(t,b.made,3.5)?b:null,c);
      // This record is local to a single sample. Never carry prices,
      // expiry checks, quantities or costs between publications or books.
      const pricing={remaining:minutesLeft(s),quote:entry?heldQuote(s,byKey,c,source?.made):null,
        basis:entry?heldBasis(entry,entry.qty,s.slice_limit):null,targetQuote:null,targets:null};
      const stress=projectScenarios(s,byKey,c,old,pricing.remaining);
      const rows=[];
      if(entry){
        const h=pricing.quote,k=id(entry.strike,entry.rr);
        rows.push(h?priceRow(s,h,a,c?.depth?.[k],wall,stress,source?.made,c?.terms?.[s.w0]?.[k],pricing):
          {k,q:entry.qty,why:'No unique fresh held quote or matched off-band book'});
      }else for(const k of desiredKeys){
        const h=byKey.get(k);
        rows.push(h?priceRow(s,h,frame.candidates?.get(contract(s,h)),c?.depth?.[k],wall,stress,source?.made,undefined,pricing):
          {k,why:'No unique fresh quote'});
      }
      const sorted=rows.filter(r=>r.why==='Eligible for comparison').sort((x,y)=>y.adverse-x.adverse||x.friction-y.friction);
      sorted.forEach((r,i)=>{r.rank=i+1;});
      const held=entry?rows[0]:null,warnings=[];
      if(entry&&positive(held.bid)&&ok(held.netRs)){
        const entryView=frame.reviews?.find(r=>r.held)?.entry;
        // A best value kept on another price basis is not comparable with this one.
        if(peak&&(peak.basis??SOURCE_BASIS)!==held.basis)peak=null;
        if(!peak||held.netRs>peak.netRs){
          peak={key:pointer,at:t,price:held.bid,netRs:held.netRs,quoteAt:held.quoteAt,depthAt:held.depthAt,
            basis:held.basis,basisKind:held.basisKind,proceeds:held.proceeds,proceedsNet:held.proceedsNet,
            sourceRs:held.sourceRs,sourceNetRs:held.sourceNetRs,
            points:a.rows.map(r=>r.quality?r.points:null),values:a.rows.map(r=>r.quality?r.value:null),
            first:entryView?.factors??null,net:a.net,coverage:a.coverage};
        }
        const current=i=>a.rows[i].quality?a.rows[i].value:null;
        if(peak.netRs>0&&positive(peak.values[2])&&ok(current(2))&&current(2)<0)
          warnings.push('Queue balance now opposes the trade after supporting it at the observed net peak. Constituents may differ.');
        if(peak.netRs>0&&positive(peak.values[5])&&ok(current(5))&&current(5)<=0&&ok(current(3))&&current(3)<=0)
          warnings.push('Possible exhaustion. Relative wing IV faded and OI no longer supports the trade. Seller exits are unverified.');
        if(peak.netRs>held.netRs)
          warnings.push('Full-size liquidation estimate is ₹'+price(peak.netRs-held.netRs)+' below its best observed value after modelled charges.');
        if(peak.coverage>a.coverage)
          warnings.push('Evidence coverage down '+price(peak.coverage-a.coverage)+' points from peak. Lost data can change the balance.');
      }else if(entry)warnings.push('Current all-in exit value unavailable. '+held.why+'.');
      const priceKey=pointer||[a.strike,a.side].join('|');
      // Keep only the value and quality of each factor in private history.
      // The common weights are always based on the current row's budget.
      const signal=[];
      const match=old?.signal && old.priceKey===priceKey;
      const comparison=match?{before:0,after:0,covered:0,exactOverlap:false}:null;
      for(let i=0;i<a.rows.length;i++){
        // Programmatic callers can supply sparse rows. Keep factor offsets
        // aligned and compare only pairs observed on both sides.
        if(!(i in a.rows)){signal.length+=2;continue;}
        const {value,quality,budget}=a.rows[i];
        signal.push(value,quality);
        if(!match||!(2*i in old.signal))continue;
        const common=budget*Math.min(old.signal[2*i+1],quality);
        if(common>0){
          comparison.before+=common*old.signal[2*i]/100;
          comparison.after+=common*value/100;
          comparison.covered+=common;
        }
      }
      if(comparison && comparison.covered>0){
        comparison.changed=a.net-old.net;
        comparison.shared=comparison.after-comparison.before;
        comparison.mix=comparison.changed-comparison.shared;
      }
      const point={t,made:source?.made,atm:s.atm,signal,priceKey,net:a.net,px:positive(s.fut_ltp)&&ok(s.fut_trade_age_s)&&s.fut_trade_age_s>=0&&s.fut_trade_age_s<=3?s.fut_ltp:null,
        vol:s.fut_book?.ttq,bid:s.fut_bid,ask:s.fut_ask,quoteAt:ok(s.fut_age)?t-s.fut_age:null,
        oi:c?.oi,terms:c?.terms,depth:null};
      point.depth=historyDepth(s,c?.depth,q.keys,point);
      hist.push(point);
      while(hist.length && hist[0].t<t-100)hist.shift();
      exits(s,hist,ledger);
      const microView=hist.length<=512?fitMicro(point,hist,pairs,lags,mids):micro(point,hist);
      // One row per contract. The distress list is a subset of the same
      // rows, so no field OI change is described twice.
      const oiRows=writers(s,c,old,point.px);
      const distress=oiRows.filter(r=>r.oi<0&&r.through==='ask');
      distress.sort((x,y)=>x.oi-y.oi);
      // Keep the actual observed time, never the beginning of a bucket.
      // A missing or replaced level breaks continuity independently per side.
      const bucket=Math.floor(t/5),event=entry&&positive(entry.t_in)&&entry.t_in<=t?entry.t_in:null;
      const sup=wall?.support,res=wall?.resistance;
      const pointID=z=>z?.id??z?.level??null;
      const last=series.at(-1);
      if(!last||Math.floor(last[0]/5)<bucket||last[6]!==revision){
        series.push([t,sup?.strength??null,res?.strength??null,event&&Math.floor(event/5)===bucket?event:null,
          pointID(sup),pointID(res),revision,sup?.known??null,res?.known??null,
          sup?.failures??null,res?.failures??null,sup?.level??null,res?.level??null]);
      }else{
        if(event&&Math.floor(event/5)===bucket)last[3]=event;
        if(last[4]!==pointID(sup)||last[5]!==pointID(res))revision++;
      }
      while(series.length&&(series[0][0]<t-1800||series.length>361))series.shift();
      if(markerTimes.length||s.trades?.length||event!=null){
        const seen=new Set();
        for(const x of markerTimes)if(positive(x)&&x>=t-1800&&x<=t)seen.add(x);
        for(const p of s.trades||[]){
          const x=p.t_in;
          if(positive(x)&&x>=t-1800&&x<=t)seen.add(x);
        }
        if(event!=null&&event>=t-1800)seen.add(event);
        markerTimes=[...seen];
        if(markerTimes.length>400)markerTimes=markerTimes.slice(-400);
      }
      const markers=markerTimes.slice();
      const pivots=[];
      for(const k of desiredKeys){
        const px=source?.marks?.[k]?.[0];
        if(!positive(px)||!age(t,source.marks[k][1],5)||source.marks[k][1]>source.made)continue;
        const confirmed=a.rows[0].matrix?.swings?.rows?.[k];
        if(!confirmed)continue;
        for(let i=0;i<2;i++){
          const p=i?confirmed.low:confirmed.high;
          if(!p||!ok(p.rank)||!positive(p.line)||!p.known||p.known>s.now.slice(11,16))continue;
          pivots.push({k,kind:p.kind,known:p.known,t:p.t,level:p.line,gap:price(px-p.line),broke:p.broke,rank:p.rank,
            order:p.rank/(1+Math.abs(px-p.line)/Math.max(.05,px*.005))});
        }
      }
      pivots.sort((a,b)=>b.order-a.order);
      const distinct=[];
      for(const p of pivots){
        if(!distinct.some(o=>o.k===p.k&&Math.abs(o.level-p.level)<.1))distinct.push(p);
        if(distinct.length===3)break;
      }
      const watch=sorted[0];
      const opinion=entry?'Tracking '+entry.strike+' '+entry.rr+' at the full paper quantity.':
        watch?'The strongest eligible five-minute scenario is '+watch.k.replace('|',' ')+'. A move of '+watch.room+
          ' futures points to the nearest tested barrier gives '+watch.adverse+'% modelled net room with IV down one point.':
          !Number.isSafeInteger(s.slice_limit)||s.slice_limit<=0 ?
            'The feed omitted a valid order slice limit. Full-size cost comparisons are unavailable.':
          'No candidate clears the evidence, confirmation and full-size cost tests together. '+
          (rows.filter(r=>r.room).length?'Inspect the missing conditions by strike.':'The price path or execution evidence is incomplete.');
      const unavailable=ok(a.score)?null:!a.essential?'Need full top bid and matched 10s target response':
        a.coverage<75?'Covered weight below 75':'Selected queue evidence unavailable';
      // Idea 3 (docs 181): full-quantity exit, tracked price levels, impact what-if, six-model record.
      const queue=queueView(s,a,c,source?.made,byKey,q.rows,microView,pricing);
      return {queue,counts,desiredKeys,reason:unavailable,comparison,series,markers,revision,ledger,peak,warnings,opinion,market,terms,matched,
        oiClock:c?.oiClock==='field'?'field':null,monthly:c?.monthly,weekly:s.w0,next:s.w1,
        distress:distress.slice(0,3),writers:oiRows.slice(0,12),writersSeen:oiRows.length,
        oiBasis:'Field OI against the same contract’s quote 60–63s earlier · display only · the poll change is scored once in the open-interest row',
        oiFacts:a.rows[3].facts??null,sellerFacts:a.rows[5].facts??null,
        cost:costRows(s,byKey,entry?[id(entry.strike,entry.rr)]:desiredKeys,pricing),
        costBasis:entry?(entry.true_fill===true?'Account fill and booked buy charge against the displayed bid · modelled sell charges':
          'Held fill and quantity against the displayed bid · source reference price, modelled charges'):'One lot at the displayed ask and bid · not a full-size sweep',
        rank:sorted.length?null:{reason:entry?'A position is held · ranking compares flat candidates only':
          'No contract passes every test',why:Object.entries(rows.reduce((m,r)=>{m[r.why]=(m[r.why]||0)+1;return m;},{}))
          .sort((x,y)=>y[1]-x[1])},
micro:microView,pivots:distinct,common:source?.common||[],
        observer:{status:b?.status,attempts:b?.attempts,made:b?.made,stats:b?.stats,delay:b?.max_gap},
        books:q.rows.sort((x,y)=>Number(!!y.pulse)-Number(!!x.pulse)),rows,stress,
        route:selected?.route||(present?'independent':'waiting')};
    }
    return {sample};
  }
  // The dashboard needs just one read-only operation on an existing publication.
  // Do not install the observer's research/score hooks in the browser.
  if(typeof document!=='undefined' && document.currentScript?.hasAttribute?.('data-sale-only')){
    // One same-row snapshot from the existing tick socket. The ordinary
    // observer and the paper accounts never read this browser-only result.
    function tickExit(s,p,tick,d,sample,now){
      const n=p.qty,k=id(p.strike,p.rr),at=d.quote_s,stamp=d.depth_s;
      if(s.mode!=='live'||s.phase!=='CTS'||s.feed!=='LIVE'||s.blackout?.on||
         !units(s.lot_size)||n%s.lot_size||!units(s.slice_limit)||!positive(p.strike)||
         !rights.includes(p.rr)||p.key!==contract(s,p)||p.expiry!==s.w0||p.expiry<s.now?.slice(0,10)||
         !Number.isSafeInteger(d.id)||d.id!==p.id||d.id<0||!positive(sample)||sample>now+.001||
         !tick||tick.time!==at||!positive(at)||at<=p.t_in||at>sample)return null;
      const common={k,qty:n,held:true,bid:tick.bid,quoteAt:at,depthAt:stamp};
      const reject=(why,shown=0)=>({...common,why,topUnits:shown,
        exit:{verdict:'unknown',quoteAt:at,depthAt:stamp}});
      // Only the browser may recognise a repeat of a previously priced
      // bid within the card's retention window. Never price an aged book.
      const repeat=!age(now,at,3)||!age(now,stamp,3);
      const limit=repeat?window.ApexEvidence?.SALE?.fresh_s??3:3;
      if(stamp>sample||stamp<=p.t_in||
         !positive(tick.bid)||!positive(tick.ask)||tick.ask<tick.bid||!units(tick.bq)||
         !matchesDepth({bids:d.bids,asks:d.asks,stamp,received:at},now,sample,tick,limit))
        return reject('Waiting for matching bid depth');
      const bids=capped(d.bids,tick.bq),top=bids[0][1];
      // Never retain cheaper levels across a reduction or a price change.
      if(stamp+.00005<tick.revised || top<n && stamp+.00005<at && tick.bq<d.bids[0][1])
        return reject('Awaiting new depth',top<n?top:0);
      const w=walk(bids,n,false);
      if(!w||w.left)return reject('Depth short',w?.filled);
      if(repeat)return {...reject('Waiting for matching bid depth'),repeatAvg:w.money/n,repeatTop:Math.min(top,n)};
      return {...common,price:w.money/n,topUnits:Math.min(top,n),gross:w.money};
    }
    window.ApexHeldSale=function(s,tick,d,sample,now){
      const p=s?.pos,qty=p?.qty;
      if(!p || !units(qty) || !positive(p.t_in) || p.unresolved || p.stale || p.mark_stale || p.adjustment)return null;
      const hb=heldBasis(p,qty,s.slice_limit);
      if(hb.kind!=='account'||hb.unpriced)return null;
      // shadowQuote on a held leg uses the entire supplied quantity, the
      // existing depth clocks and the same sweep as a full-quantity exit.
      const q=d?tickExit(s,p,tick,d,sample,now):shadowQuote(s,p,p.t_in,null,false,true);
      if(!q||q.exit)return q;
      const k=id(p.strike,p.rr);
      if(q.why || !positive(q.price) || q.qty!==qty)return {k,qty,held:true,why:q.why,bid:q.bid,
        quoteAt:q.quoteAt,depthAt:q.depthAt,topUnits:q.topUnits};
      const gross=q.gross??qty*q.price,charge=fees(qty,gross,false,s.slice_limit);
      const top=q.topUnits===qty;
      return {k,qty,held:true,exit:{verdict:top?'top':'sweep',quoteAt:q.quoteAt,depthAt:q.depthAt,
        top:{price:q.bid,avg:top?q.price:null,units:q.topUnits},sweep:{units:qty,avg:q.price}},
        result:heldResult(hb,qty,gross,charge)};
    };
    return;
  }
  window.ApexResearch={pauseCauses,create,writers,costContext,move,required,sweep,fees,scenarios,termView,termChanges,priceCandidate,exits,affordable,micro,bookEvents,origin,
    walk,proceeds,exitView,impact,models,heldBasis,heldResult,shadowQuote};
})();
