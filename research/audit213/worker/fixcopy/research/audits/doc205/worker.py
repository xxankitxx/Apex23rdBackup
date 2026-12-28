"""One day, headless full engine. 171 native books, with external research accounts."""
import os,time,sys,json,hashlib,traceback,psutil,math,re
from pathlib import Path
run=Path(os.environ['APEX_DATA']).resolve()
base=run.parent.parent;code=base/'code';day=run.name[:10]
assert run.parent.name=='sessions' and base.name=='doc205'
sys.path.insert(0,str(code))
tape=Path(sys.argv[1]).resolve()
assert tape.name==day+'.jsonl.gz'
first='2026-10-17'
def atomic(f,obj):
    tmp=f.with_suffix('.next')
    tmp.write_text(json.dumps(obj,default=lambda x:x.item() if hasattr(x,'item')else str(x),ensure_ascii=False),'utf8')
    for retry in range(60):
        try:os.replace(tmp,f);return
        except PermissionError:
            if retry==59:raise
            time.sleep(.05)
def digest(f):
    with open(f,'rb')as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def announce(text,steps_done=0):
    if 'CODEX_ACTIVITY_FILE'in os.environ:atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(stage=text,completed=steps_done))
def safe(step):
    # Deliberate cancellation only. The older controller uses a different file.
    if (base/'cancel').exists():raise SystemExit(55)
def compact(b):
    # Keep evidence needed for fees, trigger state, exposure, P&L and every execution.
    out=[]
    for t in b.trades:
        v={k:x for k,x in t.items()if isinstance(x,(float,int,str,bool))or x is None or k in ('signal_trig','live_buy','live_sell','funded')}
        out.append(v)
    return dict(name=b.name,capital=b.capital,pos=bool(b.pos),trades=out)
