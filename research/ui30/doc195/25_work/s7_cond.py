"""Agent 25, agent 06's table by my own route: ledger prices from the exported table, best bid from the quote archive, my own fee formula."""
import sys; sys.path.insert(0,'D:/ApexOptions/research/ui30/doc195/25_work'); import hdr
import math, time, sys, numpy as np, pandas as pd; T0=time.time()
sys.stdout.reconfigure(encoding='utf-8')
def fee(q,v,buy,d): return 1.18*(20*math.ceil(q/(3510 if d<"2026-11-02" else 1755))+v*.0003563)+v*(.00003 if buy else .0015)
C=pd.read_pickle('cols.pkl.gz'); C['session']=C.session.astype(str); C['key']=C.key.astype(str); C['book']=C.book.astype(str)
B={'apex_edge':'Pullback','spot_orb45':'Opening range','noise_brk':'Breakout','ts_c20_9y':'Leader','random_entry':'Compare random'}
C=C[C.book.isin(B)|(C.book=='conductor')].copy(); C=C[C.book=='conductor']; C['end']=C.t_out.where(C.t_out.notna(),C.t_in+C.hold_s); Z="D:/ApexOptions/research/books25dec/px/"; R=[]
lo,hi=int(sys.argv[1]),int(sys.argv[2])
for d,X in list(C.groupby("session"))[lo:hi]:
    z=np.load(Z+d+".npz",allow_pickle=False); K={k:i for i,k in enumerate(map(str,z["keys"]))}; A=z["a"]; G=z["age"]; base=int(z["base"])
    for r in X.itertuples():
        tf=str(r.true_fill)=='True'; p=float(r.fill_entry) if tf else float(r.entry); s=float(r.fill_exit) if tf else float(r.exit); q=float(r.qty)
        res=float(r.net_rs) if tf else (s-p)*q-fee(q,p*q,1,d)-fee(q,s*q,0,d); k=K.get(r.key); hi=best=None
        if k is not None:
            i=int(np.floor(r.t_in-base)); j=int(np.floor(r.end-base)); w=np.round(A[k,i+1:j].astype(float),2); g=G[k,i+1:j]
            l,b,bq,a,aq=w.T if len(w) else (np.array([]),)*5
            ok=(g==0)&(b>0)&(a>=b)&(bq>0)&(aq>0)&(a<=b*1.05) if len(w) else np.array([],bool)
            if ok.any(): hi=100*(b[ok].max()/p-1); y=b[ok]; v=y*q; best=((y-p)*q-fee(q,p*q,1,d)-1.18*(20*math.ceil(q/(3510 if d<'2026-11-02' else 1755))+v*.0003563)-v*.0015).max()
        R.append((r.book,d,r.t_in,res,hi,best))
    del A,G,z; print(d,len(R),round(time.time()-T0,1),flush=True)
D=pd.DataFrame(R,columns="book day t res hi best".split()); D.to_pickle(f"cond_{lo}.pkl"); print(len(D)); sys.exit()
for b,n in B.items():
    x=D[D.book==b]; s=x[x.hi.notna()]; print(f"{n:16s} trades {len(x)} lost {(x.res<0).sum()} | quoted {len(s)} | 5 % up on the bid {(s.hi.round(5)>=5).sum()} of these lost {((s.hi.round(5)>=5)&(s.res<0)).sum()} | losers never above cost {((s.best<=0)&(s.res<0)).sum()} | days {x.day.nunique()} | sum {x.res.sum():,.0f}")
U=D.drop_duplicates(['book','day','t']); print('rows',len(D))
