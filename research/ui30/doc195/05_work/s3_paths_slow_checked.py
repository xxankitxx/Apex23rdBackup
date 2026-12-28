# every different trade of every book: the asks in its first minute, from the one-second archive. Own code, written from the document's words.
import os,sys; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,math,time
import numpy as np, pandas as pd
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/05_work/'; T0=time.time()
part=int(sys.argv[1]); of=int(sys.argv[2])
d=pd.read_pickle(W+'ledger.pkl.gz')
for k in ('t_in','t_out','hold_s','qty','paid_per_unit','sold_per_unit','net_rs','entry_ask','entry_bid','exit_bid'): d[k]=pd.to_numeric(d[k],errors='coerce')
d['end']=d.t_out.where(d.t_out.notna(),d.t_in+d.hold_s)
d['tf']=d.true_fill.astype(str).eq('True'); d['gp']=d.gap.astype(str).eq('True')
def fee(v,q,day,buy):
    n=math.ceil(q/(3510 if day<'2026-11-02' else 1755)); return 1.18*(20*n+.0003563*v)+v*(.00003 if buy else .0015)
files=sorted(glob.glob(R+'research/books25dec/px/20*.npz'))[part::of]; out=[]
for f in files:
    day=os.path.basename(f)[:10]; z=np.load(f); keys=[str(k) for k in z['keys']]; A=z['a']; age=z['age']; base=int(z['base']); pos={k:n for n,k in enumerate(keys)}
    x=d[d.session==day]
    # the same trade in several books once
    g=x.groupby(['key','t_in','end','paid_per_unit','sold_per_unit','qty','tf'],dropna=False)
    cache={}
    for (key,ti,to,p,s,q,tf),r in g:
        rec=dict(session=day,key=key,t_in=ti,end=to,paid=p,sold=s,qty=q,tf=tf,gap=bool(r.gp.any()),books='|'.join(sorted(set(r.book))),n_books=len(r),acct=bool(r.acct.any()),
                 rr=r.rr.iloc[0],src=str(r.src.iloc[0]),entry_ask=r.entry_ask.iloc[0],entry_bid=r.entry_bid.iloc[0],exit_bid=r.exit_bid.iloc[0],reason=r.reason.iloc[0],time_in=r.time_in.iloc[0])
        if not(np.isfinite(ti) and np.isfinite(to) and p>0 and s>0 and q>0): continue
        rec['net']=float(r.net_rs.iloc[0]) if tf else (s-p)*q-fee(p*q,q,day,True)-fee(s*q,q,day,False)
        ea,xb=rec['entry_ask'],rec['exit_bid']
        rec['net_real']=rec['net'] if tf else ((xb-ea)*q-fee(ea*q,q,day,True)-fee(xb*q,q,day,False) if ea>0 and xb>0 else np.nan)
        if key in pos:
            if key not in cache:
                v=np.round(A[pos[key]].astype(float),2); la,b,bq,a,aq=v.T
                ok=(age[pos[key]]==0)&np.isfinite(v).all(1)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=1.05*b); cache[key]=(la,b,bq,a,aq,ok)
            la,b,bq,a,aq,ok=cache[key]; i=int(math.floor(ti))-base; j=int(math.floor(to))-base
            sec=np.arange(i+1,j); sec=sec[(sec>=0)&(sec<len(ok))]; u=sec[ok[sec]]; n=max(0,j-i-1)
            rec.update(n=len(u),inside=n,near=100*(la[i]/p-1) if 0<=i<len(la) else np.nan,ask_sec=a[i] if 0<=i<len(la) else np.nan)
            if len(u):
                t=u+base+1-ti; edges=np.r_[i,u,j]; rec.update(share=len(u)/n,hole=int(np.diff(edges).max()-1),first=t[0],high=100*(b[u].max()/p-1))
                for h in (30,60,120):
                    w=u[t<=h]; sz=w[aq[w]>=q]
                    rec[f'n{h}']=len(w); rec[f'ns{h}']=len(sz); rec[f'low{h}']=a[w].min() if len(w) else np.nan; rec[f'lows{h}']=a[sz].min() if len(sz) else np.nan
                    if h==60:
                        ch=sz[a[sz]<p-.001]
                        if len(ch): rec.update(t_cheap=ch[0]+base+1-ti,t_low=sz[np.argmin(a[sz])]+base+1-ti,peak_before=100*(b[u[u<ch[0]]].max()/p-1) if (u<ch[0]).any() else np.nan)
        out.append(rec)
    del A,z
o=pd.DataFrame(out); o.to_pickle(W+f'paths_{part}.pkl.gz'); print(part,len(files),'days',len(o),'different trades',round(time.time()-T0,1),'s')
