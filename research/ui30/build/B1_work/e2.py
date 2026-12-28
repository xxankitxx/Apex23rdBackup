exec(open('e1.py',encoding='utf8').read().split("sub('insight-model.js'")[0])
sub('insight-levels.js',[
("    if (d && d.hard === hard && d.soft === soft && now < d.t && d.t - now <= 2) return d;","    if (repair() && d && d.hard === hard && d.soft === soft && now < d.t && d.t - now <= 2) return d;"),
("    if (s.fut_trade_age_s==null && valid(t)","    if (repair() && s.fut_trade_age_s==null && valid(t)"),
("""    const quoted=Number.isFinite(s.fut_age)&&s.fut_age>=0&&s.fut_age<=5, chart=desks.get('FUT');
    if(chart){""","""    const quoted=Number.isFinite(s.fut_age)&&s.fut_age>=0&&s.fut_age<=5, chart=repair()?desks.get('FUT'):null;
    if(chart){"""),
("Math.max(0,Math.floor(s.published_s)-Math.floor(s.fut_trade_stamp_s));","Math.max(repair()?0:-Infinity,Math.floor(s.published_s)-Math.floor(s.fut_trade_stamp_s));"),
("""      // Whether this look is an unobserved interval was settled above from
      // the quote: completed tests stay in every case (docs 183 E-02).
""","""      // A look without a fresh futures price is an unobserved interval for
      // that chart: its next sample restarts the rolling inputs and cannot
      // settle a visit opened before it. Completed tests stay (docs 183 E-02).
      // With the repair on, that was settled above from the quote.
      const idle=desks.get('FUT');
      if(idle && !repair())idle.hold=true;
"""),
("  function futureFresh(s) {","""  // Switch in insight-model.js. Off: every late print, early stamp or quiet spell restarts the futures watch, as before.
  const repair=()=>window.ApexSwitches?.LEVEL_HISTORY_REPAIR===true;
  function futureFresh(s) {"""),
("    const facts={badges:badges.slice(0,10).map(b=>({text:clip(b.text),tone:b.tone})),tables,record};\n    if(!quality){",
"""    // The map for the page: the price and the nearest level on each side. Solid = it has held, hollow = not tested yet.
    // A map only, never a signal (docs/194 part 9). `tested` counts every settled test, `held` those that held.
    const post=v=>v?{at:v.z.p,away:near(v.distance,2),tested:v.count>0,held:v.count,failed:v.failed+v.stalled}:null;
    const ruler=d?{price:d.px,above:post(d.up),below:post(d.down)}:null;
    if(ruler){
      const next=direction>0?ruler.above:ruler.below, way=direction>0?'up':'down', n=next?next.held+next.failed:0;
      ruler.line=next?'Room '+way+' '+Math.round(next.away)+' · '+(n?'tested '+n+', held '+next.held:'not tested yet'):
        'No level '+(direction>0?'above':'below')+' in view';
    }
    const facts={badges:badges.slice(0,10).map(b=>({text:clip(b.text),tone:b.tone})),tables,record,ruler};
    if(!quality){"""),
])
sub('insight-flows.js',[
("    if (prior && stamp === prior.echo) return;\n","    if (prior && stamp === prior.echo) return;                    // set only with the repair on\n"),
("    const pairs = new Map();\n    for (const row of s.chain) {","    if (prior && !repeatRule() && stamp - prior.stamp > 200) chains.length = 0;\n    const pairs = new Map();\n    for (const row of s.chain) {"),
("""    // chain that repeats to the unit is the same observation: it keeps its first stamp and grows old.
""","""    // chain that repeats to the unit is the same observation. Repair on: it keeps its first stamp and grows old.
    // Repair off: it scores as before, and `same` carries the true time of the figures so the page can say it.
    let same=null;
"""),
("""      if (!moved && legs>=20) { prior.echo=stamp; return; }
      if (stamp - prior.stamp > 200) chains.length = 0;
""","""      const again=!moved && legs>=20;
      if (repeatRule()) {
        if (again) { prior.echo=stamp; return; }
        if (stamp - prior.stamp > 200) chains.length = 0;
      } else if (again) same=prior.same??prior.stamp;
"""),
("chains.unshift({stamp, pairs,","chains.unshift({stamp, same, pairs,"),
("  function chain(s, t) {","""  // Switch in insight-model.js. The broker sometimes sends the same open interest again under a new time.
  const repeatRule=()=>window.ApexSwitches?.REPEATED_OI_POLL_REPAIR===true;
  function chain(s, t) {"""),
("      if(left || drop>0 && dv<.25*drop)","      if(left || window.ApexSwitches?.CANCELLED_QUEUE_RULE===true && drop>0 && dv<.25*drop)"),
("    if (elapsed>=180) return","    if (repeatRule() && elapsed>=180) return"),
("    const badges=[timing];\n","""    const badges=[timing];
    // The receipt is new, the figures are not: say their true age (docs/194 part 9). The points are not touched.
    const sameS=current.same==null?0:Math.round(s.published_s-current.same), figures=sameS||age;
    const since=n=>n<120?n+' s':Math.round(n/60)+' min';
    if(sameS) badges.unshift({text:'Broker repeated the same figures · they are '+since(sameS)+' old',tone:'need'});
    const oi={calls:dc,puts:dp,ageS:figures,sameS,confirmed:count.confirmed>0,
      line:(sameS?'Same figures for '+since(sameS):
        (!dc&&!dp?'No change in open interest':dp===dc?'Both sides moved alike':dc>0||dp>0?(dp>dc?'Puts':'Calls')+' added more':(dc<dp?'Calls':'Puts')+' closed more')+
        ' · '+since(figures)+' ago')+(count.confirmed||!dc&&!dp?'':' · unconfirmed')};
"""),
("`Across ${scope} over ${duration}s, call OI ${sign(dc,0)} and put OI ${sign(dp,0)}. ${receipt}.`,items),scope,overlap,levels,\n      facts:oiFacts(badges.slice(0,10),record,audit.table,audit.recon)};",
 "`Across ${scope} over ${duration}s, call OI ${sign(dc,0)} and put OI ${sign(dp,0)}. ${receipt}.`+\n        (sameS?' The broker has sent the same figures again: they are '+since(sameS)+' old.':''),items),scope,face:oi.line,overlap,levels,\n      facts:{...oiFacts(badges.slice(0,10),sameS?{...record,oi_same_s:sameS}:record,audit.table,audit.recon),oi}};"),
("    Object.assign(facts.record,{sell_value:+value.toFixed(2)","""    // A small tilt mark for the page. `split`: the two ways of reading the wings disagree, so no side is credited.
    const way=!agreed&&either?'split':Math.abs(value)<.5?'level':value>0?'for':'against';
    facts.tilt={way,line:{split:'Wings unclear · two methods disagree',level:'Wings level · no side',for:'Wings lean your way',against:'Wings lean against'}[way]};
    Object.assign(facts.record,{sell_value:+value.toFixed(2)"""),
])
