"""Read raw packets independently to date depth and score strictly earlier alternative exits.
Run once after the batch, or with --follow to cache evidence from each finished tape."""
from pathlib import Path
import collections,gzip,time,sys,json,os,traceback,zlib
try:
    from orjson import loads
except ImportError:
    from json import loads
from score import BASE,ROOT,MAIN,data,run_paths,sha
from worker import write

def events(p):
    return [loads(x) for x in (p/'depth.jsonl').read_bytes().splitlines()]

def clean(x):
    try:
        return float(x)
    except (ValueError,TypeError):
        return 0.

def book(e,raw):
    k=4 if e["kind"]=="buy" else 0
    return [[clean(a[k]),int(clean(a[k+1]))] for a in raw[2][:5] if isinstance(a,list) and len(a)>=8
        and clean(a[k])>0 and clean(a[k+1])>0]

def collect(p,day):
    cache=p/'bookcheck.json'
    meta=data(p/'run.json')
    provenance=dict(script=sha(Path(__file__)),engine=sha(p/'depth.jsonl'),tapes=meta['parts'])
    if cache.exists() and data(cache)['provenance']==provenance:
        return
    fills=events(p)
    raw=loads((p/'paper'/(day+'.json')).read_bytes())
    wanted={e['key'] for e in fills if 'key' in e}
    tasks=sorted((int(round(e['t']*10))*100000000,i) for i,e in enumerate(fills) if e.get('levels'))
    tasks.reverse()
    checks=[{} for _ in fills]
    # Only count a quote at or after the decision has been observed. First new bid 1 to 5 s later.
    active=collections.defaultdict(list)
    revs=raw['confirmed']['trades']
    for k in MAIN:
        for n,t in enumerate(raw[k]['trades'],1):
            flip=next((v['t_in'] for v in revs if v['rr']!=t['rr'] and t['t_in']<v['t_in']<t['t_out']),None)
            active[t['key']].append(dict(account=k,n=n,t0=t['t_in'],t1=t['t_out'],src=t["src"],
                ask=t.get('entry_ask'),opposite=flip,bracket=None,reason=None,opposite_fill=None,bracket_fill=None))
    layouts={}
    quotes={}
    books={}
    registry={}
    count=0
    earliest=last_time=None
    errors=[]
    def flush(ns):
        while tasks and ns>tasks[-1][0]:
            at,i=tasks.pop()
            e=fills[i]
            ob=books.get(e['key'])
            checks[i]={"time_ns":ob[0] if ob else None,"depth_age":round((at-ob[0])*1e-9,8) if ob else None,
                        "aligned":ob is not None and book(e,ob[1])==e["levels"]}
    for no,part in enumerate(meta['parts']):
        first=True
        try:
            with gzip.open(ROOT/"data/ticks"/part,'rb') as fp:
                for line in fp:
                    try:
                        rec=loads(line)
                    except (ValueError,TypeError):
                        continue
                    typ=rec.get('k')
                    if typ=='meta':
                        continue
                    ns=int(rec.get('t',0))
                    if tasks and ns>tasks[-1][0]:
                        flush(ns)
                    x=rec.get('d')
                    if typ=='reg':
                        new={z.get("id"):z["key"] for z in x}
                        if (no and first) or any(i in layouts and layouts[i]!=v for i,v in new.items()):
                            books.clear()
                            quotes.clear()
                        first=False
                        layouts=new
                        registry={z["token"].split("!")[-1]:z["key"] for z in x if z["key"] in wanted and z.get("token")}
                        continue
                    if typ!='p' or not x or not isinstance(x[0],str):
                        continue
                    if earliest is None:
                        earliest=ns
                    last_time=ns
                    count+=1
                    key=registry.get(x[0][4:])
                    if not key:
                        continue
                    if x[0].startswith("4.2!") and len(x)>=3 and isinstance(x[2],list):
                        books[key]=(ns,x)
                        continue
                    if len(x)!=23 or not x[0].startswith("4.1!") or key not in active:
                        continue
                    stamp=clean(x[21])
                    if stamp>0:
                        serial=int((stamp+19800)//86400)
                        if quotes.get(key,-1)>serial:
                            continue
                        quotes[key]=serial
                    bid,ask=clean(x[6]),clean(x[8])
                    if not 0<bid<=ask:
                        continue
                    ts=ns/1e9
                    for trade in active[key]:
                        if not (trade['t0']<ts<trade['t1']) or not trade['ask']:
                            continue
                        if trade["src"]=="spot_pb45" and trade['bracket'] is None:
                            if bid<=.90*trade['ask']:
                                trade["reason"]="stop"
                            elif bid>=1.2*trade['ask']:
                                trade["reason"]="target"
                            elif ts>=trade['t0']+1800:
                                trade["reason"]="clock"
                            if trade['reason']:
                                trade["bracket"]=ts
                        for test in ("opposite","bracket"):
                            trig=trade[test]
                            if trig and trade[test+"_fill"] is None and 1<=ts-trig<=5:
                                trade[test+"_fill"]=dict(t=ts,bid=bid,ask=ask,qty=clean(x[7]))
        except (EOFError,OSError,zlib.error) as err:
            errors.append(str(err))
    flush(10**22)
    write(cache,dict(provenance=provenance,checks=checks,orders=[t for g in active.values() for t in g],
        first_packet=earliest,last_packet=last_time,packets=count,errors=errors))
    print(time.ctime(),day,count,"levels",sum(x.get("aligned",False) for x in checks),
          "misaligned",sum(x.get("aligned")==False for x in checks),errors,flush=True)

if __name__=="__main__":
    while True:
        coverage,done=run_paths()
        for day,p in done.items():
            collect(p,day)
        if '--follow' not in sys.argv or len(done)==len(coverage['days']):
            break
        if (BASE/'pause').exists() or 'driver finished' in (BASE/'events.txt').read_text()[-160:]:
            break
        time.sleep(90)
