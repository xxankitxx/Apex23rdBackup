"""Makes the corrected copies from 10_work/orig by exact replacements, and the patches of lines. Nothing of the project is written.
s1 = a finished or open test is never settled or lost wrongly   s2 = s1 + the reading stays while quotes go on without a trade   s3 = s2 + a reload keeps finished tests
"""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import difflib,pathlib
W=pathlib.Path(__file__).parent
L='insight-levels.js'; M='insight-model.js'

# ------------------------------------------------------------------------------------------------ s1
S1=[
# 1 a late trade, however late, and a clock put right by a second
("""    // The feed keeps a price whose exchange stamp is up to two seconds older (feed_core.py px_ok).
    // Such a print is out of order, not a new session: ignore it and keep every dated test.
    if (repair() && d && d.hard === hard && d.soft === soft && now < d.t && d.t - now <= 2) return d;
    if (!d || d.hard !== hard || now < d.t) {
      d = {hard,soft,t:-1,serial:0,""",
"""    // With the repair on, only the clock of the publications can say that time went back (a replay begun again). A trade
    // stamped before the last one this chart took is out of order, however late, and also as the first one after a
    // reconnect: leave it out, keep every dated test. A clock put back by up to two seconds is no new session either.
    const late = repair() && d && d.hard === hard && now < d.t && s.published_s >= d.pub - 2;
    if (d) d.pub = s.published_s;
    if (late) return d;
    if (!d || d.hard !== hard || now < d.t) {
      d = {hard,soft,t:-1,pub:s.published_s,serial:0,"""),
# 2 what nobody saw is no failure
("""      // rolling input restarts. A level that held on one side and is now
      // clearly through on the other was broken while unobserved.
""",
"""      // rolling input restarts. A level that held on one side and is now
      // clearly through on the other was broken while unobserved. With the
      // repair on that is a mark of its own and never a failed test.
"""),
("""          z.fails.push({t:now, side:was, kind:'gap', speed:null});
          z.failures[was]++;
""",
"""          if (repair()) z.unseen = [...(z.unseen || []),{t:now, side:was}].slice(-12);
          else {
            z.fails.push({t:now, side:was, kind:'gap', speed:null});
            z.failures[was]++;
          }
"""),
("""      z.fails = z.fails.filter(r => now - r.t < HORIZON);
""",
"""      z.fails = z.fails.filter(r => now - r.t < HORIZON);
      if (z.unseen) z.unseen = z.unseen.filter(r => now - r.t < HORIZON);
"""),
# 3 a slow laptop clock
("""    // The exchange stamp runs up to two seconds ahead of this clock (engine: no trade age then).
    // The price has already arrived, so it is dated at the publication and is not a gap.
    if (repair() && s.fut_trade_age_s==null && valid(t) && t>s.published_s && t-s.published_s<=2) return fresh(s.fut_age);
""",
"""    // An exchange stamp up to five seconds ahead is this laptop's slow clock (engine: no trade age then; 24 Dec: 1.84 s).
    // The price has already arrived, so it is dated at the publication and is not a gap.
    if (repair() && s.fut_trade_age_s==null && valid(t) && t>s.published_s && t-s.published_s<=5) return fresh(s.fut_age);
"""),
# 4 the words of the table
("""    if(v.count)return 'demonstrated'+visit;
    const through=v.z.fails.findLast(f=>f.side===-v.side&&f.kind!=='timeout');
    if(through)return 'candidate · broke '+stamp(through.t)+visit;
""",
"""    const passed=side=>v.z.unseen?.findLast(f=>f.side===side)?.t ?? -1;
    if(v.count)return 'demonstrated'+(passed(v.side)>v.last?' · passed unseen '+stamp(passed(v.side)):'')+visit;
    const through=v.z.fails.findLast(f=>f.side===-v.side&&f.kind!=='timeout');
    if(passed(-v.side)>(through?.t ?? -1))return 'candidate · passed unseen '+stamp(passed(-v.side))+visit;
    if(through)return 'candidate · broke '+stamp(through.t)+visit;
"""),
# 5 what counts as a gap
("""    // No trade for a few seconds while quotes keep arriving hides no price: only silence is a gap.
    const quoted=Number.isFinite(s.fut_age)&&s.fut_age>=0&&s.fut_age<=5, chart=repair()?desks.get('FUT'):null;
    if(chart){
      if(!quoted||now-(chart.heard??now)>5||now<chart.heard)chart.hold=true;
      chart.heard=now;
    }
    if(valid(s.fut_ltp)&&futureFresh(s)) {
""",
"""    // With the repair on, a gap is time this chart cannot vouch for: over five seconds between two quotes it looked at, or
    // newer trades it could not use. Quotes that go on without a trade hide no price, nor does an older trade sent again.
    // A publication that catches the quote half written (no age) is covered by the quote before it. Another futures month
    // inherits nothing.
    const month=source?.future?.expiry, priced=valid(s.fut_ltp)&&futureFresh(s);
    if(repair() && month && (desks.get('FUT')?.month ?? month)!==month)desks.delete('FUT');
    const chart=repair()?desks.get('FUT'):null;
    const quote=Number.isFinite(s.fut_age)&&s.fut_age>=0 ? s.published_s-s.fut_age : chart?.quote;
    const known=!!chart && (priced || !(s.fut_trade_stamp_s>chart.stamp));
    if(known){
      if(!(quote-chart.quote<=5 && s.published_s-quote<=5))chart.hold=true;
      chart.quote=quote;
    }else if(chart)chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
    if(priced) {
"""),
("""        depth:current?source.context?.depth?.['NIFTY|FUT']:null});
      active.add('FUT');
""",
"""        depth:current?source.context?.depth?.['NIFTY|FUT']:null});
      d.quote=quote;d.stamp=Math.max(d.stamp ?? -Infinity,s.fut_trade_stamp_s ?? -Infinity);d.month=month||d.month;
      active.add('FUT');
"""),
# 6 the futures chart is never thrown out for room
("""    for(const [key,x] of desks) if(!active.has(key) && (now-x.t>HORIZON || desks.size>40))desks.delete(key);
""",
"""    for(const [key,x] of desks) if(!active.has(key) && ((repair()?Math.abs(now-x.t):now-x.t)>HORIZON ||
      desks.size>40 && !(repair() && key==='FUT')))desks.delete(key);
"""),
# 7 a wipe the model asks for with a reason
("""  levels.reset = ()=>{cross.clear();reset();};
""",
"""  // With the repair on, every chart knows its own day, weekly expiry and mode and sees a clock that went back. What the model
  // wipes for a reason (a fault flag, another account rule, a clock put right by a second) therefore only interrupts them.
  levels.reset = why=>{ if(why && repair())pause(); else {cross.clear();reset();} };
"""),
]
M1=[
("""      for (const source of [window.ApexLevels,window.ApexStocks,window.ApexFlows]) {
        try { source?.reset?.(); } catch { /* advisory only */ }
      }
""",
"""      for (const source of [window.ApexLevels,window.ApexStocks,window.ApexFlows]) {
        // The reason goes along: the level charts, which keep their own day, expiry and mode, need no wipe for some of them.
        try { source?.reset?.(why||'scope'); } catch { /* advisory only */ }
      }
"""),
]
# ------------------------------------------------------------------------------------------------ s2
S2=[
("""    }else if(chart)chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
    if(priced) {
""",
"""    }else if(chart)chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
    // Quotes go on and there is no newer trade than the one this chart took: its reading stands until the next one.
    const still=known && !priced && valid(s.fut_trade_stamp_s) && !chart.hold &&
      chart.hard===hardOf(s) && chart.soft===softOf(s);
    if(priced||still) {
"""),
("""      d=observe(s,now-lag,s.fut_ltp,'FUT',{heard:""","""      d=still?chart:observe(s,now-lag,s.fut_ltp,'FUT',{heard:"""),
("""    const hard=[s.now.slice(0,10),s.w0,s.mode].join('/');
    const soft=[s.reconnects,s.blackout?.gaps_today].join('/');
""","""    const hard=hardOf(s), soft=softOf(s);
"""),
("""  function observe(s, now, px, id='FUT', ctx=null) {
""","""  const hardOf=s=>[s.now.slice(0,10),s.w0,s.mode].join('/'), softOf=s=>[s.reconnects,s.blackout?.gaps_today].join('/');
  function observe(s, now, px, id='FUT', ctx=null) {
"""),
("""      if(d.gapAt!==null&&d.t-d.gapAt<=300)
""","""      if(still)badges.push({text:'No futures trade for '+lag+' s · quotes still arriving',tone:'quiet'});
      if(d.gapAt!==null&&d.t-d.gapAt<=300)
"""),
]
# ------------------------------------------------------------------------------------------------ s3
S3=[
("""  const hardOf=s=>""",
"""  // With the repair on, finished tests outlive a reload of this tab: same day, weekly expiry and mode, inside the horizon.
  // The chart comes back on hold, so its first price is treated as after a gap: open visits undecided, rolling inputs new.
  // Where there is no storage (the observer) nothing is kept.
  const SHELF='apex.levels.v1';
  let shelf=null, dirty=false;
  function recall(s,id) {
    if(!shelf) {
      shelf=new Map();
      try { for(const [key,x] of JSON.parse(window.sessionStorage.getItem(SHELF)) || [])shelf.set(key,x); } catch { /* nothing kept */ }
    }
    const x=shelf.get(id);
    shelf.delete(id);
    if(!x || x.hard!==hardOf(s) || !(s.published_s>=x.pub-2 && s.published_s-x.pub<HORIZON) || !Array.isArray(x.zones))return;
    const d={...x,hold:true,bars:[],diff:[],pair:null,hist:[],gaps:0,since:x.t,gapAt:null,vol:new Map(),volS:0,ttq:null,
      book:new Map(),ladder:[],up:null,down:null,speed:null,sup:null,res:null,inputs:{},
      zones:x.zones.map(z=>({...z,arm:0,touch:null,speed:null,src:new Map(),reactions:z.reactions.map(r=>({...r,open:false}))}))};
    desks.set(id,d);
    return d;
  }
  function shelve(s) {
    dirty=false;
    const rows=[];
    for(const [id,{hard,soft,t,serial,month,px,w,zones}] of desks) {
      const kept=zones.filter(z=>z.reactions.length||z.fails.length).map(({arm,touch,speed,src,...z})=>z);
      if(kept.length)rows.push([id,{hard,soft,t,serial,month,px,w,pub:s.published_s,zones:kept}]);
    }
    try { window.sessionStorage.setItem(SHELF,JSON.stringify(rows)); } catch { /* memory only */ }
  }
  const hardOf=s=>"""),
("""    let d=desks.get(id);
""","""    let d=desks.get(id) || (repair() ? recall(s,id) : undefined);
"""),
("""    if(repair() && month && (desks.get('FUT')?.month ?? month)!==month)desks.delete('FUT');
""","""    if(repair() && !desks.has('FUT'))recall(s,'FUT');
    if(repair() && month && (desks.get('FUT')?.month ?? month)!==month)desks.delete('FUT');
"""),
("""          if (repair()) z.unseen = [...(z.unseen || []),{t:now, side:was}].slice(-12);
""","""          if (repair()) { z.unseen = [...(z.unseen || []),{t:now, side:was}].slice(-12); dirty=true; }
"""),
("""      if (z.reactions.length > 12) z.reactions.shift();
""","""      if (z.reactions.length > 12) z.reactions.shift();
      dirty=true;
"""),
("""      if (z.fails.length > 12) z.fails.shift();
""","""      if (z.fails.length > 12) z.fails.shift();
      dirty=true;
"""),
("""    // A zone may change sides or be recreated after a gap. Expose identity
""","""    if(dirty && repair())shelve(s);
    // A zone may change sides or be recreated after a gap. Expose identity
"""),
]
def swap(text,pairs,name):
    for old,new in pairs:
        n=text.count(old)
        if n!=1: raise SystemExit(f'{name}: found {n} times, not once:\n{old[:160]}')
        text=text.replace(old,new)
    return text
