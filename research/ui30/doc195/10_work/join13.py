# Joins my three patches with part 13's record of every restart (doc195_13.patch): same lines, both kept. Writes on13/s1..s3 and after13_N_*.patch,
# which go on AFTER doc195_13.patch in place of 1_, 2_ and 3_. Part 13's blind_ahead.patch is then not needed: patch 1 covers it.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import re,subprocess,difflib,pathlib
H=pathlib.Path(__file__).resolve().parent; FILES=('insight-levels.js','insight-model.js')
rd=lambda p:open(p,encoding='utf-8',newline='').read()
def wr(p,s): p.parent.mkdir(parents=True,exist_ok=True); open(p,'w',encoding='utf-8',newline='').write(s)
def merge(ours,base,theirs):
    r=subprocess.run(['git','merge-file','-p','-L','13','-L','base','-L','mine',str(ours),str(base),str(theirs)],capture_output=True)
    return r.returncode,r.stdout.decode('utf-8')
# the five places where both patches change the same lines, in order, with both changes in them
L=["""    // With the repair on, only the clock of the publications can say that time went back (a replay begun again). A trade
    // stamped before the last one this chart took is out of order, however late, and also as the first one after a
    // reconnect: leave it out, keep every dated test. A clock put back by up to two seconds is no new session either.
    const late = repair() && d && d.hard === hard && now < d.t && s.published_s >= d.pub - 2;
    if (d) d.pub = s.published_s;
    if (late) {
      if (levels.heard) tell(id,'kept',{why:'late print',by:d.t-now},s,ctx);
      return d;
    }
    if (!d || d.hard !== hard || now < d.t) {
      if (levels.heard) {
        const was=!d ? gone.get(id) : {...(d.hard===hard ? {why:repair()?'clock back':'late print',by:d.t-now} :
          {why:['day','expiry','mode'].find((_,i)=>d.hard.split('/')[i]!==hard.split('/')[i])}),...state(d)};
        gone.delete(id);
        tell(id,was?'erased':'started',was??{why:'started'},s,ctx);
      }
      d = {hard,soft,t:-1,pub:s.published_s,serial:0,zones:[],bars:[],diff:[],pair:null,hist:[],gaps:0,since:now,gapAt:null,
""","""      // clearly through on the other was broken while unobserved. With the
      // repair on that is a mark of its own and never a failed test.
      const was=levels.heard ? {...(d.hold || (d.soft!==soft ? {why:'stream'} : {why:'no trade'})),silent:now-d.t,
        ...state(d),undecided:0,unseen:0} : null;
      d.soft=soft; d.hold=false; d.gaps++; d.since=now; d.gapAt=now;
      d.bars=[]; d.hist=[]; d.diff=[]; d.pair=null; d.ttq=null; d.book.clear(); d.bookAt=null; d.speed=null;
      for (const z of d.zones) {
        const from=z.arm || Math.sign((d.px ?? px) - z.p);
        if (from && (px - z.p) * from <= -2 * z.w && z.reactions.some(r => r.side === from)) {
          if (repair()) z.unseen = [...(z.unseen || []),{t:now, side:from}].slice(-12);
          else {
            z.fails.push({t:now, side:from, kind:'gap', speed:null});
            z.failures[from]++;
          }
          if (was) was.unseen++;
""","""    // With the repair on, a gap is time this chart cannot vouch for: over five seconds between two quotes it looked at, or
    // newer trades it could not use. Quotes that go on without a trade hide no price, nor does an older trade sent again.
    // A publication that catches the quote half written (no age) is covered by the quote before it. Another futures month
    // inherits nothing.
    const month=source?.future?.expiry, priced=valid(s.fut_ltp)&&futureFresh(s);
    if(repair() && month && (desks.get('FUT')?.month ?? month)!==month){forget('FUT',desks.get('FUT'),'futures month');desks.delete('FUT');}
    const chart=repair()?desks.get('FUT'):null;
    const quote=Number.isFinite(s.fut_age)&&s.fut_age>=0 ? s.published_s-s.fut_age : chart?.quote;
    const known=!!chart && (priced || !(s.fut_trade_stamp_s>chart.stamp));
    if(known){
      if(!(quote-chart.quote<=5 && s.published_s-quote<=5))chart.hold=chart.hold||chart.missed||unquoted(s)||{why:'not looked at'};
      chart.quote=quote;chart.missed=null;
    }else if(chart){
      chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
      chart.missed??=unread(s);
    }
    if(priced) {
""","""    for(const [key,x] of desks) if(!active.has(key) && ((repair()?Math.abs(now-x.t):now-x.t)>HORIZON ||
      desks.size>40 && !(repair() && key==='FUT'))){forget(key,x,'out of view');desks.delete(key);}
""","""  // With the repair on, every chart knows its own day, weekly expiry and mode and sees a clock that went back. What the model
  // wipes for a reason (a fault flag, another account rule, a clock put right by a second) therefore only interrupts them.
  levels.reset = why=>{
    if(why && repair())return pause(why);
    for(const [id,d] of desks)forget(id,d,why||'reset');
    cross.clear();reset();
  };
"""]
PAUSE="  function pause(why='paused') { for(const d of [...desks.values(),...cross.values()]) d.hold=d.hold||{why}; }\n"
def swap(x,y,must=1):                                  # keep my side of the clash, with part 13's words put back in it
    def f(clash):
        mine=clash.split('=======\n',1)[1].rsplit('>>>>>>> mine',1)[0]
        assert mine.count(x)==must,(mine.count(x),x[:80]); return mine.replace(x,y)
    return f
