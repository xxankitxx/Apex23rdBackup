"""The same record as doc195_13.patch, for files that already hold part 10's first patch (10_work/1_tests_right.patch).
Exact replacements, each must be found once, so it stops with a message if that patch has changed.
   py -3.13 -B edit10.py FOLDER          (FOLDER holds apex/session_evidence.cjs and apex/static/insight-levels.js, insight-model.js)"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1]
done = {}
def edit(name, pairs): done[name] = pairs
src = open(os.path.join(HERE, "edit.py"), encoding="utf-8").read()
exec(src[src.index('edit("apex/static/insight-model.js"'):src.index('for f in ("flows"')])          # the pairs of the first version
model, levels = done["apex/static/insight-model.js"], done["apex/static/insight-levels.js"]
def swap(pairs, starts, old, new):
    hit = [i for i, (a, _) in enumerate(pairs) if a.startswith(starts)]
    assert len(hit) == 1, (starts, len(hit)); pairs[hit[0]] = (old, new)
swap(model, "        try { source?.reset?.(); }",
     "(soft ? source?.interrupt : source?.reset)?.call(source);", "(soft ? source?.interrupt : source?.reset)?.call(source,why);")
swap(levels, "    if (repair() && d && d.hard === hard", """    if (late) return d;
    if (!d || d.hard !== hard || now < d.t) {
""", """    if (late) {
      if (levels.heard) tell(id,'kept',{why:'late print',by:d.t-now},s,ctx);
      return d;
    }
    if (!d || d.hard !== hard || now < d.t) {
      if (levels.heard) {
        // With the repair on only a publication clock that went back comes this far.
        const was=!d ? gone.get(id) : {...(d.hard===hard ? {why:repair()?'clock':'late print',by:d.t-now} :
          {why:['day','expiry','mode'].find((_,i)=>d.hard.split('/')[i]!==hard.split('/')[i])}),...state(d)};
        gone.delete(id);
        tell(id,was?'erased':'started',was??{why:'started'},s,ctx);
      }
""")
swap(levels, "      // clearly through on the other was broken while unobserved.", """      // repair on that is a mark of its own and never a failed test.
""", """      // repair on that is a mark of its own and never a failed test.
      const was=levels.heard ? {...(d.hold || (d.soft!==soft ? {why:'stream'} : {why:'no trade'})),silent:now-d.t,
        ...state(d),undecided:0,unseen:0} : null;
""")
swap(levels, "      for (const z of d.zones) {", """        const was=z.arm || Math.sign((d.px ?? px) - z.p);
        if (was && (px - z.p) * was <= -2 * z.w && z.reactions.some(r => r.side === was)) {
          if (repair()) z.unseen = [...(z.unseen || []),{t:now, side:was}].slice(-12);
          else {
            z.fails.push({t:now, side:was, kind:'gap', speed:null});
            z.failures[was]++;
          }
        }
        z.arm=0; z.touch=null; z.speed=null;
        for (const r of z.reactions) r.open=false;
      }
""", """        const from=z.arm || Math.sign((d.px ?? px) - z.p);
        if (from && (px - z.p) * from <= -2 * z.w && z.reactions.some(r => r.side === from)) {
          if (repair()) z.unseen = [...(z.unseen || []),{t:now, side:from}].slice(-12);
          else {
            z.fails.push({t:now, side:from, kind:'gap', speed:null});
            z.failures[from]++;
          }
          if (was) was.unseen++;
        }
        if (was && z.touch !== null) was.undecided++;
        z.arm=0; z.touch=null; z.speed=null;
        for (const r of z.reactions) r.open=false;
      }
      if (was) tell(id,'restarted',was,s,ctx);
""")
swap(levels, "      if(!quoted||now-(chart.heard??now)>5", """      if(!(quote-chart.quote<=5 && s.published_s-quote<=5))chart.hold=true;
      chart.quote=quote;
    }else if(chart)chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
""", """      if(!(quote-chart.quote<=5 && s.published_s-quote<=5))
        chart.hold=chart.hold||chart.blind||unquoted(s)||{why:'not looked at'};
      chart.quote=quote;chart.blind=null;
    }else if(chart){chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);chart.blind=chart.blind||unread(s);}   // blind since that trade was made
""")
levels.append(("(desks.get('FUT')?.month ?? month)!==month)desks.delete('FUT');",
               "(desks.get('FUT')?.month ?? month)!==month){forget('FUT',desks.get('FUT'),'expiry');desks.delete('FUT');}"))
swap(levels, "      d=observe(s,now-lag,s.fut_ltp", "      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:!!chart,lines:",
     "      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:!!chart,trade:s.fut_trade_stamp_s,quote,lines:")
swap(levels, "    for(const [key,x] of desks) if(!active.has(key)", "      desks.size>40 && !(repair() && key==='FUT')))desks.delete(key);",
     "      desks.size>40 && !(repair() && key==='FUT'))){forget(key,x,'out of view');desks.delete(key);}")
out = {}
for name, pairs in done.items():
    text = open(os.path.join(ROOT, name), encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in text else "\n"
    for old, new in pairs:
        old, new = old.replace("\n", nl), new.replace("\n", nl)
        if text.count(old) != 1: sys.exit(f"{name}: found {text.count(old)} times, nothing written: {old[:110]!r}")
        text = text.replace(old, new)
    out[name] = text
for name, text in out.items():
    open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="").write(text); print(name, len(text.encode()))
