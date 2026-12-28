"""Doc 203: separate recorded-order replay evidence. Read all packet parts, never advance a quote early."""
from pathlib import Path
import collections,gzip,orjson,os,psutil,sys,time,math,json,re,zlib,hashlib,traceback
HERE=Path(__file__).resolve().parent
R=HERE.parents[2];B=R/'data/replay/batch/doc203';F=B/'frames'
CORE={'apex_edge','spot_orb45','noise_brk','ts_c20_9y','spot_pb45','mem_brk'}
def read(p):return orjson.loads(p.read_bytes())
def atomic(p,d):
    t=p.with_suffix('.next');t.write_bytes(orjson.dumps(d))
    for retry in range(40):
        try:os.replace(t,p);return
        except PermissionError:
            if retry==39:raise
            time.sleep(.05)
def ns(t):return int(round(t*1e9))
def number(x):
    try:
        v=float(x);return v if math.isfinite(v)else None
    except (TypeError,ValueError):return None
def sources(d):
    yield 'recorded',R/f'data/paper/{d}.json'
    old=[p.parent for p in (B.parent/'doc150').glob(d+'_*/run.json') if read(p)['status']=='complete']
    if len(old)==1:yield 'archived',old[0]/'paper'/(d+'.json')
FIELDS='key t_in t_out time_in time_out trigger_t exit_trigger_t entry exit entry_bid entry_ask exit_bid exit_ask entry_quote_age exit_quote_age qty rr regime phase_in dir dte_in src reason expiry strike delta_in iv_in peak_pts best_prem fill_in fill_out net_rs pnl_rs signal_trig spot_in fut_in'.split()
def extract(d):
    # Historical source fills are a separate decision stream, not the current engine's output.
    schedule=set();orders=[];hashes={}
    for src,path in sources(d):
        blob=path.read_bytes();hashes[src]=hashlib.sha256(blob).hexdigest()
        data=orjson.loads(blob);del blob
        for book,b in data.items():
            for j,t in enumerate(b['trades']):
                if not t.get('t_in') or not t.get('t_out') or t.get('adjustment') or not t.get('key','').startswith('NIFTY|OPT|'): continue
                k=t['key'];start=ns(t['t_in']);end=ns(t['t_out']);trig=ns(t.get('trigger_t')or t['t_in'])
                if end<start or start<=0: continue
                orders.append(dict(source=src,book=book,id=j,**{n:t.get(n)for n in FIELDS}))
                schedule.add((start,k));schedule.add((end,k));schedule.add((trig,k))
                if book in CORE:
                    for dt in (1,5,30,60,120,300):schedule.add((trig-dt*10**9,k))
                    for dt in range(1,min(24001,1+int((end-start)/1e9))):schedule.add((start+dt*10**9,k))
        del data
    return sorted(schedule,reverse=True),orders,hashes
