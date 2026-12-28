import sys, time, json, cProfile, pstats, io; sys.path.insert(0, "D:/ApexOptions")
from apex import preview_server as P
s=P.Sample(); m=s.m
s.files(m.t0+3900.5); s.state(m.t0+3900.5)
def a():
    for i in range(3901,3916): s.state(m.t0+i+.5)
def b():
    for i in range(3901,3909): s.files(m.t0+i+.5)
for f,n in ((a,15),(b,8)):
    pr=cProfile.Profile(); t=time.time(); pr.enable(); f(); pr.disable(); print(f.__name__, round((time.time()-t)/n*1000),'ms each'); o=io.StringIO(); pstats.Stats(pr,stream=o).sort_stats('cumulative').print_stats(24); print('\n'.join(x[:150] for x in o.getvalue().splitlines()[6:34]))
