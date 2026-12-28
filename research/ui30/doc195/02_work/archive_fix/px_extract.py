"""Every option any book bought, one row a second from the recorded tapes, whole session. Read only on data/."""
import csv,ctypes,glob,gzip,json,os,re,sys,time,zlib
from multiprocessing import Pool
import numpy as np
R='D:/ApexOptions/';H=R+'research/books25dec/';SPOT='NIFTY|SPOT';N=24600        # 09:00:00 to 15:50:00
def parts(day):
    g=glob.glob(R+f'data/ticks/{day}*.jsonl.gz')
    def o(p):
        m=re.search(r'\.p(\d+)\.jsonl',p); return int(m.group(1)) if m else 1
    return sorted(g,key=o)
def f(x):
    try: return float(x)
    except Exception: return float('nan')
def day_(a):
    day,want=a; out=H+f'px/{day}.npz'
    if os.path.exists(out): return day+' already there'
    try: ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
    except Exception: pass
    want=list(want)+[SPOT]; ix={k:i for i,k in enumerate(want)}; A=np.full((len(want),N,5),np.nan,np.float32); new=np.zeros((len(want),N),bool); old={}; t0=time.time(); notes=[]; miss=None
    y,m,d=map(int,day.split('-')); import calendar; base=calendar.timegm((y,m,d,9,0,0))-19800
    for p in parts(day):
        tok={}; rx=None
        try:
            with gzip.open(p,'rb') as fh:
                for line in fh:
                    if line.startswith(b'{"k":"reg"'):
                        r=json.loads(line); tok={it['token']:(it['key'],it.get('seg','fo')) for it in r['d'] if it.get('key') in ix and it.get('token')}
                        have={k for k,_ in tok.values()}; miss=(set(want)-have) if miss is None else miss-have
                        rx=re.compile(b'"d":\\["(?:'+b'|'.join(re.escape(t.encode()) for t in tok)+b')"') if tok else None; continue
                    if rx is None or not rx.search(line): continue
                    try: r=json.loads(line)
                    except Exception: continue
                    v=r.get('d')
                    if r.get('k')!='p' or not isinstance(v,list): continue
                    key,seg=tok.get(v[0],(None,None))
                    if key is None or (seg=='fo' and len(v)!=23) or (seg=='eq' and len(v)!=21): continue
                    s=int(r['t'])//1000000000-base
                    if 0<=s<N:
                        w=A[ix[key],s]; l=f(v[2])
                        if l>0: w[0]=l
                        w[1:]=(f(v[6]),f(v[7]),f(v[8]),f(v[9]))
                        # a price-only packet repeats the old bid, ask, sizes and day quantity: it does not make the quote new
                        z=tuple(v[6:10])+((v[14],) if len(v)==23 else ())
                        if old.get(key)!=z: old[key]=z; new[ix[key],s]=True
        except (EOFError,OSError,zlib.error,gzip.BadGzipFile) as e: notes.append(os.path.basename(p)+' ends early')
    # carry the last quote forward; age = seconds since the last real packet
    seen=~np.isnan(A[:,:,1])|~np.isnan(A[:,:,0]); idx=np.where(seen,np.arange(N),-1); idx=np.maximum.accumulate(idx,1); age=np.where(idx<0,np.nan,np.arange(N)-idx).astype(np.float32)
    j=np.maximum.accumulate(np.where(new,np.arange(N),-1),1); qage=np.where(j<0,np.nan,np.arange(N)-j).astype(np.float32)   # seconds since the bid / ask itself was new
    for c in range(5):
        ok=~np.isnan(A[:,:,c]); j=np.maximum.accumulate(np.where(ok,np.arange(N),-1),1); B=np.take_along_axis(A[:,:,c],np.maximum(j,0),1); B[j<0]=np.nan; A[:,:,c]=B
    np.savez_compressed(out,keys=np.array(want),a=A,age=age,qage=qage,base=base)
    return f"{day} keys {len(want)} missing {sorted(miss or [])[:4]} n_missing {len(miss or [])} covered {seen.any(1).sum()} {time.time()-t0:.0f}s {notes}"
if __name__=='__main__':
    W={}
    for r in csv.DictReader(open(H+'trades.csv',encoding='utf-8')):
        W.setdefault(r['day'],set()).add(f"NIFTY|OPT|{r['expiry']}|{int(float(r['strike']))}|{r['rr']}")
    todo=[(d,sorted(k)) for d,k in sorted(W.items()) if parts(d)]
    if sys.argv[1:]: todo=[x for x in todo if x[0] in sys.argv[1:]]
    print(len(todo),'days; no tape:',[d for d in W if not parts(d)],flush=True)
    with Pool(5) as p:
        for x in p.imap_unordered(day_,todo[::-1]): print(x,flush=True)
    print('DONE',flush=True)