def go():
    safe(0)
    announce('Checking frozen packet manifests and account rules')
    from apex import config as C
    assert Path(C.DATA_DIR).resolve()==run and Path(C.ROOT).resolve()==code and C.PAPER_ONLY
    assert C.SUMMIT_LIVE_PARALLEL and C.SUMMIT_FROM==first and C.PAIR_FROM==first and C.REPLAY_STEP_S==0.1
    assert C.FILL_NEXT_PRINT and C.START_CAPITAL==100000 and C.LOT_SIZE==65 and not C.validate(),C.validate()
    C.TRUE_FILLS_FROM=C.LIVE_FIXES_FROM=C.SUMMIT_LEVEL_ALL_FROM=first
    C.SUMMIT_RULES_OFF={'iv_line':first};C.SUMMIT_RULES_ON={'rest_brk':first}
    from apex import engine_main as E,replay_batch as rb,feed_replay as feed
    from apex.engine import conductor as con,summit as S
    import speed,experiments
    assert con.RULE_TODAY and S.rules_for('summit',day)==S.rules_for('summit','2026-12-28')
    native=list(C.live_books(day));assert len(native)==9 and C.SUMMIT_ENTRY_ENABLED
    adapter=speed.install()
    steps=packets=0;start=time.time();prev=0;last_count=-1;eng=None;suite=None
    begin=E.Engine._start_day
    def opened(self,d):
        nonlocal eng,suite
        val=begin(self,d)
        assert d==day and self.champion=='conductor' and self.summit_entry is not None and self.summit_peers is not None
        assert isinstance(self.conductor,con.PairConductor)and set(native[1:])<=set(self.shadow_conductors)
        assert len(self.books)==171,(d,len(self.books))
        assert not suite
        eng=self;suite=experiments.Suite(self)
        atomic(run/'started.json',dict(accounts=native,variants=experiments.VARIANTS,day=d,books=list(self.books),rules=S.rules_for('summit',d),
            policies={k:self.shadow_conductors[k].policy for k in native[1:]},prior=S.prev_ranges(S.folder(),d),speed=adapter))
        return val
    E.Engine._start_day=opened
    tick=E.Engine.tick;original=E.Engine.run_books;risk=E.Engine._risk_step
    def observe(ctx):
        try:suite.step(eng.books,ctx)
        except BaseException:
            (run/'suite_error.txt').write_text(traceback.format_exc(),'utf8')
            raise
    def books(self,ctx):
        out=original(self,ctx);observe(ctx);return out
    def guard(self,now,snap):
        out=risk(self,now,snap)
        if suite and any(x.pos or x.ctl.get('owner') for x in suite.book.values()):
            ctx=self.ctx
            if not ctx.get('by_key'):
                opts=self.option_rows(snap)
                ctx=dict(ctx,options=opts,by_key={o['key']:o for o in opts},entry_snap=snap,fut_mid=None)
            observe(ctx)
        return out
    E.Engine.run_books=books;E.Engine._risk_step=guard
    def checkpoint(final=False):
        nonlocal last_count
        ac=suite.lookup;counts={k:len(v.trades)for k,v in ac.items()}
        total=sum(counts.values())
        if final or total!=last_count:
            last_count=total
            atomic(run/('accounts.json' if final else 'booked.json'),{k:compact(v)for k,v in ac.items()})
            atomic(run/'observations.json',suite.report())
        return counts
    def pulse(self,*a,**kw):
        nonlocal steps,prev
        res=tick(self,*a,**kw);steps+=1
        if steps==1 or steps%64==0:
            safe(steps)
            if (run/'suite_error.txt').exists():raise RuntimeError('experimental step failed')
            if suite and (time.time()-prev>12 or steps==1):
                prev=time.time();m=str(getattr(self,'now_dt',None))[11:19]
                counts=checkpoint()
                atomic(run/'pulse.json',dict(at=prev,day=day,steps=steps,market=m,packets=packets,seconds=prev-start,closed=counts,
                    samples=suite.samples,entries=len(suite.entries),signals=len(suite.signals)))
                announce(f'{m} IST | {steps:,} steps | {packets:,} packets | {sum(counts.values())} closes',steps)
        return res
    E.Engine.tick=pulse
    raw=feed.iter_records
    counts={};lastp=None;largest=0;backwards=0
    def counted(path):
        nonlocal packets,lastp,largest,backwards
        for n,r in raw(path):
            if r.get('k')=='p':
                packets+=1;t=int(r.get('t',0))
                if lastp:largest=max(largest,t-lastp);backwards+=int(t<lastp)
                lastp=t;x=counts.get(n)
                if x is None:counts[n]=[1,t,t]
                else:x[0]+=1;x[2]=t
            yield n,r
    feed.iter_records=counted
    expected=json.loads((base/'tapes.json').read_bytes())[day]
    parts={Path(f).name:digest(f) for f in rb.tape_parts(str(tape))}
    assert list(parts.items())==[(p['part'],p['sha256']) for p in expected['parts']]
    atomic(run/'input.json',dict(parts=parts,seeds={f.name:digest(f)for f in run.glob('*/*.json*')},
       code={f.name:digest(f)for f in run.glob('*.py')},start=start))
    rb.child(str(tape),str(run/'engine.json'))
    assert eng is not None and suite is not None
    checkpoint(True)
    result=json.loads((run/'engine.json').read_bytes())
    assert result['day']==day and result['ran_with']['champion']=='conductor' and steps>0 and packets>0
    # Metadata-only parts produce no 'p' records. Require exact counts, including zero.
    assert packets==expected['packets'] and all(counts.get(i,[0])[0]==v['packets']for i,v in enumerate(expected['parts'],1))
    daily={}
    for k,b in suite.lookup.items():
        tr=b.trades
        assert all(t.get('true_fill')and t['qty']%65==0 and t['qty']>0 for t in tr)
        net=sum(t['net_rs']for t in tr)
        assert abs(b.capital-100000-net)<.02,(day,k,net,b.capital)
        daily[k]=dict(count=len(tr),net=round(net,2),open=bool(b.pos))
    sig=lambda k:[[t.get(field) for field in ('key','src','t_in','t_out','qty','fill_entry','fill_exit','net_rs','reason')]for t in suite.lookup[k].trades]
    assert sig('conductor')==sig('control'),(day,'baseline mismatch')
    E.LOG.flush();feed.LOG.flush()
    err=(run/'logs/engine.log').read_text('utf8',errors='replace')
    assert not re.search(r'Traceback|Error:|Exception:',err),'engine exception, inspect engine.log'
    atomic(run/'finished.json',dict(day=day,seconds=time.time()-start,steps=steps,packets=packets,counts=counts,maxGap=largest/1e9,
        backwards=backwards,accounts=daily))
    announce(f'Completed {steps:,} steps, {packets:,} packets',steps)
if __name__=='__main__':
    try:go()
    except Exception:
        (run/'error.txt').write_text(traceback.format_exc(),'utf8');raise

