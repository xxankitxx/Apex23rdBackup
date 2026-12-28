# Builds the two patches from exact copies of the present files (before/). Every replacement must match exactly once.
import subprocess,pathlib
B=pathlib.Path('before'); A=pathlib.Path('after')
def edit(name,pairs):
    s=(B/name).read_bytes().decode('utf-8'); nl='\r\n' if '\r\n' in s else '\n'
    for old,new in pairs:
        old=old.replace('\n',nl); new=new.replace('\n',nl)
        assert s.count(old)==1,(name,s.count(old),old[:70]); s=s.replace(old,new)
    (A/name).write_bytes(s.encode('utf-8'))
edit('dashboard_evidence.py',[
("""def _number(x):
""","""# The engine reads its clock first and copies the feed table a moment later. A quote that lands in between is stamped up to a
# few thousandths of a second after `now`: it is the newest quote there is, not a missing one.
MID_STEP_S = .25


def _number(x):
"""),
("""        if dt < -1e-6:
""","""        if dt < -MID_STEP_S:
"""),
("""    state.update(fut_age=fut_age if fid is not None and fut_age is not None and isfinite(fut_age) and fut_age >= 0 else None,
""","""    state.update(fut_age=max(0., fut_age) if fid is not None and fut_age is not None and isfinite(fut_age) and fut_age >= -MID_STEP_S else None,
"""),
])
edit('insight-levels.js',[
("""  function reset() { desks.clear(); }
""","""  // Every restart of the futures chart is counted by its first cause, for the day's record. Nothing on the page reads it.
  // late = a trade stamped earlier than the last · quiet = no trade for 5 s · ahead = trade stamp ahead of the clock · quote = no quote
  // age · paused / gap / stream = the model's interrupt() · day / reset = a new day, contract or mode. lost = seconds of watch.
  const cuts={}; let lastCut=null;
  function cut(d,why,now,s) {
    cuts[why]=(cuts[why]||0)+1;
    lastCut={why,at:s?.published_s??null,stamp:s?.fut_trade_stamp_s??null,quote_age:s?.fut_age??null,from:d.t,to:now,lost:d.t-d.since};
  }
  function reset() { const d=desks.get('FUT'); if(d)cut(d,'reset',d.t); desks.clear(); }
"""),
("""  function pause() { for(const d of [...desks.values(),...cross.values()]) d.hold=true; }
""","""  function pause(why) { for(const d of [...desks.values(),...cross.values()]) { d.hold=true; d.why??=why||'interrupted'; } }
"""),
("""    if (!d || d.hard !== hard || now < d.t) {
      d = {hard,soft""","""    if (!d || d.hard !== hard || now < d.t) {
      if (d && id==='FUT') cut(d,d.hard!==hard?'day':'late',now,s);
      d = {hard,soft"""),
("""      d.soft=soft; d.hold=false; d.gaps++; d.since=now; d.gapAt=now;
""","""      if (id==='FUT') cut(d,d.hold&&d.why||(d.soft!==soft?'stream':'quiet'),now,s);
      d.soft=soft; d.hold=false; d.why=null; d.gaps++; d.since=now; d.gapAt=now;
"""),
("""      if(!quoted||now-(chart.heard??now)>5||now<chart.heard)chart.hold=true;
""","""      if(!quoted||now-(chart.heard??now)>5||now<chart.heard){chart.hold=true;chart.why??='quote';}
"""),
("""      if(idle && !repair())idle.hold=true;
""","""      if(idle && !repair()){idle.hold=true;idle.why??=!quoted?'quote':s.fut_trade_age_s==null?'ahead':'quiet';}
"""),
("""  levels.interrupt = pause;
""","""  levels.interrupt = pause;
  levels.restarts = ()=>({...cuts,last:lastCut});
"""),
])
edit('insight-model.js',[
("""        try { (source?.interrupt ?? source?.reset)?.call(source); } catch { /* advisory only */ }
""","""        try { (source?.interrupt ?? source?.reset)?.call(source,why); } catch { /* advisory only */ }
"""),
])
edit('session_evidence.cjs',[("""        recovery:calc.recovery?.(),stages:""","""        recovery:calc.recovery?.(),restarts:win.ApexLevels?.restarts?.(),stages:""")])
def diff(names,out):
    t=''
    for n,p in names:
        r=subprocess.run(['diff','-u','--label','a/'+p,'--label','b/'+p,str(B/n),str(A/n)],capture_output=True); t+=r.stdout.decode('utf-8')
    pathlib.Path(out).write_bytes(t.encode('utf-8')); print(out,len(t),'bytes, lines added',sum(l.startswith('+') and not l.startswith('+++') for l in t.splitlines()),'removed',sum(l.startswith('-') and not l.startswith('---') for l in t.splitlines()))
diff([('dashboard_evidence.py','apex/engine/dashboard_evidence.py')],'A_mid_step_quote.patch')
diff([('insight-levels.js','apex/static/insight-levels.js'),('insight-model.js','apex/static/insight-model.js'),('session_evidence.cjs','apex/session_evidence.cjs')],'B_restart_record.patch')
