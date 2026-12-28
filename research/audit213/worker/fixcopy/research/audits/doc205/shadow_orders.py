"""Isolated all-in accounting on native order paths with original market depth.
See Doc 207. No signal generator or strategy engine is modified or replayed here.
"""
from pathlib import Path
import collections,os,sys,time,hashlib,gzip,math
import orjson
import shadow_frames as sf
from report205 import B, fee, money, CASH, LOT, require
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'doc203'))
import pricing
import shadow_policies as policy
pricing.ns=sf.ns
ROOT=B/'shadow_orders'

def sources():
    return {p.name:sf.sha(p) for p in [HERE/'shadow_orders.py',HERE/'shadow_policies.py',
        HERE/'shadow_frames.py',HERE.parent/'doc203/pricing.py',HERE.parent/'doc203/frames.py',HERE/'report205.py']}
def mark(stage,i,n):
    if 'CODEX_ACTIVITY_FILE' not in os.environ:return
    p=Path(os.environ['CODEX_ACTIVITY_FILE']);tmp=p.with_suffix('.update')
    tmp.write_bytes(orjson.dumps(dict(completed=i,total=n,stage=stage)))
    for _ in range(60):
        try:os.replace(tmp,p);return
        except PermissionError:time.sleep(.08)
    raise IOError('Progress file inaccessible')
def frames_for(d,rid,tape):
    require(sf.complete(d,rid,tape),'Frame signature failed')
    p,m=sf.paths(d);meta=sf.read(m);frames={}
    require(meta['inputs']['reader']==sf.sha(sf.READER), 'Frame parser changed')
    with gzip.open(p,'rb')as f:
        for raw in f:
            v=orjson.loads(raw)
            assert v[0]>=v[2] and v[0]>=v[4] and all(not x or x[0]<=v[0] for x in v[6:])
            frames[v[0],v[1]]=v
    require(len(frames)==meta['samples'],'frame count drift')
    return frames,meta

def at(t,frames,leg):
    stamp=sf.ns(t['t_'+leg])
    f=frames.get((stamp,t['key']))
    q=pricing.quote(f)
    if not q:return None,'missing or stale '+leg
    observed=t.get('entry_ask' if leg=='in' else 'exit_bid')
    if observed and observed>0 and abs(q['ask' if leg=='in' else 'bid']-observed)>.011:
        return None,'native quote mismatch '+leg
    return q,None

def prepare(t,frames):
    vi=policy.decisions(t,frames)
    q,a=at(t,frames,'in')
    out,b=at(t,frames,'out')
    return t,vi,q,out,a,b

def account(d,name,raw,inputs,frames,rule):
    cash=CASH;events=[];reason='';denied=[];small=[];moved=[];tally=0;matches=0
    for n,(t,skips,q,out,a,b) in enumerate(inputs):
        if skips.get(rule):
            denied.append(n);continue
        if a:reason=a;break
        purchase=pricing.order(cash,q,d,t.get('trigger_t'))
        if not purchase:small.append(n);continue
        size,px,fin=purchase;bf=money(fee(d,size,px,True))
        assert size>0 and size%LOT==0 and size*px+bf<=cash+.011
        early=policy.early_exit(t,frames,size,px,d)if rule==policy.EXIT else None
        if early:
            bp,bout=early['bid'],'sweep'
            assert t['t_in']<early['trigger']<early['t_out']<t['t_out']
            assert 0<early['t_out']-early['trigger']<=5
            moved.append(n)
        else:
            if b:reason=b;break
            if t.get('unpriced')or t.get('unresolved') or t.get('stale_exit') or t.get('late_source_exit'):
                reason='unpriced or unresolved native sale';break
            got=pricing.proceeds(out,size,t['t_in'],d,t.get('exit_trigger_t'))
            if not got:reason='unreliable bid';break
            bp,bout=got
        fees=bf+fee(d,size,bp,False)
        net=money(size*(bp-px)-fees)
        before=cash;cash=money(before+net)
        assert math.isfinite(net) and cash>=-.011
        if rule==policy.BASE and t.get('true_fill'):
            tally+=1
            matches+=int(size==t['qty']and abs(px-t['fill_entry'])<1e-6 and abs(bp-t['fill_exit'])<1e-6 and abs(net-t['net_rs'])<.005)
        events.append((n,net,net>=.2*size*px,money(fees),fin+'/'+bout,money(.0025*size*(px+bp)),size,px,bp,
                  early['t_out'] if early else t['t_out'],early['trigger']if early else None))
    row=dict(rule=rule,valid=not reason,why=reason,omitted=denied,early=moved,small=small,matched=matches,compared=tally)
    if reason:return row
    row.update(net=money(cash-CASH),fees=money(sum(v[3] for v in events)),closes=len(events),losses=sum(v[1]<0 for v in events),
       wins=sum(v[1]>0 for v in events),runners=sum(v[2] for v in events),touch=sum(v[4].count('touch') for v in events),
       stressed=money(cash-CASH-sum(v[5] for v in events)),legs=events)
    assert money(sum(x[1] for x in events))==row['net']
    return row

