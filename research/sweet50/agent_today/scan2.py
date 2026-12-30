import sys, importlib, time
sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_today']
import bench
def one(a):
    mod,i=a; n,mk=importlib.import_module(mod).C[i]
    try: return n,bench.run(mk)
    except Exception as e:
        import traceback; return n,traceback.format_exc()
if __name__=='__main__':
    from multiprocessing import Pool
    mod=sys.argv[1]; M=importlib.import_module(mod).C; print(len(M)); days=bench.load()['days']; t=time.time(); Z=[]
    with Pool(2) as P:
        for n,r in P.imap_unordered(one,[(mod,i) for i in range(*map(int,sys.argv[2:4])) if i<len(M)]):
            if isinstance(r,str): print(n,'ERROR',r[-400:]); continue
            z=(bench.stat(r),n,bench.stat(r,days[:15])['score'],bench.stat(r,days[15:])['score']); Z.append(z); print(bench.line(n,z[0]).replace('| Rs lakh','|'),f'| {z[2]:+.2f} {z[3]:+.2f}',flush=True)
    open('D:/ApexOptions/research/sweet50/agent_today/count.txt','a').write(f'{mod} {len(Z)}\n')
    print(round(time.time()-t),'s')