def day(d,n,announce):
    todo,orders,inputs=extract(d)
    seen={k for _,k in todo};seen.update(['NIFTY|SPOT','NIFTY|FUT'])
    out=F/(d+'.frames.gz');tmp=F/(d+'.partial.gz')
    atomic(F/(d+'.orders.json'),orders)
    frames={}; files=[]; total=0; high=0;back=0;gaps=0;first=None;last=None;malformed=0
    with gzip.open(tmp,'wb',compresslevel=1)as w:
        def emit(t,key):
            def mark(k):
                q=frames.get(k)
                return [q[0],q[1][0],q[1][5]] if q and q[0] else None
            a=frames.get(key)
            v=[t,key,*a,mark('NIFTY|SPOT'),mark('NIFTY|FUT')] if a else [t,key,0,None,0,None,mark('NIFTY|SPOT'),mark('NIFTY|FUT')]
            w.write(orjson.dumps(v)+b'\n')
        old_ids={}
        for name in read(B/'inventory.json')[d]['parts']:
            file=R/'data/ticks'/name
            packets=0;problem=None;ids={};reset=True
            with file.open('rb')as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
            try:
                with gzip.open(file,'rb') as z:
                    for line in z:
                        try:r=orjson.loads(line)
                        except orjson.JSONDecodeError:
                            try:r=json.loads(line)
                            except ValueError:malformed+=1;continue
                        if not isinstance(r,dict):malformed+=1;continue
                        kind=r.get('k')
                        if kind=='meta':continue
                        t=int(r.get('t',0))
                        while todo and todo[-1][0]<t:emit(*todo.pop())
                        v=r.get('d')
                        if kind=='reg':
                            mapping={x.get('id'):x.get('key') for x in v}
                            if reset or any(i in old_ids and old_ids[i]!=a for i,a in mapping.items()):frames.clear()
                            reset=False;old_ids=mapping
                            ids={}
                            for x in v:
                                token=x.get('token','');key=x.get('key')
                                if key not in seen or not token:continue
                                seg=x.get('seg','fo')
                                ids[token]=(key,23 if seg=='fo' else 21,False)
                                if seg=='fo':ids[token.replace('.1!','.2!')]=(key,0,True)
                            continue
                        if kind!='p': continue
                        total+=1;packets+=1
                        if first is None:first=t
                        if last is not None:
                            high=max(high,t-last);back+=t<last;gaps+=t-last>5*10**9
                        last=t
                        if total%250000==0:
                            announce(n,f'{d} · {total:,} packets · {len(todo):,} samples left')
                            if (B/'stop').exists():raise SystemExit(55)
                        if not v or not isinstance(v,list) or not isinstance(v[0],str) or v[0] not in ids:continue
                        key,size,depth=ids[v[0]]
                        row=frames.get(key)
                        if row is None:row=frames[key]=[0,None,0,None]
                        if depth:
                            if len(v)>2 and isinstance(v[2],list):
                                row[2]=t;row[3]=[[z[0],z[1],z[4],z[5]] if isinstance(z,list)and len(z)>=8 else [None]*4 for z in v[2][:5]]
                        elif len(v)==size:
                            prev=row[1];lt=number(v[size-2]);px=number(v[2]);op=number(v[1])
                            if prev and prev[6] and lt and lt>0:
                                date=lambda val:int((val+19800)//86400)
                                if date(lt)<date(prev[6]):continue
                                if lt<prev[6]-2:lt=prev[6];px=prev[0];op=prev[5]
                            if prev and not (px and px>0):px=prev[0]
                            row[0]=t;row[1]=[px,*v[6:10],op,lt]
            except (zlib.error,EOFError,gzip.BadGzipFile)as e:
                problem=str(e)[:115]
            files.append(dict(part=name,sha256=digest,packets=packets,damage=problem))
        late=len(todo)
        while todo:emit(*todo.pop())
    os.replace(tmp,out)
    atomic(F/(d+'.json'),dict(day=d,parts=files,inputs=inputs,orders=len(orders),packets=total,
                              first=first,last=last,backwards=back,widest=high/1e9,gapsOver5s=gaps,afterTape=late))
def main():
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    F.mkdir(exist_ok=True)
    inv=read(B/'inventory.json')
    dates=[d for d,x in inv.items() if x['eligible']]
    lane,count=map(int,sys.argv[1:3])
    dates=dates[lane::count]
    def announce(n,stage):
        if 'CODEX_ACTIVITY_FILE' in os.environ:
            atomic(Path(os.environ['CODEX_ACTIVITY_FILE']),dict(stage=stage,completed=n,total=len(dates)))
    for i,d in enumerate(dates):
        if (F/(d+'.json')).exists():continue
        announce(i,f'{d} · validating recorded trades and registry')
        if (B/'stop').exists():return
        start=time.time()
        try:day(d,i,announce)
        except Exception:
            (F/(d+'.error')).write_text(traceback.format_exc(),'utf8')
            raise
        announce(i+1,f'{d} · frames saved, {time.time()-start:.0f}s')
    print('verified inputs and extracted frames for',len(dates),'dates')
if __name__=='__main__':main()
