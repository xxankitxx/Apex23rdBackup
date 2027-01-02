/* Side Watch observations and independent futures zones. No order, network or DOM hooks. */
(() => {
  "use strict";
  const valid = x => Number.isFinite(x) && x > 0;
  const price = x => x.toFixed(2);
  // Number(x.toFixed(d)) without printing and parsing the number again. The scaled value
  // must be clearly nearer one integer; a near tie, a huge or a non-finite number takes the old way.
  const P10=[1,10,100,1000,10000];
  const near=(x,d)=>{
    const m=P10[d], r=x*m, n=Math.round(r);
    return Math.abs(r-n)<.4999 && Math.abs(n)<1e11 ? (x===0 ? 0 : n/m) : Number(x.toFixed(d));
  };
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

  // One price history per exact instrument. A source (session extreme,
  // swing, AVWAP line, OI wall, resting depth, volume node, round number)
  // only creates a CANDIDATE. Only a later departure, retest and escape is a
  // demonstrated defence, and only that earns directional points.
  // HORIZON: how long a resolved test stays on a level's record.
  // TAU: e-folding time of its weight. SWING_TTL: life of an untested swing.
  const HORIZON=2700, TAU=900, SWING_TTL=900;
  const desks=new Map();
  function reset() { desks.clear(); }
  // A distrusted interval (blackout, late engine, closed market) breaks the
  // rolling inputs on the next sample. The dated record of each level stays.
  // This is also levels.interrupt(), the model's call for a reconnect, gap,
  // blackout, feed not LIVE, paused inputs or an unresolved held position.
  function pause() { for(const d of [...desks.values(),...cross.values()]) d.hold=true; }
  // A desk resets on a true rewind and does not sample a late print.
  // Its observations therefore expire in insertion order, including
  // gap failures. Keep the private arrays until an entry actually expires.
  function expire(events, now) {
    let n=0;
    while(n<events.length && now-events[n].t>=HORIZON)n++;
    if(n)events.splice(0,n);
  }
  function orderZones(zones, px) {
    // Most charts stay in distance order between two prices. Keep the
    // insertion order at equal distance (it decides the first match).
    let kept=0, last=-1, ordered=true;
    for(let i=0;i<zones.length;i++){
      const z=zones[i];
      if(!z.src.size && !z.reactions.length && !z.fails.length)continue;
      const distance=Math.abs(px-z.p);
      if(distance<last)ordered=false;
      last=distance;
      if(kept!==i)zones[kept]=z;
      kept++;
    }
    if(kept!==zones.length)zones.length=kept;
    if(!ordered)zones.sort((a,b)=>Math.abs(px-a.p)-Math.abs(px-b.p));
    if(kept>48)zones.length=48;
  }
  function observe(s, now, px, id='FUT', ctx=null, charts=desks) {
    // Up to 50 cash charts and the index use the same two session keys.
    // Only the worker owns an immutable publication. A fresh object is
    // installed before every call chain and discarded in its finally block.
    const active=window.observerInputs;
    const inputs=active?.state===s ? active : null;
    const hard=inputs?.levelHard??[s.now.slice(0,10),s.w0,s.mode].join('/');
    const soft=inputs?.levelSoft??[s.reconnects,s.blackout?.gaps_today].join('/');
    if(inputs && inputs.levelHard===undefined){inputs.levelHard=hard;inputs.levelSoft=soft;}
    let d=charts.get(id);
    // The feed accepts an exchange stamp up to two seconds older (feed_core.py px_ok).
    // A publication-clock rewind must never borrow a test from the future.
    const repaired=repair(), publication=s.published_s;
    const rewind=repaired && d && publication<d.publication;
    if (repaired && d && d.hard===hard && !rewind && now<d.t && d.t-now<=2) {
      if(d.publication!==publication)d.late++;
      d.publication=publication;
      // Keep completed tests through a reconnect. Wait for a current print before showing them.
      if(d.hold || d.soft!==soft)return null;
      return d;
    }
    if (!d || d.hard !== hard || rewind || now < d.t) {
      const cause=!d?'start':d.hard!==hard?'session':rewind?'clock rewind':'stamp rewind';
      d = {hard,soft,t:-1,serial:0,zones:[],bars:[],diff:[],pair:null,hist:[],gaps:0,since:now,gapAt:null,cause,late:0,
        vol:new Map(),volS:0,ttq:null,book:new Map(),ladder:[],up:null,down:null,speed:null};
      if(charts===desks)charts.set(id,d);
    } else if (d.soft !== soft || now - d.t > 5 && !ctx?.heard || d.hold) {
      // Reconnect or gap. Unseen prices cannot resolve a retest, so every
      // rolling input restarts. A level that held on one side and is now
      // clearly through on the other was broken while unobserved.
      d.cause=d.soft!==soft?'stream change':d.hold?'interruption':'sample gap';
      d.soft=soft; d.hold=false; d.gaps++; d.since=now; d.gapAt=now;
      d.bars=[]; d.hist=[]; d.diff=[]; d.pair=null; d.ttq=null; d.book.clear(); d.bookAt=null; d.speed=null;
      for (const z of d.zones) {
        const was=z.arm || Math.sign((d.px ?? px) - z.p);
        if (was && (px - z.p) * was <= -2 * z.w && z.reactions.some(r => r.side === was)) {
          z.fails.push({t:now, side:was, kind:'gap', speed:null});
          z.failures[was]++;
        }
        z.arm=0; z.touch=null; z.speed=null;
        for (const r of z.reactions) r.open=false;
      }
      if (now === d.t) d.t = now - 1;
    }
    d.publication=publication;
    if (now === d.t) return d;
    d.t = now;
    const future=id==='FUT';
    const crossChart=id.startsWith("cross:");
    const w = crossChart ? Math.max(.05,px*.00035) : future ? (valid(s.domino?.sigma15) ? Math.max(1.5, Math.min(6, s.domino.sigma15 / 2)) : 3) :
      Math.max(.15,Math.min(3,px*.004));
    // Only the futures ladder displays approach speed and uses this
    // ten-second window for volume. Retest strength uses travel and delay.
    if (future) {
      d.hist.push([now,px]);
      while (d.hist.length > 1 && now - d.hist[0][0] > 10) d.hist.shift();
      d.speed = now - d.hist[0][0] >= 2 ? (px - d.hist[0][1]) / (now - d.hist[0][0]) : null;
    }
    function add(level, kind, until=Infinity) {
      if (!valid(level)) return null;
      for(const match of d.zones) {
        if(!(Math.abs(match.p-level)<=match.w+w))continue;
        if (match.src.get(kind) !== Infinity) match.src.set(kind,until);
        return match;
      }
      const zone = {id:++d.serial, p:level, kind, w, arm:0, touch:null, speed:null, reactions:[], fails:[], created:now,
        src:new Map().set(kind,until), failures:{1:0,'-1':0}, timeouts:{1:0,'-1':0}};
      d.zones.push(zone);
      return zone;
    }
    function record(z, side, travel, delay) {
      z.reactions.push({t:now, side, travel:travel / z.w, delay, speed:z.speed, open:true});
      if (z.reactions.length > 12) z.reactions.shift();
    }
    function fail(z, side, kind) {
      z.fails.push({t:now, side, kind, speed:z.speed});
      if (z.fails.length > 12) z.fails.shift();
      if (kind === 'timeout') z.timeouts[side]++; else z.failures[side]++;
    }
    // Require a real departure before the next visit. Passing through a
    // level without first testing it from outside the band earns nothing.
    for (const z of d.zones) {
      const distance = px - z.p;
      if(z.reactions.length)expire(z.reactions,now);
      if(z.fails.length)expire(z.fails,now);
      if (z.touch !== null) {
        if (distance * z.arm >= 2.5 * z.w && now - z.touch <= 90) {
          record(z,z.arm,Math.abs(distance),now-z.touch);
          z.touch = null;
        } else if (distance * z.arm <= -2 * z.w || now - z.touch > 90) {
          fail(z,z.arm,now-z.touch > 90 ? 'timeout' : 'break');
          z.touch = null;
          z.arm = 0;
        }
      }
      if (Math.abs(distance) >= 2.5 * z.w) {
        const side = Math.sign(distance);
        // A jump straight through a defended level is a break as well.
        if (z.arm && z.arm !== side && z.reactions.some(r => r.side === z.arm)) fail(z,z.arm,'break');
        z.arm = side;
        z.touch = null;
      } else if (z.arm && z.touch === null && Math.abs(distance) <= z.w) {
        z.touch = now;
        z.speed = d.speed === null ? null : Math.abs(d.speed);
        for (const r of z.reactions) r.open = false;
      }
      // Rejection intensity: the bounce keeps counting for five minutes or
      // until the next visit, instead of stopping at the first sample.
      const last = z.reactions[z.reactions.length - 1];
      if (last?.open) {
        if (now - last.t > 300 || distance * last.side <= 0) last.open = false;
        else last.travel = Math.max(last.travel, Math.abs(distance) / z.w);
      }
    }
    // Standing sources are restated every second. A source that has moved
    // away or is no longer published leaves the level it created.
    const cur=future?[]:null;
    if(future){
      const near=(name,level)=>{ if (valid(level) && Math.abs(level - px) <= px * .02) cur.push([name,level]); };
      d.inputs={oi:false,avwap:false,depth:false,volume:d.volS >= 300,prior:false};
      cur.push(['session high',s.fut_hi],['session low',s.fut_lo],['previous close',s.fut_prev]);
      // Index-quoted levels move to the futures chart by the live basis.
      const basis = valid(s.fut) && valid(s.spot) && Math.abs(s.fut - s.spot) < s.spot * .01 && !(s.spot_range?.age > 5)
        ? s.fut - s.spot : null;
      const pr = s.pressure;
      if (basis !== null && pr && Number.isFinite(pr.chain_age) && pr.chain_age >= 0 && pr.chain_age <= 135 &&
          !pr.chain_rejected && s.chain_expiry === s.w0) {
        d.inputs.oi=true;
        for (const [walls,rr] of [[pr.walls_up,'CE'],[pr.walls_dn,'PE']])
          for (const wall of Array.isArray(walls) ? walls.slice(0,4) : [])
            if (valid(wall?.[0])) near('OI wall '+wall[0]+' '+rr,wall[0]+basis);
        let ce=null, pe=null;
        for (const row of Array.isArray(s.chain) ? s.chain : []) {
          if (!Array.isArray(row) || !valid(row[0])) continue;
          if (row[0] >= s.spot && valid(row[1]) && (!ce || row[1] > ce[1])) ce=row;
          if (row[0] <= s.spot && valid(row[2]) && (!pe || row[2] > pe[2])) pe=row;
        }
        if (ce) near('call OI peak '+ce[0],ce[0]+basis);
        if (pe) near('put OI peak '+pe[0],pe[0]+basis);
      }
      // Not published today. Read only if the engine ever adds DayState.view().
      if (basis !== null && s.day && typeof s.day === 'object' && (valid(s.day.pdh) || valid(s.day.pdl))) {
        d.inputs.prior=true;
        near('prior session high',s.day.pdh+basis);
        near('prior session low',s.day.pdl+basis);
      }
      d.inputs.avwap=Array.isArray(ctx?.lines) && ctx.lines.some(valid);
      if (Array.isArray(ctx?.lines)) ['AVWAP today','AVWAP prior session','AVWAP two sessions back']
        .forEach((name,i) => near(name,ctx.lines[i]));
      for (const line of Array.isArray(ctx?.pivots) ? ctx.pivots.slice(0,4) : []) near('AVWAP from swing',line);
      // Resting depth: one visible futures price holding at least three
      // times the median visible size on twenty separate seconds.
      const book=ctx?.depth;
      d.inputs.depth=!!book && valid(book.stamp) && book.stamp <= s.published_s && s.published_s - book.stamp <= 5;
      if (book && valid(book.stamp) && book.stamp <= s.published_s && s.published_s - book.stamp <= 5 &&
          !(book.stamp <= d.bookAt) && Array.isArray(book.bids) && Array.isArray(book.asks)) {
        d.bookAt=book.stamp;
        const rows=[...book.bids.map(r => ['resting bids',r]),...book.asks.map(r => ['resting offers',r])]
          .filter(([,r]) => Array.isArray(r) && valid(r[0]) && valid(r[1]));
        const sizes=rows.map(([,r]) => r[1]).sort((a,b) => a-b);
        const median=sizes.length >= 6 ? (sizes[Math.floor((sizes.length-1)/2)] + sizes[Math.ceil((sizes.length-1)/2)]) / 2 : null;
        if (median) for (const [name,r] of rows) {
          if (r[1] < 3 * median) continue;
          const key=name+'/'+r[0], seen=d.book.get(key) || {name,p:r[0],n:0,last:now};
          seen.n++; seen.last=now;
          d.book.set(key,seen);
        }
      }
      for (const [key,seen] of d.book) {
        if (now - seen.last > 5) d.book.delete(key);
        else if (seen.n >= 20) near(seen.name,seen.p);
      }
      // Volume concentration: futures volume printed while this page was
      // watching, in five-point bins. A gap's volume is never attributed.
      const ttq=s.fut_book?.ttq;
      if (valid(ttq)) {
        if (d.ttq !== null && ttq > d.ttq) {
          const bin=Math.round(px/5)*5;
          d.vol.set(bin,(d.vol.get(bin) || 0) + ttq - d.ttq);
          d.volS += Math.min(5,now - d.hist[Math.max(0,d.hist.length-2)][0]);
        }
        d.ttq=ttq;
      } else d.ttq=null;
      if (d.volS >= 300 && d.vol.size >= 6) {
        let total=0;
        for (const v of d.vol.values()) total += v;
        const mean=total / d.vol.size;
        [...d.vol].filter(([,v]) => v >= 2 * mean).sort((a,b) => b[1]-a[1]).slice(0,2)
          .forEach(([bin]) => near('volume node',bin));
      }
    }
    const grid=crossChart?10**Math.floor(Math.log10(px*.005)):future?100:px<100?5:10;
    // Round numbers are the only standing sources shared by every chart.
    // The 50 individual stocks need no arrays of futures-only sources.
    const below=Math.floor(px/grid)*grid, above=Math.ceil(px/grid)*grid;
    for (const z of d.zones) {
      // Most cash and premium zones have only a grid source. Avoid a
      // Map iterator and [key, value] pairs per zone on every quote.
      // A coincident swing or futures source still gets its own expiry.
      if(!z.src.size)continue;
      if(z.src.size===1 && z.src.get('round')===Infinity) {
        if(!(Math.abs(below-z.p)<=z.w+w || Math.abs(above-z.p)<=z.w+w))z.src.delete('round');
        continue;
      }
      for (const [name,until] of z.src) {
        const keep=until!==Infinity ? now<until : name==='round' ?
          Math.abs(below-z.p)<=z.w+w || Math.abs(above-z.p)<=z.w+w :
          cur?.some(c=>c[0]===name && Math.abs(c[1]-z.p)<=z.w+w);
        if(!keep)z.src.delete(name);
      }
    }
    if(cur)for (const [name,level] of cur) add(level,name);
    add(below,'round');
    // add() is idempotent when both nearest grid points coincide.
    if(above!==below)add(above,'round');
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
          add(level,side === 1 ? "swing low" : "swing high",now + SWING_TTL);
        }
        d.bars.shift();
      } else if (d.bars.length >= 5) d.bars.shift();
      b = {index,lo:px,hi:px,n:0};
      d.bars.push(b);
    }
    b.n++;
    b.lo = Math.min(px,b.lo);
    b.hi = Math.max(px,b.hi);
    orderZones(d.zones,px);
    // Strength is direction (how firmly the level is being defended now).
    // Evidence depth is how much resolved testing stands behind the level:
    // 1 - 0.5^(H + F + T/2). A failure ADDS depth while it cuts strength, so
    // depth is never a chance of holding (docs 183 H-07). `reliability` is
    // the old name of the same number, kept for older readers.
    // Each break counts fully against the holds, each stall counts half.
    const weight=t=>Math.exp(-(now - t) / TAU);
    function rate(z, side) {
      let H=0, F=0, T=0, failed=0, stalled=0, count=0, responseSum=0;
      let known=null, last=null, lastTest=null;
      // Keep the original summation order. In the stable chronological
      // ordering, the last failure wins a tie with a hold at the same time.
      for(const x of z.reactions){
        if(x.side!==side)continue;
        if(!count)known=x.t;
        count++;last=x.t;
        H+=weight(x.t);
        responseSum=responseSum+.35*Math.min(x.travel/6,1)+.2/(1+x.delay/45);
        if(!lastTest||x.t>=lastTest.t)lastTest=x;
      }
      for (const x of z.fails) {
        if(x.side!==side)continue;
        if (x.kind === 'timeout') { T += weight(x.t); stalled++; }
        else { F += weight(x.t); failed++; }
        if(!lastTest||x.t>=lastTest.t)lastTest=x;
      }
      const tests = H + F + .5 * T, distance = Math.abs(px - z.p);
      const depth = tests ? 1 - Math.pow(.5,tests) : 0;
      const out = {z, side, distance, count, failed, stalled, tests, known,
        depth, reliability:depth, approach:lastTest?.speed ?? null, strength:null,
        last,
        lastTest:lastTest ? {t:lastTest.t, kind:lastTest.kind || 'held'} : null,
        visit:z.touch !== null && z.arm === side ? z.touch : null};
      if (!count) return out;
      const age = now - last;
      const response = responseSum / count;
      const defence = (.2 + .25 * Math.min(count / 3,1) + response) * Math.exp(-age / TAU) * H / (H + F + .5 * T);
      out.strength = Math.round(100 * defence / (1 + distance / (6*z.w)));
      return out;
    }
    function nearest(side) {
      // Preserve the exact nearest-first and tie ordering. Most new
      // charts have no reactions, so avoid predicates on every empty zone.
      for(const z of d.zones){
        if(!z.reactions.length || !((px-z.p)*side>=0))continue;
        for(const r of z.reactions)if(r.side===side)return rate(z,side);
      }
      return null;
    }
    d.sup = nearest(1);
    d.res = nearest(-1);
    d.px = px;
    d.w = w;
    if (future) {
      // Only futures report changes in the balance of a defended pair.
      const pair = d.sup && d.res ? d.sup.z.id + "/" + d.res.z.id : null;
      if (pair !== d.pair) { d.pair = pair; d.diff = []; }
      if (pair) {
        d.diff.push([now,d.sup.strength - d.res.strength]);
        while (d.diff.length && now - d.diff[0][0] > 900) d.diff.shift();
      }
      // Every level on the chart, tested or not, nearest first. The next
      // obstacle in a direction is the nearest level strictly beyond price.
      // At equality the ladder shows support even if this zone has
      // also acted as resistance. Reuse only the matching side.
      d.ladder = d.zones.map(z => {
        const side=px>=z.p?1:-1, tested=side>0?d.sup:d.res;
        return tested?.z===z ? tested : rate(z,side);
      });
      d.up = d.ladder.find(v => v.z.p > px) || null;
      d.down = d.ladder.find(v => v.z.p < px) || null;
    }
    return d;
  }

  // Switch in insight-model.js. Off: every late print, early stamp or quiet spell restarts the futures watch, as before.
  const repair=()=>window.ApexSwitches?.LEVEL_HISTORY_REPAIR===true;
  function futureFresh(s) {
    const fresh=v=>Number.isFinite(v) && v>=0 && v<=5;
    const t=s.fut_trade_stamp_s;
    const elapsed=clock(s.now.slice(11,16))+Number(s.now.slice(-2))-OPEN;
    const opened=Math.floor(s.published_s)-elapsed;
    // The exchange stamp runs up to two seconds ahead of this clock (engine: no trade age then).
    // The price has already arrived, so it is dated at the publication and is not a gap.
    if (repair() && s.fut_trade_age_s==null && valid(t) && t>s.published_s && t-s.published_s<=2) return fresh(s.fut_age);
    return fresh(s.fut_age) && fresh(s.fut_trade_age_s) &&
      (t===undefined || (valid(t) && t>=opened && fresh(s.published_s-t)));
  }
  // Each ladder can print the same timestamp many times per publication.
  // Retain only the fixed digits, never a quote or its formatted time.
  const digits=Array.from({length:60},(_,i)=>String(i).padStart(2,'0'));
  const pairDigits=n=>n>=0&&n<60?digits[n]:String(n).padStart(2,'0');
  const stamp=t=>Number.isFinite(t)?pairDigits(Math.floor(t/3600))+':'+
    pairDigits(Math.floor(t%3600/60))+':'+pairDigits(Math.floor(t%60)):null;
  // observe() appends in time order and resets the series on rewind, gap
  // or a change of pair. Use the first observation at or after the cutoff,
  // including the left endpoint if an exact timestamp is present.
  function firstBalance(history,cutoff){
    let lo=0,hi=history.length;
    while(lo<hi){
      const mid=(lo+hi)>>>1;
      if(history[mid][0]>=cutoff)hi=mid;
      else lo=mid+1;
    }
    return history[lo];
  }
  const whole=x=>String(Math.round(x)).replace(/\B(?=(\d{3})+$)/g,',');
  const clip=t=>t.length>72?t.slice(0,71)+'…':t;
  const origin=z=>{
    if(!z.src.size)return z.kind;
    if(z.src.size===1)return z.src.keys().next().value;
    const names=[...z.src.keys()];
    return names.slice(0,3).join(' + ')+(names.length>3?' +'+(names.length-3):'');
  };
  // A level with no hold on its present side is a candidate, whatever its source.
  const standing=v=>{
    const visit=v.visit!==null?' · visit open '+stamp(v.visit):'';
    if(v.count)return 'demonstrated'+visit;
    const through=v.z.fails.findLast(f=>f.side===-v.side&&f.kind!=='timeout');
    if(through)return 'candidate · broke '+stamp(through.t)+visit;
    return (v.failed||v.stalled?'candidate · failed tests only':'candidate')+visit;
  };
  const tallyOf=v=>v.count+' / '+v.failed+' / '+v.stalled;
  const lastSeen=v=>v.lastTest?stamp(v.lastTest.t)+' '+({held:'held',timeout:'stalled',gap:'broke unseen'}[v.lastTest.kind]||'broke'):null;
  // Both directions print the same futures ladder. The frame belongs to
  // one evidence calculation. Only the formatting is shared. Each result
  // still has its own table, headers and row arrays.
  function futuresTable(d,sigma,frame){
    const saved=frame?.futuresTable;
    if(saved && saved.ladder===d.ladder && saved.sigma===sigma){
      const t=saved.table;
      return {title:t.title,note:t.note,head:t.head.slice(),rows:t.rows.map(r=>r.slice())};
    }
    const lost=[['oi','OI walls'],['avwap','AVWAP lines'],['depth','futures depth'],['volume','volume nodes (5 min of watching)']]
      .filter(([k])=>!d.inputs[k]).map(([,name])=>name);
    if(!d.inputs.prior)lost.push('prior-session high and low (not published)');
    const high=[],low=[];
    for(const v of d.ladder){
      const group=v.z.p>d.px?high:low;
      if(group.length<6)group.push(v);
      if(high.length===6&&low.length===6)break;
    }
    const pick=high.concat(low).sort((a,b)=>b.z.p-a.z.p);
    const table={title:'Nifty futures levels',
      note:'Futures '+price(d.px)+(sigma?' · σ = '+price(sigma)+' pts per 15 s':' · volatility unavailable, distances in points only')+
        ' · zone half-width '+price(d.w)+'. Only demonstrated levels score. Average-price lines and open-interest walls score in their own rows too. Failed = broken through, stalled = no escape in 90 s.'+
        (lost.length?' Not available now · '+lost.join(', ')+'.':''),
      head:['Level','Side','Source','Found','Dist pts','Dist σ','Held / failed / stalled','Last test','Approach pts/s','Strength',
        'Depth % · testing, not odds','Status'],
      rows:pick.map(v=>[v.z.p,v.side>0?'support':'resistance',origin(v.z),stamp(v.z.created),v.distance,
        sigma?v.distance/sigma:null,tallyOf(v),lastSeen(v),v.approach,v.strength,
        Math.round(100*v.depth),standing(v)])};
    if(frame)frame.futuresTable={ladder:d.ladder,sigma,table};
    return table;
  }
  function structure(s,side,now,source,more,frame) {
    let pos=0,neg=0,quality=0,matched=0,available=0,resolved=0;
    let coveredFor=0,coveredAgainst=0,demonstrated=0;
    const items=[],tested=[],active=new Set(),badges=[],tables=[],premiums=[];
    const direction=side==='CE'?1:-1;
    const sigma=valid(s.domino?.sigma15)?s.domino.sigma15:null;
    const units=x=>sigma?' ('+(x/sigma).toFixed(1)+'σ)':'';
    let record;
    // Coverage is evidence, never a count of levels. Each side of each chart
    // owns half that chart's share and uses the tested fraction of it.
    const include=(zone,multiplier,half)=>{
      const budget=half*zone.depth;
      const effect=budget*zone.strength;
      if(multiplier>0){pos+=effect;coveredFor+=budget;}
      else {neg+=effect;coveredAgainst+=budget;}
      demonstrated+=half;
      quality+=budget;
      resolved+=zone.count+zone.failed+zone.stalled;
    };
    const account=(d,sign,weight)=>{
      const half=.5*weight;
      if(d.sup)include(d.sup,sign,half);
      if(d.res)include(d.res,-sign,half);
    };
    let room=null,obstacle=null,d=null,candidates=0;
    // No trade for a few seconds while quotes keep arriving hides no price: only silence is a gap.
    const quoted=Number.isFinite(s.fut_age)&&s.fut_age>=0&&s.fut_age<=5, chart=repair()?desks.get('FUT'):null;
    if(chart){
      if(!quoted||now-(chart.heard??now)>5||now<chart.heard)chart.hold=true;
      chart.heard=now;
    }
    if(valid(s.fut_ltp)&&futureFresh(s)) {
      const lag=s.fut_trade_stamp_s==null ? 0 : Math.max(repair()?0:-Infinity,Math.floor(s.published_s)-Math.floor(s.fut_trade_stamp_s));
      const current=!!source && valid(source.made) && source.made<=s.published_s && s.published_s-source.made<=3.5 &&
        source.generation===s.reconnects;
      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:!!chart,lines:more?.matrix?.rows?.[0]?.slice(1),pivots:more?.futurePivots,
        depth:current?source.context?.depth?.['NIFTY|FUT']:null});
      // Initialize this at the first quote too. Otherwise an initial gap can
      // be mistaken for a quiet market when there has been just one sample.
      if(d && repair())d.heard=now;
    }
    if(d) {
      active.add('FUT');
      account(d,direction,.6);
      for(const v of d.ladder)if(!v.count)candidates++;
      items.push('Nifty futures '+price(d.px)+' · sampled at most once per second in this observation stream.');
      for(const [name,z,next,helps] of [['Support',d.sup,d.down,direction>0],['Resistance',d.res,d.up,direction<0]]) {
        items.push(z ? name+' '+price(z.z.p)+' · '+origin(z.z)+' · '+z.count+' reactions · '+z.failed+' broken · '+z.stalled+' stalled · '+
          price(z.distance)+' points away'+units(z.distance)+' · strength '+z.strength+'/100 · evidence depth '+Math.round(100*z.depth)+
          '% (amount of testing, not a chance of holding)'+(z.last!==null?' · last held '+stamp(z.last):'')+'.' :
          name+' needs an observed reaction.'+(next?' Nearest candidate '+price(next.z.p)+' ('+origin(next.z)+') is '+
            price(next.distance)+' points away and earns no score.':''));
        badges.push(z ? {text:name+' '+whole(z.z.p)+' · '+z.count+' held / '+z.failed+' failed'+(z.stalled?' / '+z.stalled+' stalled':'')+
            ' · '+z.strength+'/100',tone:helps?'plus':'minus'} :
          next ? {text:name+' candidate '+whole(next.z.p)+' · '+origin(next.z)+' · untested · no points',tone:'quiet'} :
          {text:'No '+name.toLowerCase()+' level in view',tone:'quiet'});
        // Depth is never good news by itself: a failed test deepens the
        // record and weakens the level, so it is worded and toned apart.
        if(z){
          const n=z.count+z.failed+z.stalled, weak=[z.failed&&z.failed+' failed',z.stalled&&z.stalled+' stalled'].filter(Boolean).join(', ');
          badges.push({text:name+' evidence depth '+Math.round(100*z.depth)+'% · '+n+' test'+(n===1?'':'s')+' · '+(weak?weak+' · weaker':'all held'),
            tone:weak?'need':'quiet'});
        }
      }
      room=direction>0?d.res:d.sup;
      obstacle=direction>0?d.up:d.down;
      const way=direction>0?'up':'down';
      badges.push(obstacle ? {text:'Room '+way+' '+(obstacle.distance<10?obstacle.distance.toFixed(1):Math.round(obstacle.distance))+' pts'+
          units(obstacle.distance)+' to '+whole(obstacle.z.p)+' · '+(obstacle.count?'tested':'candidate'),tone:'quiet'} :
        {text:'No level '+(direction>0?'above':'below')+' in view',tone:'quiet'});
      if(!d.sup&&!d.res)badges.push({text:'Candidates only — no tested level yet',tone:'need'});
      // Both sides emit the same ordered journal fields. Build them in
      // place instead of generating and copying 22 property names per view.
      const sup=d.sup,res=d.res;
      record={sigma15:sigma,
        sup_level:sup?sup.z.p:null,sup_held:sup?sup.count:null,sup_failed:sup?sup.failed:null,
        sup_stalled:sup?sup.stalled:null,sup_strength:sup?sup.strength:null,sup_depth:sup?near(sup.depth,3):null,
        sup_last:sup&&sup.last!==null?stamp(sup.last):null,
        sup_dist:sup?near(sup.distance,2):null,sup_dist_sigma:sup&&sigma?near(sup.distance/sigma,2):null,
        sup_found:sup?stamp(sup.z.created):null,sup_source:sup?origin(sup.z).slice(0,48):null,
        res_level:res?res.z.p:null,res_held:res?res.count:null,res_failed:res?res.failed:null,
        res_stalled:res?res.stalled:null,res_strength:res?res.strength:null,res_depth:res?near(res.depth,3):null,
        res_last:res&&res.last!==null?stamp(res.last):null,
        res_dist:res?near(res.distance,2):null,res_dist_sigma:res&&sigma?near(res.distance/sigma,2):null,
        res_found:res?stamp(res.z.created):null,res_source:res?origin(res.z).slice(0,48):null,
        fut:d.px,room_pts:obstacle?near(obstacle.distance,2):null,
        room_sigma:obstacle&&sigma?near(obstacle.distance/sigma,2):null,room_level:obstacle?obstacle.z.p:null,
        room_status:obstacle?(obstacle.count?'demonstrated':'candidate'):null,room_tested_pts:room?near(room.distance,2):null,
        speed:d.speed===null?null:near(d.speed,3),candidates,
        gaps:d.gaps,watch_s:d.t-d.since,balance:null,balance_30s:null,balance_5m:null};
      if(d.sup&&d.res){
        const changes=[],delta=d.sup.strength-d.res.strength;
        for(const span of [30,180,300,900]) {
          const old=firstBalance(d.diff,now-span);
          if(old && old[0]<=now-span+2) {
            changes.push((span===30?'30s':span/60+'m')+' '+(delta>old[1]?'+':'')+(delta-old[1]));
            if(span===30)record.balance_30s=delta-old[1];
            if(span===300)record.balance_5m=delta-old[1];
          }
        }
        record.balance=delta;
        items.push('Support minus resistance '+delta+(changes.length?' · changes '+changes.join(' · '):' · changes restart with each new pair.'));
        badges.push({text:'Support − resistance '+(delta>0?'+':'')+delta+(changes.length?' · '+changes.slice(0,2).join(' · '):''),
          tone:delta*direction>0?'plus':delta*direction<0?'minus':'quiet'});
      }
      if(d.gapAt!==null&&d.t-d.gapAt<=300)
        badges.push({text:'Watch restarted '+stamp(d.gapAt)+' after a gap · levels kept, retests restart',tone:'need'});
      const visiting=d.ladder.find(v=>v.visit!==null);
      if(visiting)badges.push({text:'Visit open at '+whole(visiting.z.p)+' since '+stamp(visiting.visit)+' · unresolved, no credit yet',tone:'need'});
      tables.push(futuresTable(d,sigma,frame));
    }else{
      record={sigma15:sigma};
      // A look without a fresh futures price is an unobserved interval for
      // that chart: its next sample restarts the rolling inputs and cannot
      // settle a visit opened before it. Completed tests stay (docs 183 E-02).
      // With the repair on, that was settled above from the quote.
      const idle=desks.get('FUT');
      if(idle && !repair())idle.hold=true;
      items.push('Fresh Nifty futures last trade or quote age unavailable.');
      badges.push({text:'Futures price not fresh — levels paused',tone:'need'});
    }
    // Only sample actual marks. AVWAP levels, pivot ranks, queues and OI
    // never enter these price histories. Same report seen twice is one visit.
    if(source?.marks && source.expiry===s.w0 && s.w0>=s.now.slice(0,10) &&
       valid(s.atm) && source.generation===s.reconnects && Number.isInteger(source.generation) &&
       source.made<=s.published_s && s.published_s-source.made<=3.5){
      const line=z=>z?'₹'+price(z.z.p)+' ('+z.strength+'/100)':'untested';
      const tally=z=>z?z.count+' / '+z.failed+(z.stalled?' / '+z.stalled:''):null;
      const premium=(key,rr,scored)=>{
        const px=mark(s,source,key,now);
        if(!px)return;
        const a=observe(s,now-Math.floor(s.published_s)+Math.floor(source.marks[key][1]),px,key);
        if(!a)return;
        active.add(key);
        if(scored)available++;
        if(!a.sup&&!a.res)return;
        if(scored){matched++;account(a,rr===side?1:-1,.05);}
        const name=key.replace('|',' ')+(scored?'':' · held, unscored');
        tested.push(name+' · support '+line(a.sup)+' · resistance '+line(a.res));
        premiums.push([name,a.px,a.sup?a.sup.z.p:null,tally(a.sup),a.sup?a.sup.strength:null,
          a.res?a.res.z.p:null,tally(a.res),a.res?a.res.strength:null]);
      };
      for(const rr of ['CE','PE']) for(const step of [0,1,2,-1]) premium((s.atm+(rr==='CE'?-50:50)*step)+'|'+rr,rr,true);
      // A held contract outside the eight scored charts keeps its own
      // premium levels on the screen. It never adds or removes points.
      const p=s.pos, held=p && ['CE','PE'].includes(p.rr) && valid(p.strike) && (!p.expiry || p.expiry===s.w0) ? p.strike+'|'+p.rr : null;
      if(held && !active.has(held)) premium(held,p.rr,false);
    }
    // A zone may change sides or be recreated after a gap. Expose identity
    // separately from price so a history never silently switches barriers.
    const zoneView = z=>z?{level:z.z.p,count:z.count,strength:z.strength,distance:z.distance,
      id:[z.z.created,z.z.id,z.side,z.z.p].join('/'),known:z.known,
      failures:z.z.failures[z.side],timeouts:z.z.timeouts[z.side],
      failed:z.failed,stalled:z.stalled,depth:near(z.depth,3),reliability:near(z.reliability,3),
      last:z.last,lastTest:z.lastTest,visit:z.visit,source:origin(z.z),found:z.z.created}:null;
    // Preserve desk insertion order. A chart that misses a few publications
    // keeps its dated record until the horizon or size limit.
    const reactions={};
    for(const [id,x] of desks){
      if(active.has(id))reactions[id]={price:x.px,support:zoneView(x.sup),resistance:zoneView(x.res)};
      else if(now-x.t>HORIZON || desks.size>40)desks.delete(id);
    }
    if(d){
      const next=v=>v?{level:v.z.p,distance:v.distance,sigma:sigma?v.distance/sigma:null,tested:v.count>0,source:origin(v.z)}:null;
      Object.assign(reactions.FUT,{up:next(d.up),down:next(d.down),candidates});
    }
    if(premiums.length)tables.push({title:'Option premium levels · tested only',
      note:'Held / failed / stalled counts. An untested premium level is never listed.',
      head:['Contract','Last','Support','Held / failed','Strength','Resistance','Held / failed','Strength'],rows:premiums});
    const fresh=available+'/8 fresh';
    const scope=fresh+(quality?' · '+matched+' tested':'')+
      (!d?' · No fut':d.sup||d.res?' · Fut tested':' · Fut fresh');
    items.push(...tested,available+'/8 fresh premiums. Only a separate retest and departure earn credit. A missing side leaves its weight unused.');
    // Three separate things, never one "reliability": a level's evidence
    // depth, its directional strength, and this share of the 15-point budget
    // that tested levels cover. `reliability` stays as the old name of the share.
    const reliability=Math.min(1,quality), covered=reliability;
    // Doc 198. The unmeasured fraction of a supporting half can help or
    // contribute zero. It cannot turn into a second opposing half. Keep the
    // observed net and overlap intact, and give no vote to an absent barrier.
    // The three gap reasons below are disjoint and use points out of 15.
    const remainingFor=15*Math.max(0,.5-coveredFor);
    const remainingAgainst=15*Math.max(0,.5-coveredAgainst);
    const priced=(d ? .6 : 0)+available*.05;
    const gaps={missing:(d?0:9)+(8-available)*.75,
      untested:15*Math.max(0,priced-demonstrated),shallow:15*Math.max(0,demonstrated-covered)};
    const continuity=d?{cause:d.cause,at:d.since,late:d.late}:null;
    items.push('Uncovered level points · '+near(gaps.missing,2)+' without fresh prices, '+
      near(gaps.untested,2)+' without a demonstrated hold, '+near(gaps.shallow,2)+' from partial test depth. '+
      'Remaining capacity · up to '+near(remainingFor,2)+' for and '+near(remainingAgainst,2)+' against this side.');
    const grade=covered<.2?'thin':covered<.5?'partial':'broad';
    const depth={support:d?.sup?near(d.sup.depth,3):null,resistance:d?.res?near(d.res.depth,3):null};
    Object.assign(record,{premiums_tested:matched,tests:resolved,covered:near(covered,4),
      value:quality?+Math.max(-100,Math.min(100,(pos-neg)/quality)).toFixed(2):null});
    badges.push({text:'Covered budget '+Math.round(100*covered)+'% · '+(15*covered).toFixed(1)+' of 15 pts · '+(quality?grade:'none')+' · '+
      resolved+' resolved test'+(resolved===1?'':'s'),tone:covered<.2?'need':'quiet'});
    // The map for the page: the price and the nearest level on each side. Solid = it has held, hollow = not tested yet.
    // A map only, never a signal (docs/194 part 9). `tested` counts every settled test, `held` those that held.
    const post=v=>v?{at:v.z.p,away:near(v.distance,2),tested:v.count>0,held:v.count,failed:v.failed+v.stalled}:null;
    const ruler=d?{price:d.px,above:post(d.up),below:post(d.down)}:null;
    if(ruler){
      const next=direction>0?ruler.above:ruler.below, way=direction>0?'up':'down', n=next?next.held+next.failed:0;
      ruler.line=next?'Room '+way+' '+Math.round(next.away)+' · '+(n?'tested '+n+', held '+next.held:'not tested yet'):
        'No level '+(direction>0?'above':'below')+' in view';
    }
    const facts={badges:badges.slice(0,10).map(b=>({text:clip(b.text),tone:b.tone})),tables,record,ruler,
      remainingFor,remainingAgainst,gaps,continuity};
    if(!quality){
      const need=!available&&!d ? 'Fresh option and futures prices are unavailable.' :
        'Waiting for a confirmed price retest. '+(candidates?candidates+' candidate level'+(candidates===1?' is':'s are')+
          ' shown without a score. ':'')+available+'/8 premiums are fresh. '+
        (d?'Futures are fresh.':'Futures are unavailable.');
      return {...absent(need,items),...(candidates?{detail:'Candidates only. No level has been tested yet.'}:{}),
        scope,reactions,facts,reliability:0,covered:0,depth,remainingFor,remainingAgainst};
    }
    const context=d?'Futures support '+(d.sup?d.sup.strength+'/100':'untested')+' and resistance '+(d.res?d.res.strength+'/100':'untested')+'.':'Futures are unavailable.';
    const reason=room?'The nearest tested futures '+(direction>0?'resistance':'support')+' is '+price(room.distance)+' points away.':
      obstacle?'The next futures barrier is an untested candidate at '+price(obstacle.z.p)+', '+price(obstacle.distance)+' points away.':
      'The next futures barrier is unconfirmed.';
    return {value:Math.max(-100,Math.min(100,(pos-neg)/quality)),quality:covered,reliability,covered,depth,scope,
      remainingFor,remainingAgainst,
      overlap:.15*Math.min(pos,neg),detail:context+' '+matched+'/8 premiums have independent reactions. Covered budget '+
        Math.round(100*covered)+'% ('+grade+'). Evidence depth counts tests, failed ones too. Neither is a chance of holding.',reason,items,reactions,facts};
  }

  // One fixed 15-point budget, shared by all candidate strikes in this frame.
  // A session and a swing at the same price get one location comparison.
  const signed = n => (n>0?'+':'') + near(n,2);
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

  // The ordered test uses rolling COMPLETED one-minute candles, never a
  // partial or invented one: fifteen in a row with the opposing premium's
  // whole sampled range under its previous-session line, then five for the
  // bounce, then one for follow-through. Twenty-one uninterrupted minutes.
  // That rolling run is an EARLY INDICATION only (docs 183 C-04). The owner's
  // rule is read from chart candles on the 09:15 grid: a 15m candle of the
  // opposing premium wholly under its line that CLOSED before a 5m chart
  // candle bounce began, then the next 1m candle. Only that confirms.
  function timingWindow(through, current) {
    if(!through||through!==current)return 'Waiting for the current closed-minute summary.';
    const end=(clock(through)-OPEN)/60;
    if(!Number.isInteger(end)||end<21)return 'The first full 15m, 5m and 1m sequence needs 21 closed minutes.';
    const fmt=n=>String(Math.floor((555+n)/60)).padStart(2,'0')+':'+String((555+n)%60).padStart(2,'0');
    const e=Math.floor(end/15)*15, b=Math.max(e+5,Math.ceil(end/5)*5);
    return 'Unverified sequence · early indication · 21 uninterrupted minutes needed · opposing 15m from '+fmt(end-21)+' to '+fmt(end-6)+
      ', 5m bounce ending '+fmt(end-1)+' and 1m follow-through ending '+fmt(end)+
      '. Rolling completed 1m candles. Chart confirmation · the '+fmt(e-15)+' to '+fmt(e)+
      ' 15m chart candle or an earlier one, then a later 5m chart candle such as '+fmt(b-5)+' to '+fmt(b)+
      ', then its next 1m to '+fmt(b+1)+'. Each window needs traded volume.';
  }
  function basket(s,side,first,now,brief) {
    const a=first.source, m=first.matrix, day=s.now.slice(0,10);
    const unavailable=why=>({...absent(why,['AVWAP requires dated, fresh observer prices. Missing charts receive no points.']),
      facts:{badges:[{text:why,tone:'need'}],tables:[],record:{available:0,why:why.slice(0,80)}}});
    if(!a || !m || !a.marks || !valid(s.atm) || s.feed!=='LIVE' || a.generation!==s.reconnects ||
        !Number.isInteger(a.generation) || a.made>s.published_s || s.published_s-a.made>3.5)
      return unavailable('Waiting for a fresh AVWAP price snapshot from the current connection.');
    if(!s.w0 || s.w0<day || (s.pos?.expiry && s.pos.expiry!==s.w0) ||
       (s.pos?.key && s.pos.key!==`NIFTY|OPT|${s.w0}|${s.pos.strike}|${s.pos.rr}`))
      return unavailable('The held contract and active AVWAP expiry do not match.');
    const dir=side==='CE'?1:-1, opposite=side==='CE'?'PE':'CE';
    const current=key=>mark(s,a,key,now);
    const expected=a.expiry===s.w0;
    // docs/186 D4: for the first 4 s of a minute the packet may still be the last minute's.
    const through=m.swings?.through, endT=clock(through), live=through===s.now.slice(11,16)||
      (Number(s.now.slice(-2))<=4&&endT+60===clock(s.now.slice(11,16)));
    // Day-history packets use ordered chart candles. Rolling runs are context.
    const modern=!!a.swings?.days;
    // D229 display budgets. Correlated premium levels share four points.
    // Reserve eight for the ordered chart tests, three for futures. An
    // unanswered test leaves its budget unused. Preserve earlier sessions.
    const ordered=s.now.slice(0,10)>='2026-12-29', legPart=ordered ? .25 : .5, pairBudget=ordered?2:1;
    // A strike outside the first frame's focus is read from the same packet.
    const ondemand=new Map();
    const swingRow=key=>{
      if(m.swings?.rows[key]) return m.swings.rows[key];
      if(!ondemand.has(key)) ondemand.set(key,optionSwings(s,a,null,[key])?.rows[key]);
      return ondemand.get(key);
    };
    // One plain reason for each contract that cannot be read.
    const missing=key=>{
      if(!expected) return 'packet expiry '+(a.expiry||'unknown')+' is not the active weekly '+s.w0;
      const pair=a.marks[key];
      if(!Array.isArray(pair)) return 'no trade print for this strike in the packet';
      if(!current(key)) return valid(pair[1]) && s.published_s-pair[1]>5 ?
        'last trade print '+(s.published_s-pair[1]).toFixed(1)+' s old (limit 5 s)' : 'trade print fails the time check';
      if(!Array.isArray(a.options?.[key]) || !valid(a.options[key][0])) return 'no exchange average and volume, so no AVWAP line';
      return null;
    };
    let shared=0;
    const option=(strike,rr)=>{
      const key=strike+'|'+rr, px=current(key), lines=a.options?.[key], swing=swingRow(key);
      if(!expected || !px || !Array.isArray(lines) || !valid(lines[0])) return null;
      // Decay and a volatility change move BOTH mirrored premiums the same
      // way against an earlier session's line. When both sit on the same side
      // of that line it says nothing about direction, on any day, so it is
      // left out for both. Today's own line is never suppressed.
      const peer=(2*s.atm-strike)+'|'+(rr==='CE'?'PE':'CE');
      const peerPx=current(peer), peerLines=a.options[peer];
      let common=0;
      const location=lines.slice(0,3).map((v,i)=>{
        if(!(i>0 && valid(v) && valid(peerPx) && valid(peerLines?.[0]) && valid(peerLines[i]))) return v;
        const mine=Math.sign(px-v);
        if(mine && mine===Math.sign(peerPx-peerLines[i])){common++;return null;}
        return v;
      });
      // A swing line whose own rounding bound reaches the price is 'at' it.
      const usable=p=>!p ? undefined : valid(p.err) && Math.abs(px-p.line)<=p.err ? px : p.line;
      const reading=exposure(px,location,[usable(swing?.high),usable(swing?.low)],legPart,rr===side?1:-1);
      const exact=a.exactLines?.[key];
      const line=i=>px===lines[i] && Array.isArray(exact) && valid(exact[i]) &&
        Math.abs(exact[i]-lines[i])<=.0050000001 ? exact[i] : lines[i];
      reading.prior=line(1);
      reading.today=line(0);
      reading.common=common;
      reading.stage=swing?.stages||null;
      const raw=a.swings?.rows?.[key];
      if(!modern && valid(lines[1]) && swing?.minutes>=21 && raw?.timing && live)
        reading.timing=raw.timing;
      return reading;
    };
    const f=a.future, fp=current('FUT');
    const future=fp && valid(f?.today) && typeof f.expiry==='string' && f.expiry>=day &&
        futureFresh(s) ?
      exposure(fp,[f.today,f.previous,f.second],first.futurePivots,1.5,dir) : null;
    const pairs=[], byStrike=new Map();
    let plus=0,minus=0,covered=0,withSide=0,against=0,observed=0,paths=0,matched=0;
    function record(points,budget,overlap=0) {
      covered+=budget;
      plus+=Math.max(0,points)+overlap; minus+=Math.max(0,-points)+overlap;
    }
    // Only one direction can have the correct current prices. Do not
    // require the reverse direction's 5m/1m or 15m to prove that path.
    const aligned=(buy,sell)=>buy.px>buy.prior && sell.px<sell.prior;
    const complete=(buy,sell)=>[sell.timing.prior,sell.timing.latest,buy.timing.bounce,buy.timing.follow]
      .every(x=>typeof x==='boolean');
    const path=(buy,sell)=>aligned(buy,sell) && sell.timing.prior && sell.timing.latest &&
      buy.timing.bounce && buy.timing.follow;
    // The owner's call setup, and its exact mirror for a put (a design
    // choice): the SELL leg wholly under its previous-session line for
    // fifteen completed minutes, then the BUY leg's 5m bounce, then 1m.
    // ok: true = seen, false = seen not to hold, null = cannot be judged.
    // rolling() is the 21-minute run on any completed minutes. setup() then
    // applies the owner's chart rule and names one of the states below. Only
    // 'chart' leaves ok true; a rolling pattern alone is 'early' and ok null.
    const hhmm=t=>String(Math.floor(t/3600)).padStart(2,'0')+':'+String(Math.floor(t%3600/60)).padStart(2,'0');
    function setup(buy,sell) {
      const out=rolling(buy,sell), b=buy?.stage, o=sell?.stage;
      Object.assign(out,{roll:out.ok===true,state:out.tilt?'tilt':out.invalid?'invalid':out.ok===false?'none':'wait',
        c15:null,c5:null,c1:null,k15:null,k5:null,wait:null,line:null,rline:null});
      const lineOf=ref=>ref==='today'?buy.today:buy.prior;
      if(out.t) out.rline=lineOf(out.ref);
      if(!b || !o || !live || out.tilt) return out;
      // Validate the chart producer's clocks AND its minute coverage. A
      // stale, off-grid or not-yet-complete bar gets no chart confirmation.
      const c=b.c5, at=clock(c?.t), lag=endT-at;
      const count=(v,n)=>Number.isInteger(v)&&v>=45*n&&v<=60*n;
      let g=c && Number.isFinite(at) && at>=OPEN+300 && (at-OPEN)%300===0 &&
        lag>=0 && lag<=300 && b.span>=5+lag/60 && b.span<=60 &&
        ['today','prior'].includes(c.ref) && typeof c.held==='boolean' && count(c.looks,5) &&
         (c.follow===null ? c.one===null : lag>=60 && typeof c.follow==='boolean' && count(c.one,1)) ? c : null;
      // A prior-line bounce is preferred, but another independently completed
      // test on this exact chart candle can still be live after that line breaks.
      const alt=b.c5_alt;
      const holding=ref=>valid(lineOf(ref)) && buy.px-lineOf(ref)>1e-9;
      if(g && alt && g.held && g.follow===true && !holding(g.ref) &&
         alt.t===g.t && alt.ref===(g.ref==='prior'?'today':'prior') &&
         alt.looks===g.looks && alt.one===g.one && alt.held===true && alt.follow===true &&
         holding(alt.ref))g=alt;
      const from=g ? at-300 : null, since=clock(o.since);
      const runOK=Number.isInteger(o.run) && o.run>=15 && o.run<=o.span && o.span<=60 &&
        since>=OPEN && endT-since===o.run*60 && o.chart===true;
      const closed=(runOK&&Array.isArray(o.c15)?o.c15:[]).filter(c=>Array.isArray(c) && (clock(c[0])-OPEN)%900===0 &&
        clock(c[0])-900>=since && clock(c[0])<=endT && count(c[1],15) && count(c[2],1) &&
        c[1]>=15*c[2] && c[1]<=14*60+c[2]).sort((x,y)=>clock(y[0])-clock(x[0]));
      // A later close can never validate an earlier bounce.
      const before=g ? closed.find(c=>clock(c[0])<=from) : null;
      out.latest15=closed[0]?.[0]??null;
      out.k15=before||(g?null:closed[0])||null;
      out.c15=out.k15?true:null;
      if(g){out.k5=g;out.c5=true;out.c1=typeof g.follow==='boolean'?g.follow:null;out.line=lineOf(g.ref);}
      else if(b.c5===false) out.c5=false;
      if(before && g.follow===true && g.held) {
        if(valid(buy.prior) && holding(g.ref) && valid(sell.prior) && sell.prior-sell.px>1e-9){
          Object.assign(out,{ok:true,state:'chart',invalid:null});
          return out;
        }
        if(!out.roll){out.ok=false;out.state='invalid';out.invalid=out.invalid||'prices have left the setup since the '+g.t+' chart bounce';}
      }
      if(out.roll){out.ok=null;out.state='early';}
      // A failed *rolling* bounce must not invalidate a later chart candle.
      // Retain the rolling evidence separately and never award a chart point here.
      if(out.invalid && closed.length && (!before || g.follow===null)){
        out.rollingInvalid=out.invalid;
        out.invalid=null;
        out.state=out.roll?'early':'wait';
      }
      if(before && (g.follow===false || !g.held)){
        out.invalid=g.follow===false?'no 1m follow-through after the '+g.t+' bounce':
          'the bounce lost its line after '+g.t;
        if(!out.roll)out.state='invalid';
      }
      // What the chart rule is still waiting for, in order.
      const next=OPEN+Math.ceil((since-OPEN)/900)*900+900;
      out.unverified15=!closed.length && out.run>0 && (!Number.isFinite(next)||next<=endT);
      out.wait=!closed.length ? (out.unverified15?'a verified 15m chart candle with traded volume':
          out.run>0 && Number.isFinite(next) ? 'chart candle closes '+hhmm(next) :
          'a 15m chart candle wholly under the line') :
        !g ? 'a 5m chart candle bounce after the '+closed[0][0]+' close' :
        !before ? 'a 5m chart bounce starting at or after '+closed[closed.length-1][0] :
        g.follow===null ? 'the 1m candle to '+hhmm(clock(g.t)+60) :
        g.follow===false || !g.held ? 'a new 5m chart candle bounce · the '+g.t+' one failed' : null;
      return out;
    }
    function rolling(buy,sell) {
      const b=buy?.stage, o=sell?.stage;
      const out={ok:null,s15:null,s5:null,s1:null,run:Number.isInteger(o?.run)?o.run:null,chart:!!o?.chart,
        need:15,t:null,ref:null,invalid:null,tilt:false,gap:null};
      if(live && o?.prev?.why==='gap' && endT-clock(o.prev.to)<=900) out.gap=o.prev.to;
      if(!b || !o || !live || !(b.span>=6) || !(o.span>=6)) return out;
      const bo=b.bounce && typeof b.bounce==='object' ? b.bounce : null;
      const lag=bo ? Math.max(0,Math.round((endT-clock(bo.t))/60)) : 0;
      if(bo){out.need=20+lag;out.t=bo.t;out.ref=bo.ref;}
      if(out.run!==null) out.s15=out.run>=out.need ? true : o.span>out.run ? false : null;
      out.s5=bo ? true : b.bounce===false ? false : null;
      out.s1=bo ? bo.follow : null;
      // Both premiums under yesterday's lines is decay or falling volatility.
      if(out.run>=15 && Number.isInteger(b.run) && b.run>=15){out.tilt=true;out.ok=false;return out;}
      const ended=o.prev && out.s15!==true && endT-clock(o.prev.to)<=900 ? o.prev : null;
      if(out.s15===true && bo && bo.follow===true && bo.held) {
        const line=bo.ref==='today' ? buy.today : buy.prior;
        out.ok=valid(line) && buy.px>line && valid(sell.prior) && sell.px<sell.prior;
        if(!out.ok) out.invalid='prices have left the setup since the '+bo.t+' bounce';
      } else if(bo && bo.follow===false) {
        out.ok=false; out.invalid='no 1m follow-through after the '+bo.t+' bounce';
      } else if(bo && !bo.held) {
        out.ok=false; out.invalid='the bounce lost its line after '+bo.t;
      } else if(ended?.why==='reclaimed') {
        out.ok=false; out.invalid='the opposing premium came back to its line at '+ended.to+' after '+ended.len+' minutes under it';
      } else if(out.s15===false || b.bounce===false) out.ok=false;
      return out;
    }
    function pairOf(label,ce,pe) {
      const call=option(ce,'CE'),put=option(pe,'PE');
      const own=dir===1?call:put,opp=dir===1?put:call;
      // Only one ordered event per moneyness pair. Rechecks of the same
      // minutes and individual 15/5/1 stages never add votes. A rolling
      // early indication is neither a vote nor a tested zero: sequence stays
      // null, so its budget is left uncovered and the pair stays pending.
      let sequence=null,fwd=null,rev=null,legacy=false;
      if(modern) {
        fwd=setup(own,opp); rev=setup(opp,own);
        if(fwd.ok===true) sequence=1;
        else if(rev.ok===true) sequence=-1;
        else if(fwd.ok===false && rev.ok===false) sequence=0;
      } else if(!ordered && own?.timing && opp?.timing) {
        legacy=true;
        const forward=complete(own,opp), reverse=complete(opp,own);
        if ((forward && reverse) || (forward && aligned(own,opp)) || (reverse && aligned(opp,own)))
          sequence=Number(path(own,opp))-Number(path(opp,own));
      }
      return {label,ce,pe,call,put,own,opp,sequence,fwd,rev,legacy};
    }
    for(const step of [0,1,2,-1]) {
      const row=pairOf(roles[pairs.length],s.atm-step*50,s.atm+step*50);
      for(const leg of [row.call,row.put]) {
        if(!leg) continue;
        observed++;
        shared+=leg.common;
        withSide+=Number(leg.points>0); against+=Number(leg.points<0);
        record(leg.points,leg.capacity,leg.overlap);
      }
      if(row.sequence!==null){record(row.sequence*pairBudget,pairBudget); paths++; matched+=Number(row.sequence!==0);}
      pairs.push(row); byStrike.set(dir===1?row.ce:row.pe,row);
    }
    const optionNet=plus-minus;
    if(future) record(future.points,future.capacity,future.overlap);
    const scope=observed+'/8 · '+(future?'Fut':'No fut');
    const breakdown={pairs,future,through,covered,side,pairBudget};
    const net=plus-minus;
    const disagree=!!future && future.points*optionNet<0;
    // A held or selected strike outside the eight adds no points. It still
    // gets its own mirrored pair and sequence from the same packet.
    const outsiders=new Map();
    const pairFor=k=>{
      if(byStrike.has(k)) return byStrike.get(k);
      if(!valid(k)) return null;
      if(!outsiders.has(k)) outsiders.set(k,pairOf(s.pos?.strike===k && s.pos?.rr===side?'Held':'Selected',
        dir===1?k:2*s.atm-k,dir===1?2*s.atm-k:k));
      return outsiders.get(k);
    };
    const tri=v=>v===true?1:v===false?0:null;
    const yes=(v,wait)=>v===true?'yes':v===false?'no':wait;
    // Glanceable evidence: futures and every contract, each with its anchor
    // source and time, swing importance, 15/5/1 progress, a conflict flag and
    // a reason when anything is missing. Built only from values used above.
    function facts(k,r,outside) {
      const fwd=r?.fwd, stats={swings:0,imp:0,sampled:0,err:0,wicks:0,holes:0,span:null}, earlier=[];
      const swingCell=p=>p ? price(p.line)+' @'+p.t : null;
      const srcOf=p=>!p ? null : p.src==='sampled' ? '1s px×vol' : p.src==='exchange' ?
        (valid(p.err) ? 'exch ±'+price(p.err) : 'exch turnover') : '45-bar rule';
      const progress=x=>!x ? '—' : x.run===null && x.s5===null ? 'no candles' :
        '15 '+(x.s15===true?'✓':Math.min(x.run??0,x.need)+'/'+x.need)+' · 5 '+(x.s5===true?'✓ '+x.t:x.s5===false?'✗':'–')+
        ' · 1 '+(x.s1===true?'✓':x.s1===false?'✗':'–');
      // The owner's rule on chart candles of the 09:15 grid, beside the rolling run.
      const span=(to,mins)=>hhmm(clock(to)-60*mins)+'–'+to;
      const mark=v=>v===true?'✓':v===false?'✗':'–';
      const chartCell=x=>!x ? '—' : x.state==='chart' ? 'chart ✓ '+hhmm(clock(x.k5.t)+60) :
        x.state==='early' ? 'early · '+progress(x) : progress(x);
      const looksOf=x=>!x || (!x.k15 && !x.k5) ? null : [x.k15&&'15m '+x.k15[1]+'/900',x.k5&&'5m '+x.k5.looks+'/300',
        x.k5&&Number.isFinite(x.k5.one)&&'1m '+x.k5.one+'/60'].filter(Boolean).join(' · ');
      const candles=x=>!x || (!x.k15 && !x.k5) ? null : [x.k15&&'15m '+span(x.k15[0],15),x.k5&&'5m '+span(x.k5.t,5),
        x.k5&&x.c1!==null&&'1m '+span(hhmm(clock(x.k5.t)+60),1)].filter(Boolean).join(' · ');
      const names={chart:'Chart confirmed',early:'Early indication (rolling)',invalid:'Invalidated',tilt:'Decay, not direction',
        none:'No setup',wait:'Not yet'};
      const line=(key,role,leg,p,own)=>{
        const row=swingRow(key), hi=row?.high, lo=row?.low, x=own?p.fwd:p.rev, why=leg?null:missing(key);
        if(row?.day){stats.wicks+=row.day.wicks||0;stats.holes+=row.day.holes||0;}
        if(leg) for(const q of row?.earlier||[]) earlier.push([key.replace('|',' '),q.day.slice(5),q.kind+' @'+q.t,q.line,leg.px,
          near(leg.px-q.line,2),Number.isFinite(q.rank)?q.rank:null]);
        if(Number.isInteger(row?.stages?.span)) stats.span=stats.span===null?row.stages.span:Math.min(stats.span,row.stages.span);
        for(const q of [hi,lo]) if(q){
          stats.swings++;stats.imp=Math.max(stats.imp,q.rank||0);
          stats.sampled+=Number(q.src==='sampled');stats.err=Math.max(stats.err,q.err||0);
        }
        const flags=[];
        if(why) flags.push(why);
        else {
          if(x?.ok===true) flags.push(own?'chart setup ✓':'opposite chart setup ✓');
          if(x?.state==='early') flags.push(own?'early indication only':'opposite early indication');
          if(own && x?.invalid) flags.push('invalidated');
          if(own && x?.tilt) flags.push('decay, not direction');
          if(leg.points<0) flags.push('conflict');
          if(leg.common) flags.push(leg.common+' earlier line'+(leg.common>1?'s':'')+' left out');
          if(!valid(leg.prior)) flags.push('no previous-session line');
          if(!row?.stages) flags.push(row?.day?.why ? 'candles · '+row.day.why : 'candles · no completed minute yet');
        }
        const ranks=[hi&&'H '+hi.rank,lo&&'L '+lo.rank].filter(Boolean).join(' · ');
        const sources=[...new Set([srcOf(hi),srcOf(lo)].filter(Boolean))].join(' · ');
        return [key.replace('|',' '),role,leg?.px??null,leg?.today??null,valid(leg?.prior)?leg.prior:null,
          leg&&valid(a.options[key][2])?a.options[key][2]:null,swingCell(hi),swingCell(lo),ranks||null,sources||null,
          own ? chartCell(x) : row?.stages && Number.isInteger(row.stages.run) ?
            'under '+row.stages.run+'m'+(row.stages.chart?' · chart candle':'') : '—',flags.join(' · ')||'—'];
      };
      const rows=[];
      const fs=first.futureSwings||[], fhi=fs.find(p=>p.kind==='high'), flo=fs.find(p=>p.kind==='low');
      rows.push(['Nifty fut',f?.expiry?'Fut '+f.expiry.slice(5):'Futures',future?fp:null,future?f.today:null,
        future&&valid(f.previous)?f.previous:null,future&&valid(f.second)?f.second:null,
        swingCell(fhi)&&swingCell(fhi)+(fhi.day?' '+fhi.day.slice(5):''),swingCell(flo)&&swingCell(flo)+(flo.day?' '+flo.day.slice(5):''),
        [fhi&&Number.isFinite(fhi.rank)&&'H '+fhi.rank,flo&&Number.isFinite(flo.rank)&&'L '+flo.rank].filter(Boolean).join(' · ')||null,
        fs.length?'1m HLC3':null,'—',
        !future ? (!fp?'no fresh futures print in the packet':!valid(f?.today)?'no futures average and volume':'futures quote or trade older than 5 s') :
          future.points<0 ? 'conflict' : future.points>0 ? 'with this side' : 'balanced']);
      for(const p of pairs) for(const rr of [side,opposite]) {
        const strike=rr==='CE'?p.ce:p.pe, leg=rr==='CE'?p.call:p.put;
        rows.push(line(strike+'|'+rr,p.label+(p.label==='2 ITM'?' · 100-pt ITM':''),leg,p,rr===side));
      }
      if(outside && r) for(const rr of [side,opposite]) {
        const strike=rr==='CE'?r.ce:r.pe, leg=rr==='CE'?r.call:r.put;
        rows.push(line(strike+'|'+rr,rr===side?r.label+' · no points':'Mirror · no points',leg,r,rr===side));
      }
      const result=p=>p.sequence===1?(p.legacy?'confirmed (45-bar clock rule)':'chart confirmed'):
        p.sequence===-1?'opposite chart confirmed':
        p.fwd?.state==='early'?'waiting · '+(p.fwd.wait||'chart candles'):
        p.rev?.state==='early'?'opposite early indication · no points':
        p.fwd?.invalid?'invalidated · '+p.fwd.invalid:p.fwd?.tilt?'both under yesterday’s lines · decay':
        p.legacy?(p.sequence===0?'no setup (45-bar rule)':'cannot test (45-bar rule)'):
        !p.own||!p.opp?'cannot test · a leg is missing':p.fwd?.ok===false?'no setup':
        p.fwd?.gap?'cannot test · sampling gap at '+p.fwd.gap:'not yet'+(p.fwd?.wait?' · '+p.fwd.wait:'');
      const off=ref=>ref==='today'?'today’s line':'yesterday’s line';
      const stage=p=>{const x=p.fwd;return [p.label+' '+(dir===1?p.ce:p.pe)+'/'+(dir===1?p.pe:p.ce),
        p.legacy?(p.sequence===1?'Chart confirmed':'—'):x?names[x.state]:'—',
        x?.k15?span(x.k15[0],15)+' ✓':x?.wait&&/closes/.test(x.wait)?x.wait.replace('chart candle ',''):x?'–':null,
        x?.k5?span(x.k5.t,5)+' '+(x.k15&&x.c15?'✓':'bounce')+' off '+off(x.k5.ref):x?mark(x.c5):null,
        x?.k5?(x.c1===true?'✓ '+hhmm(clock(x.k5.t)+60):x.c1===false?'✗':'pending'):x?'–':null,
        x?(x.run!==null?x.run+'m under (needs '+x.need+')':'no run')+(x.t?' · 5m to '+x.t+' off '+off(x.ref)+' · 1m '+mark(x.s1):' · 5m '+mark(x.s5)):null,
        looksOf(x),result(p)];};
      const badges=[{text:'AVWAP '+signed(net)+' of 15 · '+signed(covered).replace('+','')+' covered',tone:net>0?'plus':net<0?'minus':'quiet'},
        {text:observed+'/8 fresh · '+(future?'futures fresh':'no futures'),tone:observed===8&&future?'plus':'need'}];
      if(r && fwd) badges.push({text:k+' '+side+' · rolling '+progress(fwd),tone:'quiet'});
      if(r?.sequence===1) badges.push({text:'Chart confirmed · '+(fwd?.k15?'15m to '+fwd.k15[0]+', 5m to '+fwd.k5.t+', 1m to '+
        hhmm(clock(fwd.k5.t)+60):'45-bar clock rule'),tone:'plus'});
      if(r?.sequence===-1) badges.push({text:'Opposite chart setup confirmed',tone:'minus'});
      if(fwd?.state==='early') badges.push({text:'Early indication · '+(fwd.wait||'chart candles pending'),tone:'need'});
      else if(r?.rev?.state==='early') badges.push({text:'Opposite early indication · no points',tone:'need'});
      if(fwd && (fwd.k15||fwd.k5)) badges.push({text:'Sampled 1/s, not exchange OHLC · '+looksOf(fwd),tone:'quiet'});
      if(fwd?.invalid) badges.push({text:'Invalidated · '+fwd.invalid,tone:'minus'});
      if(fwd?.tilt) badges.push({text:'Both under yesterday’s lines · decay, not direction',tone:'quiet'});
      if(disagree) badges.push({text:'Conflict · futures against the options',tone:'minus'});
      if(outside) badges.push({text:k+' '+side+' is outside the eight · no points',tone:'need'});
      if(observed<8) badges.push({text:(8-observed)+' of 8 contracts missing · reasons in the table',tone:'need'});
      if(shared) badges.push({text:shared+' earlier-session lines left out · decay or IV',tone:'quiet'});
      badges.push({text:'Put rule mirrors the call rule · design choice',tone:'quiet'});
      const tables=[{title:'AVWAP matrix · futures and eight contracts · options '+(a.expiry||'—')+' · through '+(through||'—'),
        note:'09:15 anchors: exchange average × volume for today, '+m.previous+' and '+m.second+
          '. Swings: most prominent confirmed high and low today at the pivot minute; importance in typical 1m ranges. '+
          'One look per second: only a new day high or low between looks is added; other wicks cannot be seen.',
        head:['Contract','Role','Price','Today','Prev day','2 back','Swing high','Swing low','Importance','Swing source','Setup','Flag or reason'],
        rows},
        {title:'Setup by pair · '+(side==='CE'?'call':'put')+' · chart candles confirm, rolling minutes only indicate',
          note:'Chart confirmed = opposing 15m chart candle wholly under its previous-session line, closed before a 5m chart candle bounce began, '+
            'then the next 1m candle. Only that earns the pair’s points. A rolling 21-minute run is an early indication: no point. '+
            'One look a second, not exchange OHLC. Put mirrors call (design choice).',
          head:['Pair','State','15m chart candle','5m chart bounce','1m follow','Rolling run','Looks','Result or waiting for'],
          rows:[...pairs,...(outside&&r?[r]:[])].map(stage)}];
      if(earlier.length) tables.push({title:'Earlier-session premium swings · context only, no points',
        note:'Each premium’s own most prominent swing high and low on '+m.previous+' and '+m.second+
          ', its AVWAP carried to now with exchange turnover. Not scored: against an earlier session’s line a premium carries decay.',
        head:['Contract','Session','Swing','Line','Price','Gap','Importance'],rows:earlier.slice(0,40)});
      // Both readings are recorded apart so the journal can compare the rules.
      const refs=[fwd?.k5&&'chart '+fwd.k5.ref+(valid(fwd.line)?' '+price(fwd.line):'')+' @'+fwd.k5.t,
        fwd?.t&&'roll '+fwd.ref+(valid(fwd.rline)?' '+price(fwd.rline):'')+' @'+fwd.t].filter(Boolean).join(' · ');
      const record={net:near(net,3),covered:near(covered,3),fresh:observed,fut:Number(!!future),
        fut_pts:future?near(future.points,3):null,opt_pts:near(optionNet,3),pairs_tested:paths,setups:matched,
        conflict:Number(disagree),sel:k+' '+side,sel_outside:Number(!!outside),sel_seq:r?.sequence??null,
        sel_state:r?.legacy?(r.sequence===1?'chart':r.sequence===0?'none':'wait'):fwd?.state??null,
        chart_confirmed:Number(r?.sequence===1),rolling_seen:Number(!!fwd?.roll),
        sel_candles:candles(fwd),sel_looks:looksOf(fwd),sel_wait:fwd?.wait??null,sel_ref:refs||null,
        sel_run:fwd?.run??null,sel_need:fwd?.need??null,sel_15:tri(fwd?.s15),sel_5:tri(fwd?.s5),sel_1:tri(fwd?.s1),
        sel_chart:Number(!!fwd?.chart),sel_invalid:fwd?.invalid?fwd.invalid.slice(0,60):null,sel_tilt:Number(!!fwd?.tilt),
        through:through||null,rule:modern?'chart+rolling21':'clock45',swings:stats.swings,imp_max:stats.imp,
        sampled_lines:stats.sampled,err_max:stats.err,wicks:stats.wicks,holes:stats.holes,min_span:stats.span,
        shared,earlier:earlier.length,expiry:a.expiry||null,fut_expiry:f?.expiry||null};
      return {badges:badges.slice(0,10).map(x=>({text:clip(x.text),tone:x.tone})),tables,record,steps:steps(r)};
    }
    // Four lights for the owner's sequence (docs 194 section 4). Display only, read from the
    // same setup() result. pass, fail, wait (its turn or its time has not come), blind (not seen).
    function steps(r) {
      const x=r?.fwd, b=r?.own?.stage, o=r?.opp?.stage, seen=!!x&&!!b&&!!o&&live&&valid(r.own.prior)&&valid(r.opp.prior);
      const first=!seen||x.run===null?'blind':x.tilt?'fail':x.latest15?'pass':x.run>0?'wait':'fail';
      const five=!seen?'blind':first!=='pass'||!x.k15||!x.k5?'wait':x.k5.held&&x.c1!==false?'pass':'fail';
      const one=!seen?'blind':five==='fail'?'fail':five!=='pass'||x.c1===null?'wait':x.state==='chart'?'pass':'fail';
      return [['15m '+(opposite==='PE'?'put':'call')+' below',first],
        ['Futures',!future?'blind':future.points>0?'pass':future.points<0?'fail':'wait'],
        ['5m bounce',five],['1m hold',one]].map(([label,state])=>({label,state}));
    }
    if(!covered) {
      const k=s.pos?.strike??s.atm, r=pairFor(k);
      const none=absent('No fresh option or futures AVWAP prices are available.',
        ['AVWAP requires dated, fresh observer prices. Missing charts receive no points.']);
      return {...none,scope,breakdown,facts:facts(k,r,!byStrike.has(k))};
    }
    const result={scope,breakdown,value:Math.max(-100,Math.min(100,100*net/covered)),quality:covered/15,
      overlap:Math.min(plus,minus),
      items:[`${paths}/4 pairs have complete directional tests. ${matched} show a chart-confirmed setup. Only the eight specified contracts and Nifty futures can add points.`,
        ordered?'Each premium has ¼ point for opening lines and ¼ for distinct swings. Each confirmed 15/5/1 sequence earns two points. Futures have three points.':
        'Each option has half a point for opening lines and half for distinct swings. Each pair has one point for the whole chart-confirmed 15/5/1 sequence. Futures have three points.',
        'Chart confirmation · a 15m chart candle (09:15 grid) of the opposing premium wholly under its previous-session line, closed before a 5m chart candle bounce began, then the next 1m candle holding above and closing higher. A later close never validates an earlier bounce.',
        'Early indication · the same pattern on any 21 completed minutes in a row. It earns no point, leaves the pair’s budget uncovered and stays pending. Candles are sampled once a second (45 of 60 looks make a minute), not exchange OHLC.',
        'Swings are ranked by prominence, not age, over the whole session. The put setup mirrors the call setup; that mirror is a design choice.',
        'When both mirrored premiums sit on the same side of an earlier session’s line, that line is left out for both. Decay or volatility, not direction.']};
    const futPart=v=>v==null?'unverified':signed(v)+' pts';
    const futureText=future ? `Nifty futures at ${price(fp)} are ${fp>f.today?'above':fp<f.today?'below':'at'} today's ${price(f.today)} anchor. Futures for this ${side==='CE'?'call':'put'} · session lines ${futPart(future.open)}, swings ${futPart(future.swing)}, net ${signed(future.points)} pts.` :
      'A fresh futures comparison is missing.';
    const againstPairs=pairs.filter(r=>(r.call?.points||0)+(r.put?.points||0)+pairBudget*(r.sequence||0)<0)
      .map(r=>r.label);
    const objections=againstPairs.length?` Opposing pairs include ${againstPairs.join(', ')}.`:'';
    const counts=observed?`Of ${observed}/8 fresh options, ${withSide} support this ${side==='CE'?'call':'put'}, ${against} oppose and ${observed-withSide-against} are balanced.`:'No matching option prices are fresh.';
    const decay=shared?` ${shared} earlier-session line${shared>1?'s are':' is'} left out because both mirrored premiums sit on the same side · decay or volatility, not direction.`:'';
    const common=decay+` AVWAP contributes ${signed(net)} of 15 points. ${counts}${objections} ${futureText}`;
    // The one fact the reading itself needs from the drill-down: does any contract shown there
    // carry a swing of an earlier session? Asked for a strike whose tables nobody displays.
    function carried(r,outside) {
      const has=(strike,rr,leg)=>!!leg && (swingRow(strike+'|'+rr)?.earlier||[]).length>0;
      return pairs.some(p=>has(p.ce,'CE',p.call)||has(p.pe,'PE',p.put)) ||
        !!(outside && r && (has(r.ce,'CE',r.call)||has(r.pe,'PE',r.put)));
    }
    let anyCarried=null;
    // The pair can be complete in either direction. Only a positive chart
    // sequence WITH wider agreement confirms the option being considered.
    // Log both directions at observation time, including the flat second leg.
    function setupProof(r,pending){
      if(!modern || !r)return null;
      const x=r.fwd, b=r.own?.stage, o=r.opp?.stage;
      const seq=r.sequence, sign=seq===-1?-1:1;
      const state=!r.own||!r.opp?'missing_price':
        !valid(r.own.prior)||!valid(r.opp.prior)?'missing_anchor':
        !live||!b||!o||!Number.isInteger(o.run)?'missing_history':
        x.tilt?'both_below':
        seq&&!future?'missing_futures':
        seq&&future.points*sign<=0?'futures_disagree':
        seq&&optionNet*sign<=0?'basket_disagree':
        seq===1&&!pending?'confirmed':seq===-1&&!pending?'opposite':
        o.quiet?'quiet_15':x.unverified15?'unverified_15':
        !x.latest15?(x.gap?'history_gap':x.run?'forming_15':'need_15'):
        !x.k5&&Math.floor(endT/300)*300>=clock(x.latest15)+300&&b.span<5+(endT%300)/60?'missing_5':
        !x.k15||!x.k5?'need_5':
        x.c1===null?(endT>clock(x.k5.t)?'missing_1':'forming_1'):x.c1===false?'failed_1':
        !x.k5.held?'lost_5':'price_left';
      const miss=b?.miss5;
      const lastMiss=state==='need_5'&&Array.isArray(miss)&&miss.length===3&&
        clock(miss[0])>=clock(x.latest15)+300&&clock(miss[0])<=endT?miss:null;
      return {v:1,state,qualified:state==='confirmed',ce:r.ce,pe:r.pe,through,seq,
        fut:future?near(future.points,3):null,basket:near(optionNet,3),
        under:x.run,closed15:x.latest15??null,prior15:x.k15?.[0]??null,
        bounce:x.k5?.t??null,ref:x.k5?.ref??null,follow:x.c1,held:x.k5?.held??null,
        reverse15:r.rev?.k15?.[0]??null,reverse5:r.rev?.k5?.t??null,
        reverse1:r.rev?.c1??null,early:!!x.roll,miss5:lastMiss,
        miss1:state==='failed_1'?b.miss1??null:null,
        next5:state==='need_5'?hhmm(Math.floor(endT/300)*300+300):null,
        wait:x.wait,looks:[x.k15?.[1]??null,x.k5?.looks??null,x.k5?.one??null]};
    }
    // One answer per strike and publication. `slim` leaves the drill-down facts out.
    const fits=new Map();
    function fit(k,slim) {
      const whole=fits.get(k);
      if(whole) return whole;
      const made=fitted(k,!!slim);
      if(!slim) fits.set(k,made);
      return made;
    }
    function fitted(k,slim) {
      const r=pairFor(k), outside=!byStrike.has(k);
      let pending=true, reason, leg='';
      if(!r) reason='No strike is selected. Its confirmation is unavailable.';
      else {
        const otherStrike=dir===1?r.pe:r.ce, other=otherStrike+' '+opposite;
        const title=k+' '+side;
        if(r.own) leg=` ${title} trades at ₹${price(r.own.px)}`+(valid(r.own.prior)?
          ` against its previous-session line of ₹${price(r.own.prior)}.`:' with no previous-session line.');
        const pivots=swingRow(k+'|'+side);
        const nearest=r.own && [pivots?.high,pivots?.low].filter(Boolean)
          .sort((x,y)=>Math.abs(x.line-r.own.px)-Math.abs(y.line-r.own.px))[0];
        if(r.own && nearest) {
          const gap=r.own.px-nearest.line;
          leg+=` It is ${Math.abs(gap)<.005?'at':'₹'+price(Math.abs(gap))+(gap>0?' above':' below')} the ₹${price(nearest.line)} AVWAP from the ${nearest.t} swing ${nearest.kind}.`;
        }
        const x=r.fwd;
        if(!r.own || !r.opp) reason=`The ${r.label} pair needs fresh prices for both ${title} and ${other}. `+
          [!r.own&&title+' · '+missing(k+'|'+side),!r.opp&&other+' · '+missing(otherStrike+'|'+opposite)].filter(Boolean).join('. ')+'.';
        else if(!valid(r.own.prior)||!valid(r.opp.prior))
          reason='Previous-session 09:15 data missing for '+[!valid(r.own.prior)&&title,!valid(r.opp.prior)&&other].filter(Boolean).join(' and ')+'.';
        else if(r.sequence) {
          const buy=r.sequence>0?title:other,sell=r.sequence>0?other:title;
          reason=`${sell} held below its prior anchor for a full 15m sample before ${buy} bounced over 5m and extended for 1m.`;
          if(!r.legacy) {
            const y=r.sequence>0?r.fwd:r.rev;
            reason=`Chart confirmed · ${sell} 15m chart candle to ${y.k15[0]} wholly under its previous-session line, then ${buy} bounced in the 5m chart candle to ${y.k5.t} off ${y.k5.ref==='today'?'today’s':'yesterday’s'} line and the 1m candle to ${hhmm(clock(y.k5.t)+60)} held and closed higher.`+
              ` Sampled once a second, not exchange OHLC · looks 15m ${y.k15[1]}/900, 5m ${y.k5.looks}/300, 1m ${y.k5.one}/60.`;
          }
          pending=!future || disagree || future.points*r.sequence<=0 || optionNet*r.sequence<=0;
          if(!future) reason+=' Futures confirmation is unavailable.';
          else if(!future.points || !optionNet) reason+=' Options and futures have yet to agree on a direction.';
          else if(pending && !disagree) reason+=' The wider readings conflict with this sequence.';
        } else if(!x) {
          if(r.sequence===null) {
            const progress=key=>{
              const row=a.swings?.rows?.[key], n=row?.continuous;
              if(Number.isInteger(n)&&n>=0)return n+'m';
              const day=swingRow(key)?.day;
              if(day?.why)return 'interrupted · '+day.why;
              if(!row)return 'awaiting a complete sampling interval';
              if(row.minutes===0)return 'first complete minute pending';
              return 'unverified continuity';
            };
            reason=`${title} and ${other} need complete 15m, 5m and 1m samples against their previous-session anchors. Continuous closed minutes · ${title} ${progress(k+'|'+side)}, ${other} ${progress(otherStrike+'|'+opposite)}. `+timingWindow(through,s.now.slice(11,16));
          }
          else if(!complete(r.own,r.opp)) reason=`The reverse test is complete but ${title} still lacks a full 15m, 5m and 1m sequence.`;
          else if(!r.opp.timing.prior || !r.opp.timing.latest) reason=`${other} needs a full 15m sample below its prior anchor before the bounce and must still pass the latest 15m check.`;
          else if(!r.own.timing.bounce) reason=`${other} cleared its 15m test. Waiting for ${title} to touch and reclaim its own line over 5m.`;
          else if(!r.own.timing.follow) reason=`${title} bounced but the next 1m sample did not hold above its line and extend the bounce.`;
          else reason=`${title} and ${other} no longer straddle their prior anchors in the required direction.`;
        }
        else if(x.state==='early') reason=`Early indication (rolling) · the chart setup is waiting · ${x.wait||'chart candles pending'}. `+
          `${other} has been under its previous-session line for ${x.run} completed minutes in a row and ${title} bounced over the 5 minutes to ${x.t} with 1m follow-through, on rolling minutes. `+
          `That is not the chart confirmation: `+(x.k15&&!x.k5?`the ${other} 15m chart candle to ${x.k15[0]} is complete, and no 5m chart candle since has been the bounce.`:
            x.k5&&!x.c15?`no ${other} 15m chart candle had closed under the line before the ${title} 5m chart candle to ${x.k5.t} began.`:
            x.k15&&x.k5?`the 5m chart candle to ${x.k5.t} has not been confirmed by its next 1m candle.`:
            `no ${other} 15m chart candle has closed wholly under the line inside this run.`)+' No point is counted.';
        else if(r.rev?.state==='early') reason=`Early indication for the opposite side (rolling) · ${title} has been under its previous-session line while ${other} bounced. Not chart-confirmed · ${r.rev.wait||'chart candles pending'}. No point is counted either way.`;
        else if(x.invalid) reason=`Setup invalidated · ${x.invalid}.`;
        else if(x.tilt) reason=`${title} and ${other} have both been under their previous-session lines for 15 minutes or more. That is decay or falling volatility, not direction, so the 15m test is not counted.`;
        else if(x.latest15 && !x.k15) reason=other+' cleared its 15m chart test to '+x.latest15+'. Waiting for '+x.wait+'.';
        else if(x.k15 && !x.k5) reason=other+' cleared its 15m chart test to '+x.k15[0]+'. Waiting for '+title+' to touch and reclaim a line in a later 5m chart candle.';
        else if(x.k15 && x.k5 && x.c1===null) reason=title+' bounced to '+x.k5.t+'. Waiting for the next completed minute ('+x.wait+').'+(endT>clock(x.k5.t)?' Its result is missing.':'');
        else if(x.s15!==true) {
          const span=key=>{const row=swingRow(key), n=row?.stages?.span;
            return Number.isInteger(n) ? n+'m' : row?.day?.why ? 'interrupted · '+row.day.why : 'no completed minute yet';};
          reason=x.run===null || !r.own.stage || !r.opp.stage ? `${title} and ${other} need completed 1m candles against their previous-session anchors. Minutes in a row · ${title} ${span(k+'|'+side)}, ${other} ${span(otherStrike+'|'+opposite)}. `+timingWindow(through,s.now.slice(11,16)) :
            `${other} has ${Math.min(x.run,x.need)} of ${x.need} completed minutes wholly under its previous-session line`+
            (x.s15===null?` (its record is ${span(otherStrike+'|'+opposite)} long)`:'')+(x.gap?`. A sampling gap at ${x.gap} ended an earlier run`:'')+
            (x.t?`. The ${title} bounce to ${x.t} came before the 15m test was complete.`:`. Then a 5m ${title} bounce and 1m follow-through are needed.`);
        }
        else if(x.s5!==true) reason=`${other} cleared its 15m test (${x.run} minutes${x.chart?', a whole chart candle among them':''}). Waiting for ${title} to touch and reclaim a line over 5 completed minutes.`;
        else if(x.s1===null) reason=`${other} cleared its 15m test and ${title} bounced over the 5m to ${x.t}. Waiting for the next completed minute to hold above the line and close higher.`;
        else reason=`${title} and ${other} no longer straddle their anchors in the required direction.`;
        if(outside) reason=`${title} is outside the eight scored contracts, so it adds no points. Its own pair with ${other} is read from the same data. `+reason;
      }
      if(disagree) reason+=' The options and futures point in opposite directions.';
      const setup=setupProof(r,pending);
      if(setup?.miss5){
        const [time,yesterday,today]=setup.miss5;
        reason+=' The 5m candle to '+time+' · yesterday’s line · '+yesterday+' · today’s line · '+today+'.';
      }
      const shown=slim ? null : facts(k,r,outside);
      const earlier=shown ? shown.record.earlier : outside ? carried(r,true) : anyCarried??=carried(r,false);
      return {...result,detail:common+leg,reason,pending,confirmation:r?.sequence,setup,facts:shown,
        items:earlier?result.items:[...result.items,
          'Earlier-session premium swings · none saved for these contracts. The observer saves them at each close it records.']};
    }
    return {...fit(s.pos?.strike??s.atm,brief),forStrike:fit};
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
      if(!mark(s,a,key,now))continue;
      // A producer that sends the day history is read by prominence alone:
      // neither the 45-bar pivots nor the watched pair's own pivots are used.
      const modern=!!data.days;
      if(r && Number.isInteger(r.minutes) && r.minutes>=0 && r.minutes<=45 &&
          r.minutes*60<=end-OPEN && Array.isArray(r.pivots)) {
        row.minutes=r.minutes;
        const span=Number.isInteger(r.span) && r.span>=r.minutes && r.span<=45 ? r.span : r.minutes;
        if(r.minutes>=5 && !modern) addPivots(row,r.pivots,end,span);
      }
      // Retain the original reference calculation at the same minute if
      // Side Watch already has a confirmed swing for that exact contract.
      const ref=sw?.samples?.[rr];
      // Unversioned legacy summaries belong to the initial connection only.
      const sameClock=sw?.generation===a.generation || (sw?.generation==null && a.generation===0 &&
        !(s.blackout?.gaps_today>0));
      if(!modern && sameClock && sw?.ok===true && sw.day===a.day && sw.expiry===a.expiry && sw.t===data.through &&
          sw.samples?.t===sw.t && sw.made<=s.published_s && s.published_s-sw.made<=90 &&
          ref?.side===rr && ref.strike===Number(k) && ref.strike===sw[rr==='CE'?'call':'put']?.strike &&
          Array.isArray(ref.pivots) && ref.pivots.length) {
        addPivots(row,ref.pivots,end,45);
      }
      // This premium's own swings from the two earlier sessions. Shown, not
      // scored: against an earlier session's line a premium carries decay.
      const carried=a.earlier?.[key];
      if(Array.isArray(carried)) row.earlier=carried.filter(p=>['high','low'].includes(p?.kind) && valid(p.line) &&
        Number.isFinite(clock(p.t)) && (p.day===a.previous || p.day===a.second)).slice(0,4);
      // Day-history swings are ranked by prominence over the whole session,
      // not by age over 45 minutes, and no watched pair gets precedence.
      const d=data.days?.[key];
      if(!d || typeof d!=='object') continue;
      row.day={bars:d.bars,holes:d.holes,seen:d.seen,breaks:d.breaks,wicks:d.wicks,first:d.first,why:d.why};
      if(d.stages?.at===data.through && Number.isInteger(d.stages.span)) row.stages=d.stages;
      const ranked=clock(d.sig_at);
      if(!Array.isArray(d.sig) || !(ranked<=end && end-ranked<=120)) continue;
      row.ranked='prominence';
      if(row.minutes===null && Number.isInteger(d.bars)) row.minutes=d.bars;
      for(const p of [...d.sig].sort((x,y)=>y?.rank-x?.rank)) {
        if(!['high','low'].includes(p?.kind) || !valid(p.line) || !Number.isFinite(p.rank) || row[p.kind]) continue;
        const start=clock(p.t), known=clock(p.known);
        if(start>=OPEN+120 && known===start+180 && known<=end) row[p.kind]=p;
      }
    }
    return {through:data.through,rows};
  }
  function source(s) {
    const frame=window.observerInputs;
    if(frame && frame.state===s && frame.source)return frame.source;
    let b=null, a=null, route='waiting', rank=-1;
    const day=s.now.slice(0,10), when=s.published_s;
    if(s.mode==='live' && s.feed==='LIVE') {
      // The buffer covers publication skew only. A new causal packet may
      // explicitly clear marks or invalidate the old connection.
      let primary=null, backup=null;
      try{backup=window.SessionPanel?.backupCharts?.(s)||null;}catch{ /* primary remains independent */ }
      for(const packet of Array.isArray(window.niftyBreadth)?window.niftyBreadth:[]) {
        if(packet?.day!==day || !valid(packet.made) || packet.made>when || when-packet.made>3.5) continue;
        if(packet.stream==='backup') {
          if(!backup || packet.made>backup.made) backup=packet;
        } else if(!primary || packet.made>primary.made) primary=packet;
      }
      const now=clock(s.now.slice(11,16))+Number(s.now.slice(-2));
      for(const packet of [primary,backup]) {
        if(packet?.day!==day || !valid(packet.made) || packet.made>when || when-packet.made>3.5)continue;
        if(packet.stream!=='backup' && Array.isArray(packet.stocks) && packet.stocks.length===50 &&
           (!b || packet.made>b.made)) b=packet;
        const candidate=packet.anchors;
        if(!candidate || candidate.day!==day || !valid(candidate.made) || candidate.made>packet.made ||
            when-candidate.made>3.5 || !Number.isInteger(candidate.generation) ||
            candidate.generation!==s.reconnects) continue;
        // Pick one self-consistent envelope. Never splice marks, context or
        // timing between the cash observer and the backup.
        // A stale or unrelated mark must not mask a usable standby reader.
        // Retain recency as the tie-breaker, never rank by score direction.
        const same=candidate.expiry===s.w0;
        const usable=same && valid(s.atm) && [0,1,2,-1].some(n=>
          mark(s,candidate,(s.atm-n*50)+'|CE',now) || mark(s,candidate,(s.atm+n*50)+'|PE',now));
        const future=valid(candidate.future?.today) && typeof candidate.future.expiry==='string' &&
          candidate.future.expiry>=day && futureFresh(s) && !!mark(s,candidate,'FUT',now);
        const score=Number(same)+Number(usable || future);
        if(!a || score>rank || (score===rank && (candidate.made>a.made ||
            (candidate.made===a.made && packet.stream!=='backup')))) {
          a=candidate;
          rank=score;
          route=packet.stream==='backup'?'backup':'independent';
        }
      }
    }
    const selected={b,a,route};
    if(frame && frame.state===s)frame.source=selected;
    return selected;
  }
  function mark(s,a,key,now) {
    const pair=a.marks?.[key];
    if(!Array.isArray(pair)) return;
    const [px,at]=pair;
    // The session clock is integral, but the publication includes fractions.
    if(valid(px) && valid(at) && at<=a.made && s.published_s-at<=5 &&
       at>=Math.floor(s.published_s)-(now-OPEN))
      return px;
  }
  function extra(s, side, aux, strike) {
    const day=s.now.slice(0,10), when=s.published_s;
    const {a,b,route}=source(s);
    if(!a || !(a.second<a.previous && a.previous<day))
      return {pricesOnly:a,items:['Swing and two-session anchors · waiting for fresh observer data.',
        b?.anchor_status||'Current connection has no verified anchor snapshot.']};
    const f=a.future||{}, items=[], futurePivots=[], futureSwings=[];
    const now=clock(s.now.slice(11,16))+Number(s.now.slice(-2));
    const currentFuture=mark(s,a,'FUT',now) && typeof f.expiry==='string' && f.expiry>=day &&
        futureFresh(s);
    const matrix={day,previous:a.previous,second:a.second,expiry:a.expiry,future:f.expiry,
      rows:[currentFuture?['Nifty fut',f.today,f.previous,f.second]:['Nifty fut',null,null,null]],selected:null};
    items.push('Session AVWAPs use exchange day averages and volume. A dash means a fresh price or same-contract history is missing.');
    if(route==='backup')items.push('Backup anchors · independent cash data is checked separately.');
    if (currentFuture && Array.isArray(f.pivots) && f.pivots.length) {
      for(const p of f.pivots) if(valid(p?.line) && ['high','low'].includes(p.kind) &&
          clock(p.start)>=OPEN+120 && clock(p.known)-clock(p.start)===180 && clock(p.known)<=clock(s.now.slice(11,16))) {
        futurePivots.push(p.line);
        futureSwings.push({kind:p.kind,t:p.start,known:p.known,line:p.line,rank:p.rank});
        items.push('Futures swing '+p.kind+' at '+p.start+' · AVWAP '+price(p.line)+' · confirmed '+p.known+' · 1m HLC3'+
          (Number.isFinite(p.rank)?' · importance '+p.rank+' typical 1m ranges.':'.'));
      }
    } else items.push('Futures swing anchors · need a fresh, confirmed pivot with two completed bars after it.');
    // Swings of the two earlier sessions, same futures month only. They join
    // the one futures swing family, so the futures budget stays three points.
    if (currentFuture && Array.isArray(f.earlier)) {
      for(const p of f.earlier) if(valid(p?.line) && ['high','low'].includes(p.kind) && clock(p.start)>=OPEN &&
          (p.day===a.previous || p.day===a.second)) {
        futurePivots.push(p.line);
        futureSwings.push({kind:p.kind,t:p.start,day:p.day,line:p.line,rank:p.rank});
        items.push('Futures swing '+p.kind+' on '+p.day+' at '+p.start+' · AVWAP '+price(p.line)+
          ' · 1m HLC3 to that close, exchange turnover since.');
      }
    }
    if (Object.values(f.methods||{}).some(x=>String(x).includes('HLC3')))
      items.push('Futures history includes a 1m typical-price estimate through 15:30. No roll adjustment.');
    if(a.expiry!==s.w0 || !a.options || (s.pos?.expiry && s.pos.expiry!==a.expiry)) {
      items.push('Option anchors · matching weekly expiry unavailable.');
      return {items,matrix,source:a,futurePivots,futureSwings};
    }
    const focus=new Set();
    for(const rr of [side,side==='CE'?'PE':'CE']) {
      if(valid(s.atm)) for (const n of [0,1,2,-1]) focus.add((s.atm+n*(rr==='CE'?-50:50))+'|'+rr);
    }
    if(valid(strike)) {
      focus.add(strike+'|'+side);
      // The mirror of a strike outside the eight, for its own pair.
      if(valid(s.atm) && valid(2*s.atm-strike)) focus.add((2*s.atm-strike)+'|'+(side==='CE'?'PE':'CE'));
    }
    const sw=aux?.sideWatch;
    if(sw?.day===day && sw.expiry===s.w0 && sw.made<=when && when-sw.made<=90) {
      for(const k of ['call','put']) if(valid(sw[k]?.strike)) focus.add(sw[k].strike+'|'+(k==='call'?'CE':'PE'));
    }
    matrix.swings=optionSwings(s,a,sw,focus);
    for(const key of focus) {
      const row=mark(s,a,key,now)?a.options[key]:null;
      if(key===strike+'|'+side) matrix.selected=key.replace('|',' ');
      matrix.rows.push([key.replace('|',' '),row?.[0],row?.[1],row?.[2]]);
    }
    return {items,matrix,source:a,futurePivots,futureSwings};
  }

  function levels(s, side, aux) {
    const date = s?.now;
    const now = typeof date === "string" && /^\d{4}-\d\d-\d\d \d\d:\d\d:[0-5]\d$/.test(date)
      ? clock(date.slice(11,16)) + Number(date.slice(-2)) : NaN;
    const close = clock(s?.fo_close);
    if (!(now >= OPEN && now < (Number.isFinite(close) ? close : 55800)) || !["CE","PE"].includes(side)
        || s?.blackout?.on !== false || s.health?.lag_s > 5) {
      pause();
      return {anchor:absent("Live market time or fresh data unavailable."),
        structure:{...absent("Live market time or fresh data unavailable."),remainingFor:7.5,remainingAgainst:7.5}};
    }
    const initial=s.pos?.strike ?? s.atm, first=extra(s,side,aux,initial);
    const base=s.mode==='live'?basket(s,side,first,now,aux?.brief):anchor(s,side,aux?.sideWatch,now,first.matrix?.swings);
    const extend=(r,k)=>{
      const more=k===initial ? first : extra(s,side,aux,k);
      return {...r,matrix:more.matrix,items:[...more.items,...r.items]};
    };
    const reading=extend(base,initial);
    // `slim` is asked for by a caller that drops the drill-down facts anyway.
    reading.forStrike=(k,display=true,slim=false)=>{
      const fitted=base.forStrike?.(k,slim)??base;
      return display ? extend(fitted,k) : fitted;
    };
    // A verified premium mark does not need the previous two sessions of AVWAP history.
    return {anchor:reading, structure:structure(s,side,now,first.source||first.pricesOnly,first,aux?.levelFrame)};
  }
  // Cross-market context reuses the retest algorithm on separate, bounded histories.
  // It must never mutate the primary S/R budget or increment a vote twice.
  const cross = new Map();
  levels.source=source;
  levels.cross=(s,id,t,px)=>{
    if(!valid(px)||!valid(t)||t>s.published_s||s.published_s-t>5)return null;
    const token='cross:'+id;
    // Cross desks always live in their own map. Avoid inserting and
    // deleting every cash chart in the main weekly-options map each second.
    const d=observe(s,Math.floor(t),px,token,null,cross);
    if(!d)return null;
    if(cross.size>=128 && !cross.has(token))cross.delete(cross.keys().next().value);
    if(cross.get(token)!==d)cross.set(token,d);
    const zone=z=>z?{level:z.z.p,count:z.count,strength:z.strength}:null;
    return {price:d.px,support:zone(d.sup),resistance:zone(d.res)};
  };
  levels.reset = ()=>{cross.clear();reset();};
  // An interruption is not a new session (docs 183 C-01). Every chart's next
  // sample takes the gap branch of observe(): open visits are cancelled,
  // rolling inputs restart, a defended level found clearly through is marked
  // broken unseen, and each dated, completed test stays on its level. The
  // day, weekly expiry and mode are part of every desk's key, so a change of
  // any of them still starts that chart afresh without a reset() call.
  // The AVWAP reading keeps no state in this module: each call reads the
  // current packet only, so there is nothing of it to keep or to drop here.
  levels.interrupt = pause;
  window.ApexLevels = levels;
})();