def one(d,rid,tape,hashes):
    frames,meta=frames_for(d,rid,tape)
    paper=sf.read(sf.source(d,rid)[1]);books={}
    assert len(paper)==171
    for name,book in paper.items():
        trades=book['trades']
        native=bool(book['p'].get('conductor'))
        rec=books[name]=dict(account=native,original=len(trades),rules={},orders=[])
        if book['pos']or any(t.get('adjustment')for t in trades):
            rec['why']='open position or adjustment';continue
        if any(t.get('unpriced')or 'ltp' in (t.get('fill_in'),t.get('fill_out')) for t in trades):
            rec['why']='unpriced native fill';continue
        inputs=[];last=0
        for t in trades:
            assert last<=t['t_in']<=t['t_out']
            assert (t.get('trigger_t')or t['t_in'])<=t['t_in']
            last=t['t_out']
            inputs.append(prepare(t,frames))
            rec['orders'].append([t['key'],t['time_in'],t['time_out'],(t.get('signal_trig')or{}).get('regime'),
                t.get('src'),t.get('reason'),t.get('trigger_t'),t['t_in'],t['t_out']])
        for code in policy.LABELS:
            rec['rules'][code]=account(d,name,book,inputs,frames,code)
        base=rec['rules'][policy.BASE]
        if not base['valid']:rec['why']=base['why']
        for k,v in rec['rules'].items():
            if v['valid'] and base['valid'] and not (v['omitted']or v['early']):
                assert v['legs']==base['legs']
    path=ROOT/(d+'.json.gz')
    tmp=path.with_suffix('.tmp')
    buf=orjson.dumps(dict(day=d,rid=rid,hashes=hashes,frames=meta['framesSHA256'],paper=meta['inputs']['paper'],books=books))
    tmp.write_bytes(gzip.compress(buf,compresslevel=2));os.replace(tmp,path)
    return sum('why' in r for r in books.values())

def load_day(d):
    return orjson.loads(gzip.decompress((ROOT/(d+'.json.gz')).read_bytes()))

def main():
    lane,n=map(int,sys.argv[1:]);assert 0<=lane<n
    ROOT.mkdir(exist_ok=True)
    tapes=sf.read(B/'tapes.json')
    hashes=sources();dates=sorted(tapes)[lane::n];done=set()
    while len(done)<len(dates):
        info=sf.read(B/'current.json')
        waiting=[d for d in dates if d not in done and sf.paths(d)[1].is_file() and d in info['done']]
        if not waiting:
            if (ROOT/'close').exists():raise SystemExit(55)
            mark('Waiting for signed quote snapshots',len(done),len(dates));time.sleep(15);continue
        d=waiting[0];r=info['done'][d]
        mark('Testing 6 changes on 171 books · '+d,len(done),len(dates))
        if (ROOT/(d+'.json.gz')).exists():
            old=load_day(d);assert old['day']==d and old['rid']==r and old['hashes']==hashes
            assert old['frames']==sf.read(sf.paths(d)[1])['framesSHA256']
        else:
            excluded=one(d,r,tapes[d],hashes)
            print(d,'excluded baselines',excluded,flush=True)
        done.add(d)
    mark('Verified each account and six alternatives',len(done),len(dates))
if __name__=='__main__':main()
