"""Doc 203. One isolated full engine per date. No server, login, or live writes."""
from pathlib import Path
import os,json,time,sys,hashlib,traceback,math
from replay_power import PowerGate
run=Path(os.environ['APEX_DATA']).resolve()
base=run.parent.parent
code=base/'code'
day=run.name.split('_')[0]
assert run.parent.name=='sessions' and base.name=='doc203' and len(day)==10
sys.path.insert(0,str(code))
tape=Path(sys.argv[1]).resolve()
assert tape.name==day+'.jsonl.gz'
first='2026-10-17'
def atomic(f,obj):
    tmp=f.with_suffix('.next')
    tmp.write_text(json.dumps(obj,default=str,ensure_ascii=False),'utf8')
    for retry in range(40):
        try:os.replace(tmp,f);return
        except PermissionError:
            if retry==39:raise
            time.sleep(.05)
def digest(f):
    with open(f,'rb') as fd:return hashlib.file_digest(fd,'sha256').hexdigest()
def announce(text,steps_done=0):
    if 'CODEX_ACTIVITY_FILE' in os.environ:
        atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(stage=text,completed=steps_done))
def go():
    power=PowerGate()
    def wait_for_ac(step):
        while not power.ready():
            if (base/'stop').exists():raise SystemExit(55)
            announce(power.reason,step)
            time.sleep(2)
    wait_for_ac(0)
    announce('Validating frozen settings and session inputs')
    from apex import config as C
    assert Path(C.DATA_DIR).resolve()==run and Path(C.ROOT).resolve()==code and C.PAPER_ONLY
    assert C.SUMMIT_LIVE_PARALLEL and C.SUMMIT_FROM==first and C.PAIR_FROM==first and C.REPLAY_STEP_S==0.1
    assert C.FILL_NEXT_PRINT and C.START_CAPITAL==100000 and C.LOT_SIZE==65 and not C.validate(),C.validate()
    # Backdate activation of the released configuration in this research process only.
    C.TRUE_FILLS_FROM=C.LIVE_FIXES_FROM=C.SUMMIT_LEVEL_ALL_FROM=first
    C.SUMMIT_RULES_OFF={'iv_line':first}
    C.SUMMIT_RULES_ON={'rest_brk':first}
    from apex import engine_main as E, replay_batch as rb, feed_replay as feed
    from apex.engine import conductor as con, summit as S
    assert con.RULE_TODAY and S.rules_for('summit',day)==S.rules_for('summit','2026-12-28')
    accounts=list(C.live_books(day));assert len(accounts)==9
    tracked=accounts+['ts_c20_9y','spot_orb45','apex_edge','noise_brk','spot_pb45']
    paths=open(run/'observations.jsonl','w',encoding='utf8',buffering=131072)
    steps=packets=0; sec=-1; start=time.time();prev=0
    begin=E.Engine._start_day
    def opened(self,d):
        val=begin(self,d)
        assert d==day and self.champion=='conductor' and self.summit_entry is not None and isinstance(self.conductor,con.PairConductor)
        assert set(tracked)<=set(self.books) and set(accounts[1:])<=set(self.shadow_conductors)
        atomic(run/'started.json',dict(accounts=accounts,day=d,books=list(self.books),rules=S.rules_for('summit',d),
            policies={k:self.shadow_conductors[k].policy for k in accounts[1:]},prior=S.prev_ranges(S.folder(),d)))
        return val
    E.Engine._start_day=opened
    tick=E.Engine.tick
    def pulse(self,*a,**kw):
        nonlocal steps,prev
        if steps%32==0:wait_for_ac(steps)
        res=tick(self,*a,**kw)
        steps+=1
        if steps==1 or steps%500==0:
            t=time.time()
            if t-prev>6 or steps==1:
                prev=t; m=str(getattr(self,'now_dt',None))[11:19]
                counts={k:len(v.trades) for k,v in self.books.items() if k in accounts}
                atomic(run/'pulse.json',dict(at=t,day=day,steps=steps,market=m,packets=packets,seconds=t-start,closed=counts))
                announce(f'{m} IST | {steps:,} steps | {packets:,} packets | {sum(counts.values())} account exits',steps)
                if (base/'stop').exists():raise SystemExit(55)
        return res
    E.Engine.tick=pulse
    books=E.Engine.run_books
    def observe(self,ctx):
        nonlocal sec
        res=books(self,ctx)
        now=ctx['now_s']
        if int(now)!=sec:
            sec=int(now)
            # Solely a post-step observer. One sample/second for regime and quote-path diagnostics.
            active={}; q={}
            for k in tracked:
                pos=self.books[k].pos
                if not pos:continue
                key=pos['key'];active[k]=[key,pos['t_in'],pos.get('src')]
                if key in q:continue
                o=ctx['by_key'].get(key)
                if o:
                    ix=o['id'];s=ctx['entry_snap']
                    q[key]=[o.get(n) for n in ('bid','ask','ltp','age','delta','theta_min','iv','gamma')]+[
                       int(s['depth_ns'][ix]),s['bpx'][ix].tolist(),s['bq'][ix].tolist(),s['apx'][ix].tolist(),s['aq'][ix].tolist()]
            r=ctx['regime']
            paths.write(json.dumps([now,ctx.get('spot'),ctx.get('fut_mid'),{k:v for k,v in r.items() if k!='text'},active,q,
                (ctx.get('blackout') or {}).get('on')],default=float,separators=(',',':'))+'\n')
        return res
    E.Engine.run_books=observe
    parts=rb.tape_parts(str(tape))
    raw=feed.iter_records
    counts={}; lastp=None; largest=0; backwards=0
    def counted(path):
        nonlocal packets,lastp,largest,backwards
        for n,r in raw(path):
            if r.get('k')=='p':
                packets+=1
                t=int(r.get('t',0))
                if lastp:
                    largest=max(largest,t-lastp)
                    backwards+=int(t<lastp)
                lastp=t
                x=counts.get(n)
                if x is None:counts[n]=[1,t,t]
                else:x[0]+=1;x[2]=t
            yield n,r
    feed.iter_records=counted
    atomic(run/'input.json',dict(parts={Path(f).name:digest(f) for f in parts},seeds={f.name:digest(f) for f in run.glob('*/*.json*')},start=start))
    try:rb.child(str(tape),str(run/'engine.json'))
    finally:paths.close()
    result=json.loads((run/'engine.json').read_bytes())
    assert result['day']==day and result['ran_with']['champion']=='conductor' and steps>0 and packets>0
    data=json.loads((run/'paper'/(day+'.json')).read_bytes())
    daily={}
    for k in accounts:
        b=data[k];tr=b['trades']
        assert all('net_rs' in t and t['qty']%65==0 and t['qty']>0 for t in tr)
        net=sum(t['net_rs'] for t in tr)
        assert abs(b['capital']-100000-net)<.02,(day,k,net,b['capital'])
        daily[k]=dict(count=len(tr),net=round(net,2),open=bool(b['pos']))
    atomic(run/'finished.json',dict(day=day,seconds=time.time()-start,steps=steps,packets=packets,counts=counts,
        maxGap=largest/1e9,backwards=backwards,accounts=daily))
    announce(f'Completed {steps:,} steps, {packets:,} packets',steps)
if __name__=='__main__':
    try:go()
    except Exception:
        (run/'error.txt').write_text(traceback.format_exc(),'utf8');raise
