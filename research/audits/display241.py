"""Isolate display projection plus the ordinary commit, with checked wire bytes.
Only the option, equity and tile loops of Engine.publish are compiled. Generated
arrays, no engine instance, order rules, live IPC names or market data.
"""
import ast
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace as NS
import uuid

from observer_pairs235 import ROOT, stats, progress
sys.path.insert(0,str(ROOT))
import numpy as np
from apex.engine.flow import Flow
from apex import engine_main as em
from apex.publication import LiveStateBlob, CommitWait
from apex.table import StateBlob, ROW_DTYPE


def projection(path):
    tree=ast.parse((path/'apex/engine_main.py').read_bytes())
    fns=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('fnum','_display_quantity')]
    engine=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Engine')
    publish=next(n for n in engine.body if isinstance(n,ast.FunctionDef) and n.name=='publish')
    def line(name):
        return next(i for i,n in enumerate(publish.body) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==name)
    publish.body=[ast.parse("snap=self.m.snap").body[0],*publish.body[line("heroes"):line("champ")],
                  ast.parse("return dict(heroes=heroes,eq=eq,tiles=tiles)").body[0]]
    tree.body=fns+[publish]
    env=dict(vars(em))
    exec(compile(tree,'display-only.py','exec'),env)
    return env['publish']


def scene(width):
    n=100+width
    rng=np.random.default_rng(241)
    rows=np.zeros(n,dtype=ROW_DTYPE)
    for field in ('ltp','close','oi'):
        rows[field]=rng.uniform(100,7000,n)
    items=[dict(id=i,kind='eq',sym='S'+str(i)) for i in range(50)]
    market=NS(snap=rows,ltp=rows['ltp'],k=0,change=lambda *_:rows['ltp'])
    for f in ('ttq','sb','ss','sbo','sso'):
        setattr(market,f,rng.integers(0,10000,(n,1)).astype('d'))
    flow=Flow(n)
    for key in ('avg_b','avg_s','agg_b','agg_s','vol_s','imb_q','imb_o','imb_t','lead'):
        getattr(flow,key)[:]=rng.uniform(-1,1,n)*(100 if key.startswith(('avg','agg','vol')) else 1)
    legs=[(i,'PE' if i%2 else 'CE',24000+i//2*50) for i in range(100,n)]
    return NS(items=items,m=market,oi_hist=[(0,{i:0 for i in range(n)})],heroes=lambda:legs,flow=flow,
              greek={},key={'S'+str(i)+'|FUT':i+50 for i in range(50)},domino=NS(state={'tiles':list(range(50))}))


def run(reference,out):
    run=[projection(reference),projection(ROOT)]
    results={}
    writers=[]
    readers=[]
    ready=None
    try:
        for cls in [StateBlob,LiveStateBlob]:
            name='display241'+uuid.uuid4().hex
            writers.append(cls(name=name,create=True))
            readers.append(StateBlob(name=name))
            if cls is LiveStateBlob:ready=CommitWait(name)
        for j,width in enumerate([8,10,150]):
            a=scene(width)
            elapsed=[[],[]]
            for i in range(240):
                if i%40==0:progress(j*240+i,720,str(width)+' options + 50 stocks · compare full bytes')
                a.flow.agg_s[1]=(-1 if i%2 else 1)*i/2
                a.flow.agg_s[-1]=[i+.5,i-.5,0.,-0.,float("nan")][i%5]
                frames=[None,None]
                for k in [(0,1),(1,0)][i%2]:
                    start=time.perf_counter_ns()
                    body=run[k](a)
                    writers[k].write_state(body)
                    elapsed[k].append(round((time.perf_counter_ns()-start)/1e6,5))
                    frames[k]=readers[k].read()
                assert frames[0]==frames[1] and frames[1][0]==2*(240*j+i+1) and frames[1][1]
                assert ready.wait(0)
            results[width]=elapsed
            print(width,[stats(v) for v in elapsed],flush=True)
    finally:
        if ready:ready.close()
        for r in readers:r.close()
        for w in writers:
            w.close()
            w.unlink()
    out.write_text(json.dumps(results,separators=(',',':'))+'\n',encoding='utf8')
    progress(720,720,'720 byte-identical pairs including publisher signal')


if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable assertions')
    run(Path(sys.argv[1]),Path(sys.argv[2]))
