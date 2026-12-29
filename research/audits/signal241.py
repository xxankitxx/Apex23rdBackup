"""Generated Windows commit tests. Private memory, one same-process rival, no live tables."""
import itertools
import json
from pathlib import Path
import sys
import threading
import time
import uuid
import _winapi
from observer_pairs235 import ROOT, progress, stats
sys.path.insert(0,str(ROOT))
from apex.table import StateBlob, dumps_part
from apex.publication import LiveStateBlob, CommitWait


def exercise(rival,start):
    # A synthetic secondary Python thread to test reacquiring the GIL.
    stop=threading.Event()
    def busy():
        n=0
        while not stop.is_set():
            n=(n+1)&0xffffffff
    thread=threading.Thread(target=busy)
    groups=['baseline','yielding','direct']
    writers=[]
    readers=[]
    waits=[]
    trials={k:[] for k in groups}
    def yielding(handle):
        _winapi.SetEvent(handle)
        return True
    try:
        for g in groups:
            name='bench241'+uuid.uuid4().hex
            w=(StateBlob if g=='baseline' else LiveStateBlob)(name=name,create=True)
            if g=='yielding':w._signal=yielding
            writers.append(w)
            readers.append(StateBlob(name=name))
            waits.append(CommitWait(name))
        if rival:thread.start()
        order=list(itertools.permutations(range(3)))
        raw={'variants':dumps_part([{'k':k,'label':'x'*77} for k in range(100)])}
        for i in range(1200):
            if i%200==0:progress(start+i,2400,('Rival thread' if rival else 'Ordinary dispatch')+' · 3 versions per commit')
            value={'i':i,'time':i/4,'spot':23450+i/10,'bad':float('nan'),'signed':-0.0}
            sample=dumps_part(dict(value,variants=json.loads(raw['variants']))).encode()
            for j in order[i%6]:
                w=writers[j]
                t=time.perf_counter_ns()
                w.write_state(value,raw)
                ms=round((time.perf_counter_ns()-t)/1e6,6)
                trials[groups[j]].append(ms)
                assert waits[j].wait(0)==(j!=0)
                assert readers[j].read()==(2*i+2,sample)
        return trials
    finally:
        stop.set()
        if thread.ident:thread.join(5)
        for r in readers:r.close()
        for wait in waits:wait.close()
        for w in writers:
            w.close()
            w.unlink()


if __name__=='__main__':
    if not __debug__:raise SystemExit("Assertions required")
    results={}
    for i,name in enumerate(["normal","busy"]):
        trials=results[name]=exercise(bool(i),1200*i)
        for k,v in trials.items():
            print(name,k,stats(v),sum(x>=3 for x in v))
    Path(sys.argv[1]).write_text(json.dumps(results,separators=(',',':'))+'\n',encoding='utf8')
    progress(2400,2400,'7,200 generated commits · bytes and signals verified')
