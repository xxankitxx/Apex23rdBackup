import sys; H="D:/ApexOptions/research/sweet50/"; sys.path[:0]=[H,H+"agent_brakes"]
import bench as B
from multiprocessing import Pool
def one(a):
    import importlib; f,i=a; m=importlib.import_module(f); n,mk=m.T[i]
    r=B.run(mk); D=B.load()["days"]; return n,B.stat(r),B.stat(r,D[:15])["score"],B.stat(r,D[15:])["score"]
if __name__=="__main__":
    f=sys.argv[1]; import importlib; T=importlib.import_module(f).T; lo,hi=(int(x) for x in (sys.argv[2:4] or (0,999)))
    with Pool(2) as P: R=P.map(one,[(f,i) for i in range(lo,min(hi,len(T)))],chunksize=4)
    for n,s,a,b in sorted(R,key=lambda z:-z[1]["score"]): print(f"{n[:46]:46} {s['score']:+5.2f} [{a:+.2f} {b:+.2f}] lost {s['lost']:3}/{s['n']:3} {s['rate']:2.0f}% days {s['dwon']:2}+ {s['dlost']:2}- q{s['quiet']:2} worst {s['worst']:+4.0f} Rs {s['money']:+5.2f} no3 {s['no3']:+5.2f}")
