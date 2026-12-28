import sys, time, json, os, cProfile, pstats, io, threading; sys.path.insert(0, "D:/ApexOptions")
from apex import preview_server as P
class T(P.Session):
    def __init__(self):
        import tempfile
        self.port=8846; self.root=tempfile.mkdtemp(prefix="apex_sample_"); self.s=None; self.ready=threading.Event(); self.fault=None; self.halt=threading.Event()
        self.text,self.ticks,self.items,self.version,self.f="{}","{}",[],0,{}; self.obs=P.Observer(self.root,8846)
x=T(); t=time.time(); x.s=s=P.Sample(); print('Sample', round(time.time()-t,1))
def go(a,b):
    for i in range(a,b): x._publish(s.m.t0+i+.5,0,full=i%5==0)
go(3600,3610)
pr=cProfile.Profile(); t=time.time(); pr.enable(); go(3610,3640); pr.disable(); print('per step ms', round((time.time()-t)/30*1000))
o=io.StringIO(); pstats.Stats(pr,stream=o).sort_stats('tottime').print_stats(16); print('\n'.join(l[:120] for l in o.getvalue().splitlines()[6:26]))
o=io.StringIO(); pstats.Stats(pr,stream=o).sort_stats('cumulative').print_stats(22); print('\n'.join(l[:120] for l in o.getvalue().splitlines()[6:32]))
x.halt.set(); x.obs.stop(); import shutil; time.sleep(.5); shutil.rmtree(x.root, ignore_errors=True)