OLDPAUSE="  function pause() { for(const d of [...desks.values(),...cross.values()]) d.hold=true; }\n"
BLIND=("""      if(!(quote-chart.quote<=5 && s.published_s-quote<=5))chart.hold=true;
      chart.quote=quote;
    }else if(chart)chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
""","""      if(!(quote-chart.quote<=5 && s.published_s-quote<=5))chart.hold=chart.hold||chart.missed||unquoted(s)||{why:'not looked at'};
      chart.quote=quote;chart.missed=null;
    }else if(chart){
      chart.quote=Math.min(chart.quote,s.fut_trade_stamp_s);   // blind since that trade was made
      chart.missed??=unread(s);
    }
""")
HEARD=("'FUT',{heard:!!chart,lines:","'FUT',{heard:!!chart,trade:s.fut_trade_stamp_s,quote,lines:")
both=lambda *fs:(lambda clash:fs[1]('=======\n'+fs[0](clash)+'>>>>>>> mine'))
LATER={'s2':[swap(OLDPAUSE,PAUSE),both(swap(*BLIND),swap(*HEARD))],'s3':[swap(OLDPAUSE,PAUSE),
  both(both(swap("const was=","const from="),swap("if (was && (px - z.p) * was <= -2 * z.w && z.reactions.some(r => r.side === was))",
    "if (from && (px - z.p) * from <= -2 * z.w && z.reactions.some(r => r.side === from))")),swap("side:was","side:from")),
  swap("!==month)desks.delete('FUT');","!==month){forget('FUT',desks.get('FUT'),'futures month');desks.delete('FUT');}"),
  swap("&& key==='FUT')))desks.delete(key);","&& key==='FUT'))){forget(key,x,'out of view');desks.delete(key);}")]}
M=["""        // The reason goes along: the level charts, which keep their own day, expiry and mode, need no wipe for some of them.
        try { source?.reset?.(why||'scope'); } catch { /* advisory only */ }
"""]
for f,ans in zip(FILES,(L,M)):
    n,s=merge(H/'on13/s0'/f,H/'orig'/f,H/'fix/s1'/f)
    ans=iter(ans); s=re.sub(r'^<<<<<<< 13\r?\n.*?^>>>>>>> mine\r?\n',lambda m:next(ans),s,flags=re.S|re.M)
    assert next(ans,None) is None and '<<<<<<<' not in s and '>>>>>>>' not in s
    s=s.replace("trade:s.fut_trade_stamp_s,quote:s.published_s-s.fut_age,","trade:s.fut_trade_stamp_s,quote,")
    wr(H/'on13/s1'/f,s)
    for a,b in (('s1','s2'),('s2','s3')):
        n,t=merge(H/'on13'/a/f,H/'fix'/a/f,H/'fix'/b/f)
        if f==FILES[0]:
            ans=iter(LATER[b]); t=re.sub(r'^<<<<<<< 13\r?\n.*?^>>>>>>> mine\r?\n',lambda m:next(ans)(m.group(0)),t,flags=re.S|re.M); assert next(ans,None) is None
        if f==FILES[0] and b=='s3': assert t.count('const d={...x,hold:true,')==1; t=t.replace('const d={...x,hold:true,',"const d={...x,hold:{why:'reload'},")
        assert '<<<<<<<' not in t and '>>>>>>>' not in t,(f,b,n); wr(H/'on13'/b/f,t)
for a,b,name in (('s0','s1','after13_1_tests_right'),('s1','s2','after13_2_reading_stays'),('s2','s3','after13_3_reload_keeps_tests')):
    out=[]
    for f in FILES:
        x,y=rd(H/'on13'/a/f).splitlines(True),rd(H/'on13'/b/f).splitlines(True)
        out+=difflib.unified_diff(x,y,f'a/apex/static/{f}',f'b/apex/static/{f}')
    wr(H/(name+'.patch'),''.join(out)); print(name,'+%d -%d'%(sum(l[0]=='+' and l[:3]!='+++' for l in out),sum(l[0]=='-' and l[:3]!='---' for l in out)))
