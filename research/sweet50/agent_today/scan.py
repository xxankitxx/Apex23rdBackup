import sys, importlib, time, os
sys.path[:0]=['D:/ApexOptions/research/sweet50','D:/ApexOptions/research/sweet50/agent_today']
import bench
def one(a):
    mod,i,b=a; M=importlib.import_module(mod).C; n,rule=M[i][0],M[i][1]
    from core import policy
    try: return n,b,bench.run(policy(rule,b))
    except Exception as e:
        import traceback; return n,b,traceback.format_exc()
if __name__=='__main__':
    from multiprocessing import Pool
    mod=sys.argv[1]; M=importlib.import_module(mod).C; days=bench.load()['days']; t=time.time()
    J=[(mod,i,b) for i in range(len(M)) for b in ('first','none')]; Z=[]
    with Pool(2) as P:
        for n,b,r in P.imap_unordered(one,J):
            if isinstance(r,str): print(n,b,'ERROR',r[-400:]); continue
            Z.append((bench.stat(r),f'{n} [{b}]',bench.stat(r,days[:15])['score'],bench.stat(r,days[15:])['score']))
    open('D:/ApexOptions/research/sweet50/agent_today/count.txt','a').write(f'{mod} {len(J)}\n')
    for s,n,a,b in sorted(Z,key=lambda z:-z[0]['score']): print(bench.line(n,s).replace('| Rs lakh','|'),f'| {a:+.2f} {b:+.2f}')
    print(round(time.time()-t),'s')
