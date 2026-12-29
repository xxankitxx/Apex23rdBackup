"""A size-matched generated workload. No historical documents, engine, broker or replay."""
from pathlib import Path
from unittest.mock import patch
import json
import sys
import time
import tempfile
import observer_pipe235 as pipe
from observer_pairs235 import ROOT, progress, stats
import paced236

SIZE=137*1024
original=pipe.generated
poll=pipe.polled


def generate(width,i,hz):
    seq,data,a=original(width,i,hz)
    s=json.loads(data)
    for j in range(22):
        t=pipe.BASE-(j+1)*60
        s['trades'].append(dict(id=2,key=f'NIFTY|OPT|{pipe.EXP}|25000|CE',rr='CE',strike=25000,
                            t_in=t,t_out=t+29,trigger_t=t-.5,exit_trigger_t=t+28,expiry=pipe.EXP,
                            qty=975,entry=100.25,exit=98,src='apex_edge',why='generated'))
    # Additional JSON is inert, only stresses pipe transfer and JSON decoding.
    # It does not purport to reproduce a real state or its model complexity.
    s['testPayload']=[dict(id=n,px=100+n%100*.25,bid=100,ask=101,ages=[.1,.2],
                           ready=True,signals=[1,-1,0,2]) for n in range(1100)]
    s['pad']=''
    s['pad']='.'*(SIZE-len(json.dumps(s).encode()))
    b=json.dumps(s).encode()
    assert len(b)==SIZE
    return seq,b,a


def check(root):
    with tempfile.TemporaryDirectory(prefix='size239-') as folder:
        dest=Path(folder)
        queued=[]
        def timed(recorder,*args):
            direct=recorder._send
            def send(proc,seq,data,extra):
                queued.append(round((time.perf_counter()-start)*1000-(seq//2-1)*250,3))
                direct(proc,seq,data,extra)
            with patch.object(recorder,'_send',send):
                start=time.perf_counter()+pipe.Recorder.POLL_S
                return poll(recorder,*args)
        # Use one monotonic clock through the start of Python send. Node's
        # handler clock is reported separately. Do not subtract wall clocks.
        with patch.object(pipe,'generated',generate),patch.object(pipe,'polled',timed):
            m=paced236.measured(dest,root)
        assert len(queued)==49 and min(queued)>=0
        m['toSendMs']=queued
        m['bytes']=SIZE
        return m


if __name__=='__main__':
    if not __debug__:raise SystemExit('Assertions required')
    before,out=map(Path,sys.argv[1:3])
    runs=[]
    for v in ['before','after','after','before']:
        progress(len(runs),4,'Eight options, 137 KiB, 22 prior trades · '+v)
        x=check(before if v=='before' else ROOT)
        assert x['seen']==x['sent']==49 and not x['gaps']
        x['build']=v
        runs.append(x)
        print(v,stats(x['handler_ms'][13:33]),stats(x['toSendMs'][13:33]),flush=True)
        out.write_text(json.dumps(runs,indent=2)+'\n',encoding='utf8')
    progress(4,4,'196/196 generated states · 8 accounts per trial')
