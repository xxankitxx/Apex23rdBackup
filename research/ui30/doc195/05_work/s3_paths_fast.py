# same rules as s3_paths.py (written before any result was seen), plain Python instead of table slices, so each part stays under a minute
import os,sys; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import glob,math,time
import numpy as np, pandas as pd
R='D:/ApexOptions/'; W=R+'research/ui30/doc195/05_work/'; T0=time.time()
part=int(sys.argv[1]); of=int(sys.argv[2]); tag=sys.argv[3] if len(sys.argv)>3 else 'f'
files=sorted(glob.glob(R+'research/books25dec/px/20*.npz'))[part::of]; days=[os.path.basename(f)[:10] for f in files]
d=pd.read_pickle(W+'ledger.pkl.gz'); d=d[d.session.isin(days)].copy()
for k in ('t_in','t_out','hold_s','qty','paid_per_unit','sold_per_unit','net_rs','entry_ask','entry_bid','exit_bid'): d[k]=pd.to_numeric(d[k],errors='coerce')
d['end']=d.t_out.where(d.t_out.notna(),d.t_in+d.hold_s)
d['tf']=d.true_fill.astype(str).eq('True'); d['gp']=d.gap.astype(str).eq('True')
def fee(v,q,day,buy):
    n=math.ceil(q/(3510 if day<'2026-11-02' else 1755)); return 1.18*(20*n+.0003563*v)+v*(.00003 if buy else .0015)
cols='session key t_in end paid_per_unit sold_per_unit qty tf gp book acct rr src entry_ask entry_bid exit_bid reason time_in net_rs'.split()
by={}
for r in d[cols].itertuples(index=False,name='R'):
    by.setdefault(r.session,{}).setdefault((r.key,r.t_in,r.end,r.paid_per_unit,r.sold_per_unit,r.qty,r.tf),[]).append(r)
out=[]
for f,day in zip(files,days):
    z=np.load(f); pos={str(k):n for n,k in enumerate(z['keys'])}; A=z['a']; age=z['age']; base=int(z['base']); cache={}
    for (key,ti,to,p,s,q,tf),rr in by.get(day,{}).items():
        if not(math.isfinite(ti) and math.isfinite(to) and p>0 and s>0 and q>0): continue
        r=rr[0]; ea,xb=r.entry_ask,r.exit_bid
        rec=dict(session=day,key=key,t_in=ti,end=to,paid=p,sold=s,qty=q,tf=tf,gap=any(x.gp for x in rr),books='|'.join(sorted({x.book for x in rr})),n_books=len(rr),acct=any(x.acct for x in rr),
                 rr=r.rr,src=str(r.src),entry_ask=ea,entry_bid=r.entry_bid,exit_bid=xb,reason=r.reason,time_in=r.time_in)
        rec['net']=float(r.net_rs) if tf else (s-p)*q-fee(p*q,q,day,True)-fee(s*q,q,day,False)
        rec['net_real']=rec['net'] if tf else ((xb-ea)*q-fee(ea*q,q,day,True)-fee(xb*q,q,day,False) if ea>0 and xb>0 else np.nan)
        if key in pos:
            if key not in cache:
                v=np.round(A[pos[key]].astype(float),2); la,b,bq,a,aq=v.T
                ok=(age[pos[key]]==0)&np.isfinite(v).all(1)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=1.05*b); cache[key]=(la,b,bq,a,aq,ok)
            la,b,bq,a,aq,ok=cache[key]; i=int(math.floor(ti))-base; j=int(math.floor(to))-base
            sec=np.arange(max(i+1,0),min(j,len(ok))); u=sec[ok[sec]] if len(sec) else sec; n=max(0,j-i-1)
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
    del A,age,cache,z
o=pd.DataFrame(out); o.to_pickle(W+f'{tag}_{part}.pkl.gz'); print(part,len(files),'days',len(o),'different trades',round(time.time()-T0,1),'s')
