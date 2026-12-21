/* Side Watch observations and independent futures zones. No order, network or DOM hooks. */
(() => {
  "use strict";
  const valid = x => Number.isFinite(x) && x > 0;
  const price = x => x.toFixed(2);
  const absent = (reason, items = []) => ({value:null, quality:0, pending:true, detail:"Unavailable", reason, items});
  const clock = t => typeof t === "string" && /^([01]\d|2[0-3]):[0-5]\d$/.test(t)
    ? 3600 * Number(t.slice(0,2)) + 60 * Number(t.slice(3)) : NaN;
  const OPEN = 33300;
  function anchor(s, side, sw, now, swings) {
    const missing = why => absent(why, ["Waiting for the previous 09:15 anchor, a whole opposing 15m sample below it, a 5m bounce and 1m follow-through."]);
    const day = s.now.slice(0,10);
    if (!sw || sw.day !== day || !s.w0 || sw.expiry !== s.w0) return missing("No matching Side Watch day and weekly expiry.");
    if (sw.ok !== true || !/^\d{4}-\d\d-\d\d$/.test(sw.asof) || sw.asof >= day)
      return missing(sw.why || "Previous-session anchor unavailable.");
    const t = clock(sw.t);
    // The existing Side Watch worker publishes once per minute. Its cached
    // state may carry yesterday's verdict across many touching candles.
    if (!(t > OPEN && t <= now && now - t <= 90) ||
        (valid(s.published_s) && !(valid(sw.made) && sw.made <= s.published_s && s.published_s - sw.made <= 90)))
      return missing("Side Watch is stale or ahead of the live clock.");
    const o = side === "CE" ? "PE" : "CE", a = sw.samples;
    if (!a || a.t !== sw.t) return missing("No age-checked option samples in this Side Watch update.");
    const own = a[side], opp = a[o], items = [];
    const clean = (r, rr) => r?.side === rr && valid(r.strike) && valid(r.px) && valid(r.line)
      && valid(r.today) && r.strike === (rr === "CE" ? sw.call : sw.put)?.strike;
    if (!clean(own, side) || !clean(opp, o)) return missing("The watched pair lacks fresh option or volume observations.");
    if (s.pos?.rr === side && s.pos.expiry && s.pos.expiry !== sw.expiry)
      return missing("The held option is from a different expiry than Side Watch.");
    const substitute = [sw.call, sw.put].filter(r => valid(r.want) && r.strike !== r.want);
    const held = s.pos?.rr === side ? s.pos.strike : null;
    for (const r of substitute) items.push(r.strike + " " + r.side + " substitutes for " + r.want + " " + r.side + ".");
    for (const r of [own, opp]) {
      const pivots = Array.isArray(r.pivots) ? r.pivots.filter(p => valid(p?.line) && clock(p.t) >= OPEN && clock(p.known) <= t
        && clock(p.known) - clock(p.t) >= 180 && ["high", "low"].includes(p.kind)).slice(0,2) : [];
      const covered = !!swings?.rows?.[r.strike+'|'+r.side];
      items.push(r.strike + " " + r.side + " ₹" + price(r.px) + " · " + sw.asof + " 09:15 ₹" + price(r.line) +
        " · today ₹" + price(r.today) + (covered ? "" : pivots.length ? " · " + pivots.map(p => p.kind + " " + p.t +
        " (known " + p.known + ") ₹" + price(p.line)).join(" · ") : " · swing anchors unavailable"));
    }
    const five = OPEN + Math.floor((t - OPEN - 60) / 300) * 300;
    const prior = OPEN + Math.floor((five - OPEN - 300) / 900) * 900;
    const latest = OPEN + Math.floor((t - OPEN) / 900) * 900;
    const good = (bar, end) => !!bar && end > OPEN && end <= t && clock(bar.t) === end && valid(bar.close) &&
      valid(bar.line) && valid(bar.high) && bar.high >= bar.close &&
      ["below","stayed_below","stayed_above","bounce"].every(k => typeof bar[k] === "boolean");
    const below = bar => bar.below && bar.stayed_below && bar.high < bar.line;
    const has15 = good(opp.latest,latest), hasPrior = good(opp.prior,prior);
    const hasFive = good(own.five,five), hasOne = good(own.one,five+60);
    const bounce = (x,y) => good(y.prior,prior) && good(x.five,five) && below(y.prior)
      && x.five.bounce && x.five.close > x.five.line;
    const follow = (x,y) => bounce(x,y) && good(x.one,five+60) && x.one.stayed_above && x.one.close > x.five.close;
    const aligned = own.px > own.line && opp.px < opp.line;
    const opposite = good(own.latest,latest) && below(own.latest) && follow(opp,own) && own.px < own.line && opp.px > opp.line;
    const complete = ((has15 && below(opp.latest) && follow(own,opp) && aligned) || opposite) && !substitute.length;
    const test = !good(opp.latest, latest) ? "15m sample pending or incomplete"
      : o + " 15m to " + opp.latest.t + " · high ₹" + price(opp.latest.high) + " vs ₹" + price(opp.latest.line) +
        (below(opp.latest) ? " · below throughout" : opp.latest.below && !opp.latest.stayed_below
          ? " · under the closing line but touched or crossed the moving line" : " · full clearance unverified");
    items.push(test + ".");
    let step = "The latest sampled sequence held.";
    if (opposite) step = "The sampled " + o + " sequence held against this " + side + ".";
    else if (!has15 || !below(opp.latest)) step = "Waiting for a complete " + o + " 15m sample under its line.";
    else if (!hasPrior || !below(opp.prior)) step = "The 15m test must precede the bounce. Waiting for a new sequence.";
    else if (!bounce(own,opp)) step = "Waiting for a 5m " + side + " touch, reclaim and higher close.";
    else if (!follow(own,opp)) step = "Waiting for the next 1m sample to hold above the line and extend the bounce.";
    else if (!aligned) step = "The latest pair has lost alignment after the bounce.";
    else if (substitute.length) step = "This sequence uses a substitute strike. Original-pair confirmation is unavailable.";
    items.push((hasPrior ? o + " " + opp.prior.t + " " + (below(opp.prior) ? "cleared" : "unconfirmed") : "Prior 15m pending") +
      " · " + (hasFive ? side + " " + own.five.t + (own.five.bounce ? " bounced" : " no bounce") : "5m pending") +
      " · " + (hasOne ? own.one.t + (follow(own,opp) ? " extended" : " no confirmed extension") : "1m pending") + ".");
    if (valid(a.future?.mid) && valid(a.future?.today))
      items.push("Futures mid " + price(a.future.mid) + " · today’s VWAP " + price(a.future.today) + ". Context only.");
    if (Array.isArray(a.near)) for (const rr of [side,o]) {
      const strikes = a.near.filter(r => r?.side === rr && valid(r.strike) && valid(r.px) && valid(r.line)).slice(0,4);
      if (strikes.length) items.push(rr + " vs prior anchor, 1 OTM to 2 ITM · " + strikes.map(r => {
        const pct = 100 * (r.px / r.line - 1);
        return r.strike + " " + (pct > 0 ? "+" : "") + pct.toFixed(1) + "%";
      }).join(" · "));
    }
    items.push("One-second samples as of " + sw.t + ". Intrasecond wicks cannot be confirmed.");
    // Each leg can own 20 location points. The 15m context, ordered reclaim
    // and next-minute extension supply separate, bounded confirmation steps.
    const score = 20 * (Math.sign(own.px - own.line) - Math.sign(opp.px - opp.line))
      + 25 * (Number(has15 && below(opp.latest)) - Number(good(own.latest,latest) && below(own.latest)))
      + 20 * (Number(bounce(own,opp)) - Number(bounce(opp,own)))
      + 15 * (Number(follow(own,opp)) - Number(follow(opp,own)));
    const quality = (.3 + .1 * (has15 + good(own.latest,latest)) + .075 * (hasPrior + good(own.prior,prior))
      + .075 * (hasFive + good(opp.five,five)) + .05 * (hasOne + good(opp.one,five+60)))
      * (substitute.length ? .7 : 1);
    const location = r => r.px > r.line ? "above" : r.px < r.line ? "below" : "at";
    const result = {value:score, quality, pending:!complete, detail:"At " + sw.t + " the " + own.strike + " " + side +
      " was " + location(own) + " its prior-session AVWAP and the " + opp.strike + " " + o +
      " was " + location(opp) + " its own.", reason:step, items};
    function forStrike(strike) {
      if (!valid(strike) || strike === own.strike) return result;
      const label = (held === strike ? "Held " : "Selected ") + strike + " " + side;
      const scope = label + " differs from the " + own.strike + " " + side + " reference.";
      return {...result, quality:quality*.6, pending:true, reason:scope + " Confirmation applies to the reference pair only.",
        items:[step, ...items]};
    }
    return {...forStrike(held), forStrike, referenceStrike:own.strike};
  }

  // One price history per exact instrument. A pivot creates a candidate,
  // never a scored reaction. Only a later departure, retest and escape count.
  const desks=new Map();
  function reset() { desks.clear(); }
  function observe(s, now, px, id='FUT') {
    const key=[s.now.slice(0,10),s.w0,s.mode,s.reconnects,s.blackout?.gaps_today].join('/');
    let d=desks.get(id);
    if (!d || d.key !== key || now < d.t || now - d.t > 5) {
      d = {key,t:-1,serial:0,zones:[],bars:[],diff:[],pair:null};
      desks.set(id,d);
    }
    if (now === d.t) return d;
    d.t = now;
    const future=id==='FUT';
    const w = future ? (valid(s.domino?.sigma15) ? Math.max(1.5, Math.min(6, s.domino.sigma15 / 2)) : 3) :
      Math.max(.15,Math.min(3,px*.004));
    function add(level, kind) {
      if (!valid(level)) return null;
      const match = d.zones.find(z => Math.abs(z.p - level) <= z.w+w);
      if (match) return match;
      const zone = {id:++d.serial, p:level, kind, w, arm:0, touch:null, reactions:[], created:now};
      d.zones.push(zone);
      return zone;
    }
    function record(z, side, travel, delay) {
      z.reactions.push({t:now, side, travel:travel / z.w, delay});
      if (z.reactions.length > 8) z.reactions.shift();
    }
    // Require a real departure before the next visit. Passing through a
    // level without first testing it from outside the band earns nothing.
    for (const z of d.zones) {
      const distance = px - z.p;
      z.reactions = z.reactions.filter(r => now - r.t < 900);
      if (z.touch !== null) {
        if (distance * z.arm >= 2.5 * z.w && now - z.touch <= 90) {
          record(z,z.arm,Math.abs(distance),now-z.touch);
          z.touch = null;
        } else if (distance * z.arm <= -2 * z.w || now - z.touch > 90) {
          z.touch = null;
          z.arm = 0;
        }
      }
      if (Math.abs(distance) >= 2.5 * z.w) {
        z.arm = Math.sign(distance);
        z.touch = null;
        if (z.reactions.length && z.reactions[0].side !== z.arm) z.reactions = [];
      } else if (z.arm && z.touch === null && Math.abs(distance) <= z.w) z.touch = now;
    }
    if(future){
      add(s.fut_hi,"session high");
      add(s.fut_lo,"session low");
      add(s.fut_prev,"previous close");
    }
    const grid=future?100:px<100?5:10;
    add(Math.floor(px/grid)*grid,"round");
    add(Math.ceil(px/grid)*grid,"round");
    // Two complete 15-second buckets on each shoulder. A swing becomes
    // knowable only on closure of the second bucket to its right.
    const index = Math.floor(now / 15);
    let b = d.bars[d.bars.length - 1];
    if (!b || b.index !== index) {
      if (d.bars.length === 5 && d.bars.every((x,i) => x.n >= 10 && x.index===index-5+i)) {
        for (const side of [1,-1]) {
          const v = d.bars.map(x => side === 1 ? x.lo : -x.hi);
          const level = v[2] * side;
          const move = (px - level) * side;
          if (v[2] >= Math.min(v[1],v[3]) || v[2] + w > Math.min(v[0],v[4]) || move < 2.5 * w) continue;
          add(level,side === 1 ? "swing low" : "swing high");
        }
        d.bars.shift();
      } else if (d.bars.length >= 5) d.bars.shift();
      b = {index,lo:px,hi:px,n:0};
      d.bars.push(b);
    }
    b.n++;
    b.lo = Math.min(px,b.lo);
    b.hi = Math.max(px,b.hi);
    d.zones = d.zones.filter(z => z.reactions.length || now - z.created < 900)
      .sort((a,b) => Math.abs(px-a.p) - Math.abs(px-b.p)).slice(0,48);
    function nearest(side) {
      const z = d.zones.find(z => (px - z.p) * side >= 0 && z.reactions.some(r => r.side === side));
      if (!z) return null;
      const r = z.reactions.filter(v => v.side === side);
      const age = now - r[r.length - 1].t;
      const response = r.reduce((sum,x) => sum + .35 * Math.min(x.travel / 6,1) + .2 / (1+x.delay/45),0) / r.length;
      const defence = (.2 + .25 * Math.min(r.length / 3,1) + response) * Math.exp(-age / 900);
      const distance = Math.abs(px - z.p);
      return {z, count:r.length, distance, strength:Math.round(100 * defence / (1 + distance / (6*z.w)))};
    }
    d.sup = nearest(1);
    d.res = nearest(-1);
    const pair = d.sup && d.res ? d.sup.z.id + "/" + d.res.z.id : null;
    if (pair !== d.pair) { d.pair = pair; d.diff = []; }
    if (pair) {
      d.diff.push([now,d.sup.strength - d.res.strength]);
      while (d.diff.length && now - d.diff[0][0] > 900) d.diff.shift();
    }
    d.px = px;
    return d;
  }

  function structure(s,side,now,source) {
    let pos=0,neg=0,quality=0,matched=0,available=0;
    const items=[],tested=[],active=new Set(['FUT']);
    const direction=side==='CE'?1:-1;
    const usable=x=>Number.isFinite(x)&&x>=0&&x<=5;
    const account=(d,sign,weight)=>{
      for(const [zone,multiplier] of [[d.sup,sign],[d.res,-sign]]){
        if(!zone)continue;
        const budget=.5*weight*Math.min(1,.5+.125*(zone.count-1));
        const effect=budget*zone.strength;
        if(multiplier>0)pos+=effect;else neg+=effect;
        quality+=budget;
      }
    };
    let room=null,d=null;
    if(valid(s.fut_ltp)&&usable(s.fut_age)&&usable(s.fut_trade_age_s) &&
       (s.fut_trade_stamp_s==null || usable(s.published_s-s.fut_trade_stamp_s))) {
      const lag=s.fut_trade_stamp_s==null ? 0 : Math.floor(s.published_s)-Math.floor(s.fut_trade_stamp_s);
      d=observe(s,now-lag,s.fut_ltp);
      account(d,direction,.6);
      items.push('Nifty futures '+price(d.px)+' · sampled once a second while the page is open.');
      for(const [name,z] of [['Support',d.sup],['Resistance',d.res]]) {
        items.push(z ? name+' '+price(z.z.p)+' · '+z.z.kind+' · '+z.count+' reactions · '+
          price(z.distance)+' points away · strength '+z.strength+'/100.' : name+' needs an observed reaction.');
      }
      room=direction>0?d.res:d.sup;
      if(d.sup&&d.res){
        const changes=[],delta=d.sup.strength-d.res.strength;
        for(const span of [30,180,300,900]) {
          const old=d.diff.find(r=>r[0]>=now-span);
          if(old && old[0]<=now-span+2)
            changes.push((span===30?'30s':span/60+'m')+' '+(delta>old[1]?'+':'')+(delta-old[1]));
        }
        items.push('Support minus resistance '+delta+(changes.length?' · changes '+changes.join(' · '):' · changes restart with each new pair.'));
      }
    }else{
      desks.delete('FUT');
      items.push('Fresh Nifty futures last trade or quote age unavailable.');
    }
    // Only sample actual marks. AVWAP levels, pivot ranks, queues and OI
    // never enter these price histories. Same report seen twice is one visit.
    if(source?.marks && source.expiry===s.w0 && valid(s.atm) && source.generation===s.reconnects &&
       Number.isInteger(source.generation) && s.published_s-source.made<=3.5){
      for(const rr of ['CE','PE']) for(const step of [0,1,2,-1]){
        const key=(s.atm+(rr==='CE'?-50:50)*step)+'|'+rr;
        const mark=source.marks[key];
        if(!Array.isArray(mark)||!valid(mark[0])||!valid(mark[1])||mark[1]>source.made||
           !usable(s.published_s-mark[1])||s.published_s-mark[1]>now-OPEN)continue;
        active.add(key);available++;
        const a=observe(s,now-Math.floor(s.published_s)+Math.floor(mark[1]),mark[0],key);
        if(!a.sup&&!a.res)continue;
        matched++;
        account(a,rr===side?1:-1,.05);
        const line=z=>z?'₹'+price(z.z.p)+' ('+z.strength+'/100)':'untested';
        tested.push(key.replace('|',' ')+' · support '+line(a.sup)+' · resistance '+line(a.res));
      }
    }
    for(const key of desks.keys()) if(!active.has(key))desks.delete(key);
    const scope=matched+'/8 tested'+(d?.sup || d?.res?' · Fut':'');
    items.push(...tested,available+'/8 fresh premiums. Only a separate retest and departure earn credit. A missing side leaves its weight unused.');
    if(!quality)return {...absent('Waiting for a confirmed price retest in the future or options.',items),scope};
    const context=d?'Futures support '+(d.sup?d.sup.strength+'/100':'untested')+' and resistance '+(d.res?d.res.strength+'/100':'untested')+'.':'Futures are unavailable.';
    const reason=room?'The nearest tested futures '+(direction>0?'resistance':'support')+' is '+price(room.distance)+' points away.':
      'The next futures barrier is unconfirmed.';
    return {value:Math.max(-100,Math.min(100,(pos-neg)/quality)),quality:Math.min(1,quality),scope,
      overlap:.15*Math.min(pos,neg),detail:context+' '+matched+'/8 premiums have independent reactions.',reason,items};
  }

  // One fixed 15-point budget, shared by all candidate strikes in this frame.
  // A session and a swing at the same price get one location comparison.
  const signed = n => (n>0?'+':'') + Number(n.toFixed(2));
  const roles = ['ATM','1 ITM','2 ITM','1 OTM'];
  function exposure(px,session,pivots,scale,sign) {
    const seen=new Set();
    let gross=0;
    const family=lines=>{
      let count=0, balance=0, directional=0;
      for(const line of lines) {
        if(!valid(line)) continue;
        const tick=Math.round(line*20);
        if(seen.has(tick)) continue;
        seen.add(tick); count++;
        const gap=Math.round(px*20)-tick;
        if(Math.abs(gap)>1){balance+=Math.sign(gap);directional++;}
      }
      if(count)gross+=scale*directional/count;
      return count ? sign*scale*balance/count : null;
    };
    const open=family(session), swing=family(pivots);
    const points=(open||0)+(swing||0);
    return {px,open,swing,points,overlap:Math.max(0,(gross-Math.abs(points))/2),prior:session[1],
      capacity:scale*(Number(open!==null)+Number(swing!==null))};
  }

  function basket(s,side,first,now) {
    const a=first.source, m=first.matrix, day=s.now.slice(0,10);
    const unavailable=why=>absent(why,['AVWAP requires dated, fresh observer prices. Missing charts receive no points.']);
    if(!a || !m || !a.marks || !valid(s.atm) || s.feed!=='LIVE' || a.generation!==s.reconnects ||
        !Number.isInteger(a.generation) || a.made>s.published_s || s.published_s-a.made>3.5)
      return unavailable('Waiting for a fresh AVWAP price snapshot from the current connection.');
    if(!s.w0 || s.w0<day || (s.pos?.expiry && s.pos.expiry!==s.w0) ||
       (s.pos?.key && s.pos.key!==`NIFTY|OPT|${s.w0}|${s.pos.strike}|${s.pos.rr}`))
      return unavailable('The held contract and active AVWAP expiry do not match.');
    const dir=side==='CE'?1:-1, opposite=side==='CE'?'PE':'CE';
    const current=key=>{
      const pair=a.marks[key];
      if(!Array.isArray(pair)) return;
      const [px,at]=pair;
      if(valid(px) && valid(at) && at<=a.made && s.published_s-at<=5 && s.published_s-at<=now-OPEN)
        return px;
    };
    const expected=a.expiry===s.w0;
    const option=(strike,rr)=>{
      const key=strike+'|'+rr, px=current(key), lines=a.options?.[key], swing=m.swings?.rows[key];
      if(!expected || !px || !Array.isArray(lines) || !valid(lines[0])) return null;
      const reading=exposure(px,lines.slice(0,3),[swing?.high?.line,swing?.low?.line],.5,rr===side?1:-1);
      const raw=a.swings?.rows?.[key];
      if(valid(lines[1]) && swing?.minutes>=21 && raw?.timing &&
          ['latest','prior','bounce','follow'].every(k=>typeof raw.timing[k]==='boolean'))
        reading.timing=raw.timing;
      return reading;
    };
    const f=a.future, fp=current('FUT');
    const future=fp && valid(f?.today) && typeof f.expiry==='string' && f.expiry>=day &&
        [s.fut_age,s.fut_trade_age_s].every(v=>Number.isFinite(v) && v>=0 && v<=5) ?
      exposure(fp,[f.today,f.previous,f.second],first.futurePivots,1.5,dir) : null;
    const pairs=[], byStrike=new Map();
    let plus=0,minus=0,covered=0,withSide=0,against=0,observed=0,paths=0,matched=0;
    function record(points,budget,overlap=0) {
      covered+=budget;
      plus+=Math.max(0,points)+overlap; minus+=Math.max(0,-points)+overlap;
    }
    const path=(buy,sell)=>sell.timing.prior && sell.timing.latest && buy.timing.bounce &&
      buy.timing.follow && buy.px>buy.prior && sell.px<sell.prior;
    for(const step of [0,1,2,-1]) {
      const ce=s.atm-step*50,pe=s.atm+step*50;
      const call=option(ce,'CE'),put=option(pe,'PE');
      const own=dir===1?call:put,opp=dir===1?put:call;
      for(const leg of [call,put]) {
        if(!leg) continue;
        observed++;
        withSide+=Number(leg.points>0); against+=Number(leg.points<0);
        record(leg.points,leg.capacity,leg.overlap);
      }
      // Only one ordered event per moneyness pair. Rechecks of the same
      // 15-minute bar and individual 5/1 minute stages never add votes.
      let sequence=null;
      if(own?.timing && opp?.timing) {
        sequence=Number(path(own,opp))-Number(path(opp,own));
        record(sequence,1); paths++; matched+=Number(sequence!==0);
      }
      const row={label:roles[pairs.length],ce,pe,call,put,own,opp,sequence};
      pairs.push(row); byStrike.set(dir===1?ce:pe,row);
    }
    const optionNet=plus-minus;
    if(future) record(future.points,future.capacity,future.overlap);
    const scope=observed+'/8 · '+(future?'Fut':'No fut');
    const breakdown={pairs,future,through:m.swings?.through,covered,side};
    if(!covered) return {...unavailable('No fresh option or futures AVWAP prices are available.'),scope,breakdown};
    const net=plus-minus;
    const disagree=!!future && future.points*optionNet<0;
    const result={scope,breakdown,value:Math.max(-100,Math.min(100,100*net/covered)),quality:covered/15,
      overlap:Math.min(plus,minus),
      items:[`${paths}/4 pairs have complete chart samples. ${matched} show an ordered setup. Only the eight specified contracts and Nifty futures can add points.`,
        'Each option has half a point for opening lines and half for distinct swings. Each pair has one point for the whole 15/5/1 sequence. Futures have three points.']};
    const futureText=future ? `Nifty futures at ${price(fp)} are ${fp>f.today?'above':fp<f.today?'below':'at'} today's ${price(f.today)} anchor (${signed(future.points)} pts).` :
      'A fresh futures comparison is missing.';
    const againstPairs=pairs.filter(r=>(r.call?.points||0)+(r.put?.points||0)+(r.sequence||0)<0)
      .map(r=>r.label);
    const objections=againstPairs.length?` Opposing pairs include ${againstPairs.join(', ')}.`:'';
    const counts=observed?`Of ${observed}/8 fresh options, ${withSide} support this ${side==='CE'?'call':'put'}, ${against} oppose and ${observed-withSide-against} are balanced.`:'No matching option prices are fresh.';
    const common=`AVWAP contributes ${signed(net)} of 15 points. ${counts}${objections} ${futureText}`;
    function fit(k) {
      const r=byStrike.get(k);
      let pending=true, reason, leg='';
      if(!r) reason='The selected strike is outside the eight scored contracts. Its confirmation is unavailable.';
      else {
        const other=(dir===1?r.pe:r.ce)+' '+opposite;
        const title=k+' '+side;
        if(r.own) leg=` ${title} trades at ₹${price(r.own.px)}`+(valid(r.own.prior)?
          ` against its previous-session line of ₹${price(r.own.prior)}.`:' with no previous-session line.');
        const pivots=m.swings?.rows[k+'|'+side];
        const nearest=r.own && [pivots?.high,pivots?.low].filter(Boolean)
          .sort((x,y)=>Math.abs(x.line-r.own.px)-Math.abs(y.line-r.own.px))[0];
        if(r.own && nearest) {
          const gap=r.own.px-nearest.line;
          leg+=` It is ${Math.abs(gap)<.005?'at':'₹'+price(Math.abs(gap))+(gap>0?' above':' below')} the ₹${price(nearest.line)} AVWAP from the ${nearest.t} swing ${nearest.kind}.`;
        }
        if(!r.own || !r.opp) reason=`The ${r.label} pair needs fresh prices for both ${title} and ${other}.`;
        else if(r.sequence===null) reason=`${title} and ${other} need complete 15m, 5m and 1m samples against their previous-session anchors.`;
        else if(r.sequence) {
          const buy=r.sequence>0?title:other,sell=r.sequence>0?other:title;
          reason=`${sell} held below its prior anchor for a full 15m sample before ${buy} bounced over 5m and extended for 1m.`;
          pending=!future || disagree || future.points*r.sequence<=0 || optionNet*r.sequence<=0;
          if(!future) reason+=' Futures confirmation is unavailable.';
          else if(!future.points || !optionNet) reason+=' Options and futures have yet to agree on a direction.';
          else if(pending && !disagree) reason+=' The wider readings conflict with this sequence.';
        } else if(!r.opp.timing.prior || !r.opp.timing.latest) reason=`${other} needs a full 15m sample below its prior anchor before the bounce and must still pass the latest 15m check.`;
        else if(!r.own.timing.bounce) reason=`${other} cleared its 15m test. Waiting for ${title} to touch and reclaim its own line over 5m.`;
        else if(!r.own.timing.follow) reason=`${title} bounced but the next 1m sample did not hold above its line and extend the bounce.`;
        else reason=`${title} and ${other} no longer straddle their prior anchors in the required direction.`;
      }
      if(disagree) reason+=' The options and futures point in opposite directions.';
      return {...result,detail:common+leg,reason,pending,confirmation:r?.sequence};
    }
    return {...fit(s.pos?.strike??s.atm),forStrike:fit};
  }

  // Display and score use the same fresh, confirmed lines.
  function addPivots(row,pivots,end,minutes) {
    const earliest=Math.max(OPEN,end-60*minutes);
    for(const p of pivots) {
      if(!['high','low'].includes(p?.kind) || !valid(p.line)) continue;
      const start=clock(p.t), known=clock(p.known);
      if(start>=earliest+120 && known===start+180 && known<=end) row[p.kind]=p;
    }
  }
  function optionSwings(s,a,sw,focus) {
    const data=a.swings, end=clock(data?.through);
    const now=clock(s.now.slice(11,16))+Number(s.now.slice(-2));
    if(!data?.rows || !(end>=OPEN && now>=end && now-end<=65)) return;
    const rows={};
    for(const key of focus) {
      const [k,rr]=key.split('|'), r=data.rows[key];
      const step=(Number(k)-s.atm)/(rr==='CE'?-50:50);
      const role=valid(s.atm) ? ({'-1':'1 OTM',0:'ATM',1:'1 ITM',2:'2 ITM'})[step] : null;
      const row=rows[key]={name:k+' '+rr, role:role||'Extra', minutes:null};
      if(r && Number.isInteger(r.minutes) && r.minutes>=0 && r.minutes<=45 &&
          r.minutes*60<=end-OPEN && Array.isArray(r.pivots)) {
        row.minutes=r.minutes;
        const span=Number.isInteger(r.span) && r.span>=r.minutes && r.span<=45 ? r.span : r.minutes;
        if(r.minutes>=5) addPivots(row,r.pivots,end,span);
      }
      // Retain the original reference calculation at the same minute if
      // Side Watch already has a confirmed swing for that exact contract.
      const ref=sw?.samples?.[rr];
      if(sw?.ok===true && sw.day===a.day && sw.expiry===a.expiry && sw.t===data.through &&
          sw.samples?.t===sw.t && sw.made<=s.published_s && s.published_s-sw.made<=90 &&
          ref?.side===rr && ref.strike===Number(k) && ref.strike===sw[rr==='CE'?'call':'put']?.strike &&
          Array.isArray(ref.pivots) && ref.pivots.length) {
        addPivots(row,ref.pivots,end,45);
      }
    }
    return {through:data.through,rows};
  }
  function extra(s, side, aux, strike) {
    const day=s.now.slice(0,10), when=s.published_s;
    const feed=s.mode==='live' && Array.isArray(window.niftyBreadth) && window.niftyBreadth.find(b=>
      b?.day===day && valid(b.made) && b.made<=when && when-b.made<=3.5);
    const a=feed?.anchors;
    if(!a || a.day!==day || !valid(a.made) || a.made>feed.made || when-a.made>6 ||
       !(a.second<a.previous && a.previous<day))
      return {items:['Swing and two-session anchors · waiting for fresh observer data.']};
    const f=a.future||{}, items=[], futurePivots=[];
    const matrix={day,previous:a.previous,second:a.second,expiry:a.expiry,future:f.expiry,
      rows:[['Nifty fut',f.today,f.previous,f.second]],selected:null};
    items.push('Session AVWAPs use exchange day averages and volume. A dash means a fresh price or same-contract history is missing.');
    if (Array.isArray(f.pivots) && f.pivots.length) {
      for(const p of f.pivots) if(valid(p?.line) && ['high','low'].includes(p.kind) &&
          clock(p.start)>=OPEN+120 && clock(p.known)-clock(p.start)===180 && clock(p.known)<=clock(s.now.slice(11,16))) {
        futurePivots.push(p.line);
        items.push('Futures swing '+p.kind+' at '+p.start+' · AVWAP '+price(p.line)+' · confirmed '+p.known+' · 1m HLC3.');
      }
    } else items.push('Futures swing anchors · need a fresh, confirmed pivot with two completed bars after it.');
    if (Object.values(f.methods||{}).some(x=>String(x).includes('HLC3')))
      items.push('Futures history includes a 1m typical-price estimate through 15:30. No roll adjustment.');
    if(a.expiry!==s.w0 || !a.options || (s.pos?.expiry && s.pos.expiry!==a.expiry)) {
      items.push('Option anchors · matching weekly expiry unavailable.');
      return {items,matrix,source:a,futurePivots};
    }
    const focus=new Set();
    for(const rr of [side,side==='CE'?'PE':'CE']) {
      if(valid(s.atm)) for (const n of [0,1,2,-1]) focus.add((s.atm+n*(rr==='CE'?-50:50))+'|'+rr);
    }
    if(valid(strike)) focus.add(strike+'|'+side);
    const sw=aux?.sideWatch;
    if(sw?.day===day && sw.expiry===s.w0 && sw.made<=when && when-sw.made<=90) {
      for(const k of ['call','put']) if(valid(sw[k]?.strike)) focus.add(sw[k].strike+'|'+(k==='call'?'CE':'PE'));
    }
    matrix.swings=optionSwings(s,a,sw,focus);
    for(const key of focus) {
      const row=a.options[key];
      if(key===strike+'|'+side) matrix.selected=key.replace('|',' ');
      matrix.rows.push([key.replace('|',' '),row?.[0],row?.[1],row?.[2]]);
    }
    return {items,matrix,source:a,futurePivots};
  }

  function levels(s, side, aux) {
    const date = s?.now;
    const now = typeof date === "string" && /^\d{4}-\d\d-\d\d \d\d:\d\d:[0-5]\d$/.test(date)
      ? clock(date.slice(11,16)) + Number(date.slice(-2)) : NaN;
    const close = clock(s?.fo_close);
    if (!(now >= OPEN && now < (Number.isFinite(close) ? close : 55800)) || !["CE","PE"].includes(side)
        || s?.blackout?.on !== false || s.health?.lag_s > 5) {
      reset();
      return {anchor:absent("Live market time or fresh data unavailable."), structure:absent("Live market time or fresh data unavailable.")};
    }
    const initial=s.pos?.strike ?? s.atm, first=extra(s,side,aux,initial);
    const base=s.mode==='live'?basket(s,side,first,now):anchor(s,side,aux?.sideWatch,now,first.matrix?.swings);
    const extend=(r,k)=>{
      const more=k===initial ? first : extra(s,side,aux,k);
      return {...r,matrix:more.matrix,items:[...more.items,...r.items]};
    };
    const reading=extend(base,initial);
    reading.forStrike=(k,display=true)=>{
      const fitted=base.forStrike?.(k)??base;
      return display ? extend(fitted,k) : fitted;
    };
    return {anchor:reading, structure:structure(s,side,now,first.source)};
  }
  levels.reset = reset;
  window.ApexLevels = levels;
})();
