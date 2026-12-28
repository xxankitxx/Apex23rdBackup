"""Makes after/ from before/: exact replacements, each must be found once. py -3.13 -B edit.py"""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
def edit(name, pairs):
    src = open(os.path.join(HERE, "before", name), encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in src else "\n"
    for old, new in pairs:
        old, new = old.replace("\n", nl), new.replace("\n", nl)
        assert src.count(old) == 1, (name, src.count(old), old[:90])
        src = src.replace(old, new)
    open(os.path.join(HERE, "after", name), "w", encoding="utf-8", newline="").write(src)
    print(name, len(src.encode()), "CRLF" if nl == "\r\n" else "LF")

edit("apex/static/insight-model.js", [
("        try { source?.reset?.(); } catch { /* advisory only */ }",
 "        try { source?.reset?.(why); } catch { /* advisory only */ }"),
("        try { (source?.interrupt ?? source?.reset)?.call(source); } catch { /* advisory only */ }",
 "        try { (source?.interrupt ?? source?.reset)?.call(source,why); } catch { /* advisory only */ }"),
])

edit("apex/static/insight-levels.js", [
("""  const desks=new Map();
  function reset() { desks.clear(); }
""",
"""  const desks=new Map();
  function reset() { desks.clear(); }
  // docs/195 step 1. Each time a chart loses its history or starts again, `levels.heard` is told why, when somebody
  // listens: the observer's record (session_evidence.cjs). On the page nobody does and nothing is kept.
  // It is told after the fact and answers nothing, so no reading can depend on it.
  const gone=new Map();
  const state=d=>({watched:d.t-d.since,tested:d.zones.filter(z=>z.reactions.length||z.fails.length).length,old:d.seen??null});
  const tell=(chart,kind,x,s,ctx)=>{
    try{levels.heard({chart,kind,...x,new:[s.published_s,ctx?.trade??null,ctx?.quote??null]});}catch{ /* a record only */ }
  };
  const forget=(id,d,why)=>{
    if(!levels.heard||id.startsWith('cross:'))return;
    gone.set(id,{why,...state(d)});
    while(gone.size>64)gone.delete(gone.keys().next().value);
  };
"""),
("  function pause() { for(const d of [...desks.values(),...cross.values()]) d.hold=true; }",
 "  function pause(why='paused') { for(const d of [...desks.values(),...cross.values()]) d.hold=d.hold||{why}; }"),
("    if (repair() && d && d.hard === hard && d.soft === soft && now < d.t && d.t - now <= 2) return d;\n    if (!d || d.hard !== hard || now < d.t) {\n",
"""    if (repair() && d && d.hard === hard && d.soft === soft && now < d.t && d.t - now <= 2) {
      if (levels.heard) tell(id,'kept',{why:'late print',by:d.t-now},s,ctx);
      return d;
    }
    if (!d || d.hard !== hard || now < d.t) {
      if (levels.heard) {
        const was=!d ? gone.get(id) : {...(d.hard===hard ? {why:'late print',by:d.t-now} :
          {why:['day','expiry','mode'].find((_,i)=>d.hard.split('/')[i]!==hard.split('/')[i])}),...state(d)};
        gone.delete(id);
        tell(id,was?'erased':'started',was??{why:'started'},s,ctx);
      }
"""),
("""      // clearly through on the other was broken while unobserved.
""",
"""      // clearly through on the other was broken while unobserved.
      const was=levels.heard ? {...(d.hold || (d.soft!==soft ? {why:'stream'} : {why:'no trade'})),silent:now-d.t,
        ...state(d),undecided:0,unseen:0} : null;
"""),
("""      for (const z of d.zones) {
        const was=z.arm || Math.sign((d.px ?? px) - z.p);
        if (was && (px - z.p) * was <= -2 * z.w && z.reactions.some(r => r.side === was)) {
          z.fails.push({t:now, side:was, kind:'gap', speed:null});
          z.failures[was]++;
        }
        z.arm=0; z.touch=null; z.speed=null;
        for (const r of z.reactions) r.open=false;
      }
""",
"""      for (const z of d.zones) {
        const from=z.arm || Math.sign((d.px ?? px) - z.p);
        if (from && (px - z.p) * from <= -2 * z.w && z.reactions.some(r => r.side === from)) {
          z.fails.push({t:now, side:from, kind:'gap', speed:null});
          z.failures[from]++;
          if (was) was.unseen++;
        }
        if (was && z.touch !== null) was.undecided++;
        z.arm=0; z.touch=null; z.speed=null;
        for (const r of z.reactions) r.open=false;
      }
      if (was) tell(id,'restarted',was,s,ctx);
"""),
("""    if (now === d.t) return d;
    d.t = now;
""",
"""    if (now === d.t) return d;
    d.t = now;
    if (levels.heard) d.seen=[s.published_s,ctx?.trade??null,ctx?.quote??null];
"""),
("""  const stamp=t=>Number.isFinite(t)?[Math.floor(t/3600)""",
"""  // Null while the futures quote is fresh. The engine publishes no age at all when a quote lands while it is reading its table:
  // that quote is the newest there is, so it is never called silence.
  const unquoted=s=>!Number.isFinite(s.fut_age)||s.fut_age<0?{why:'no quote age'}:s.fut_age>5?{why:'quote silent',by:s.fut_age}:null;
  // Which part of futureFresh failed, in words, with its seconds. Asked only when it has failed.
  function unread(s) {
    const t=s.fut_trade_stamp_s, p=s.published_s, age=s.fut_trade_age_s ?? (valid(t)?p-t:null);
    if (!valid(s.fut_ltp)) return {why:'no price'};
    const quote=unquoted(s);
    if (quote) return quote;
    if (valid(t) && t>p) return {why:'stamp ahead',by:t-p};
    return age>5 ? {why:'no trade',by:age} : {why:'no trade time'};
  }
  const stamp=t=>Number.isFinite(t)?[Math.floor(t/3600)"""),
("      if(!quoted||now-(chart.heard??now)>5||now<chart.heard)chart.hold=true;\n",
 "      if(!quoted||now-(chart.heard??now)>5||now<chart.heard)\n        chart.hold=chart.hold||unquoted(s)||{why:'not looked at'};\n"),
("      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:!!chart,lines:",
 "      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:!!chart,trade:s.fut_trade_stamp_s,quote:s.published_s-s.fut_age,lines:"),
("""      const idle=desks.get('FUT');
      if(idle && !repair())idle.hold=true;
""",
"""      const idle=desks.get('FUT'), why=unread(s);
      if(idle && !repair())idle.hold=idle.hold||why;
      if(levels.heard)tell('FUT','unread',why,s);
"""),
("        const a=observe(s,now-Math.floor(s.published_s)+Math.floor(source.marks[key][1]),px,key);",
 "        const a=observe(s,now-Math.floor(s.published_s)+Math.floor(source.marks[key][1]),px,key,{trade:source.marks[key][1]});"),
("    for(const [key,x] of desks) if(!active.has(key) && (now-x.t>HORIZON || desks.size>40))desks.delete(key);",
 "    for(const [key,x] of desks) if(!active.has(key) && (now-x.t>HORIZON || desks.size>40)){forget(key,x,'out of view');desks.delete(key);}"),
("""        || s?.blackout?.on !== false || s.health?.lag_s > 5) {
      pause();
""",
"""        || s?.blackout?.on !== false || s.health?.lag_s > 5) {
      pause('market shut or data late');
"""),
("  levels.reset = ()=>{cross.clear();reset();};",
 "  levels.reset = (why='reset')=>{for(const [id,d] of desks)forget(id,d,why);cross.clear();reset();};"),
])

edit("apex/session_evidence.cjs", [
("  const record=recorder(win,()=>panelWhy);\n",
 "  const record=recorder(win,()=>panelWhy);\n  if(win.ApexLevels)win.ApexLevels.heard=record.heard;\n"),
("""//  per trade    `vectors` one write-once record per stage, each in the row where it became known:
""",
"""//  on a loss    `resets`  one short entry each time a price chart lost its history or began again (insight-levels.js):
//               chart, why, by how many seconds, erased | restarted | started, seconds it had been watched, tested
//               levels lost or kept, visits left undecided, levels found broken unseen, and the old and the new
//               [publication, last trade, last quote]. The first 20 a minute of the futures and the held premium, 4 of the rest
//  each minute  `resetSums` ALL of them by reason, with the publications that had no usable futures price by cause,
//               in the first row after the minute. all = listed + left out. Nothing happened = nothing written
//  per trade    `vectors` one write-once record per stage, each in the row where it became known:
"""),
("""  let frames=[],held=null,waiting=[],queue=[],done=new Set(),lastAt=null,stream='',counts='',broke=null,shown='',shownAt=0;
  function reset(){frames=[];""",
"""  let frames=[],held=null,waiting=[],queue=[],done=new Set(),lastAt=null,stream='',counts='',broke=null,shown='',shownAt=0;
  // docs/195 step 1. Entries a minute: futures and held premium, the same when a tested level was lost, other premiums.
  const LIST=20,MOST=30,OTHERS=4,WAIT=200,MINUTES=60;
  const WORDS={started:'recorder started',session:'new session',day:'new session',expiry:'expiry changed',mode:'mode changed',
    clock:'clock went back',stream:'reconnect',gap:'no publication'};
  let news=[],resets=[],sums=[],minute=null,few=0,sentResets=0,sentSums=0;   // few: other premiums listed this minute
  // Called by insight-levels.js in the middle of a calculation: it only notes, charts() below reads it afterwards.
  const heard=x=>{if(news.length<1000)news.push(x);};
  function charts(s){
    const m=s.now.slice(11,16),mine=s.pos?s.pos.strike+'|'+s.pos.rr:null,one=(o,k)=>{o[k]=(o[k]||0)+1;};
    if(minute?.minute!==m){
      if(minute&&(minute.all||minute.keptLate||minute.noFuture)){sums.push(minute);while(sums.length>MINUTES)sums.shift();}
      minute={minute:m,publications:0,all:0,listed:0,lost:0};few=0;
    }
    minute.publications++;
    let unread=false,late=false;
    for(const x of news.splice(0)){
      // Flat, both sides are read from one publication: these two are told twice and counted once.
      if(x.kind==='unread'){if(!unread)one(minute.noFuture??={},x.why);unread=true;continue;}
      if(x.kind==='kept'){if(x.chart==='FUT'&&!late){minute.keptLate=(minute.keptLate||0)+1;late=true;}continue;}
      const main=x.chart==='FUT'||x.chart===mine,wide=x.chart.startsWith('cross:'),start=x.kind==='started';
      if(start&&!main)continue;
      const why=start&&x.chart!=='FUT'?'first seen':WORDS[x.why]??x.why,lost=x.kind==='erased'?x.tested:0;
      if(!start){
        minute.all++;if(main)minute.lost+=lost;
        one(minute[x.chart==='FUT'?'FUT':main?'held':wide?'market':'options']??={},why);
      }
      if(wide||!start&&(main?minute.listed-few>=(lost?MOST:LIST):few>=OTHERS))continue;
      if(!start){minute.listed++;if(!main)few++;}
      const e={chart:x.chart,why,kind:x.kind},by=x.by??(x.why==='no trade'?x.silent:null);
      if(ok(by))e.by=near(by,1);
      if((x.why==='paused'||x.why==='gap'||x.why==='stream')&&broke?.cause)e.cause=broke.cause;
      if(!start)Object.assign(e,{watched:x.watched,lost},lost===x.tested?{}:{kept:x.tested},x.undecided&&{undecided:x.undecided},x.unseen&&{unseen:x.unseen});
      if(x.old)e.old=x.old.map(v=>near(v,2));
      e.new=x.new.map(v=>near(v,2));
      resets.push(e);while(resets.length>WAIT)resets.shift();
    }
  }
  function reset(){news=[];resets=[];sums=[];minute=null;frames=[];"""),
("""    const first=lastAt===null;
    stream=key;lastAt=t;
""",
"""    const first=lastAt===null;
    stream=key;lastAt=t;
    charts(s);
"""),
("""    if(queue.length)out.vectors=queue.slice();
    sent=queue.length;
""",
"""    if(queue.length)out.vectors=queue.slice();
    sent=queue.length;
    if(resets.length)out.resets=resets.slice();
    if(sums.length)out.resetSums=sums.slice();
    sentResets=resets.length;sentSums=sums.length;
"""),
("  function written(){if(pending)[shown,shownAt]=pending;pending=null;queue.splice(0,sent);sent=0;}\n  return {note,row,written,reset,owed:()=>queue.length>0};",
 "  function written(){if(pending)[shown,shownAt]=pending;pending=null;queue.splice(0,sent);resets.splice(0,sentResets);sums.splice(0,sentSums);sent=sentResets=sentSums=0;}\n  return {note,row,written,reset,heard,owed:()=>queue.length>0};"),
])
for f in ("flows", "stocks", "research"):
    shutil.copy2(os.path.join(HERE, f"before/apex/static/insight-{f}.js"), os.path.join(HERE, f"after/apex/static/insight-{f}.js"))