def diff(a,b,name):
    return ''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),'a/apex/static/'+name,'b/apex/static/'+name,n=3))
read=lambda p:p.read_bytes().decode('utf-8')
o={n:read(W/'orig'/n) for n in (L,M)}
assert '\r' not in o[L] and '\r' not in o[M]
s1={L:swap(o[L],S1,'s1 '+L),M:swap(o[M],M1,'s1 '+M)}
s2={L:swap(s1[L],S2,'s2 '+L),M:s1[M]}
s3={L:swap(s2[L],S3,'s3 '+L),M:s2[M]}
for name,x in (('s1',s1),('s2',s2),('s3',s3)):
    (W/'fix'/name).mkdir(parents=True,exist_ok=True)
    for n,t in x.items(): (W/'fix'/name/n).write_bytes(t.encode('utf-8'))
for name,a,b in (('1_tests_right.patch',o,s1),('2_reading_stays.patch',s1,s2),('3_reload_keeps_tests.patch',s2,s3)):
    p=''.join(diff(a[n],b[n],n) for n in (L,M) if a[n]!=b[n])
    (W/name).write_bytes(p.encode('utf-8'))
    print(name,'lines added',sum(l.startswith('+') and not l.startswith('+++') for l in p.splitlines()),'removed',sum(l.startswith('-') and not l.startswith('---') for l in p.splitlines()))
