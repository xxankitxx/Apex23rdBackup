import sys; sys.path.insert(0,'D:/ApexOptions/research/sweet50'); import bench, time
from multiprocessing import Pool
if __name__=="__main__":
    path=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); P=bench.load(); D=P['days']; M=bench.mechs(path); Z=[]; print(len(M),'variants')
    with Pool(2) as p:
        for i,r in p.imap_unordered(bench._one,[(path,i,'open') for i in range(a,min(b,len(M)))]):
            if isinstance(r,str): print(M[i]['name'],'ERROR',r); continue
            Z.append((bench.stat(r),M[i]['name'],bench.stat(r,D[:15])['score'],bench.stat(r,D[15:])['score'])); print(bench.line(Z[-1][1],Z[-1][0]).replace("  ",""),f"| {Z[-1][2]:+.2f} {Z[-1][3]:+.2f}",flush=True)
