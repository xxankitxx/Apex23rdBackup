import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import sys,time,math,numpy as np,pandas as pd
R='D:/ApexOptions/'
T=pd.read_csv('trades.csv')
T['id']=T.session+'|'+T.key+'|'+T.t_in.round(1).astype(str)+'|'+T.end.round(1).astype(str)
who=T.groupby('id').who.agg(lambda s:'+'.join(sorted(set(s))))
T=T.sort_values(['id','selected'],ascending=[True,False]).drop_duplicates('id').set_index('id'); T['whos']=who
days=sorted(T.session.unique())
if len(sys.argv)>1: a,b=map(int,sys.argv[1:3]); days=days[a:b]
rows=[];chk=[]
rec=pd.read_csv('atm_minutes.csv')
for day in days:
    t0=time.time()
    z=np.load(R+f'research/books25dec/px/{day}.npz'); keys=list(map(str,z['keys'])); a=z['a']; age=z['age']; base=float(z['base'])
    i=keys.index('NIFTY|SPOT'); spot=a[i,:,0].astype(float)
    tr=T[T.session==day]
    # the weekly expiry the page's group belongs to = nearest expiry on or after the day
    exps=sorted({k.split('|')[2] for k in keys if '|OPT|' in k}); exps=[e for e in exps if e>=day]; w0=exps[0]
    ks={}
    for j,k in enumerate(keys):
        p=k.split('|')
        if len(p)==5 and p[2]==w0: ks.setdefault(int(float(p[3])),{})[p[4]]=j
    pair=sorted(k for k,v in ks.items() if 'CE' in v and 'PE' in v)
    N=len(spot); F=np.full(N,np.nan)
    if pair:
        P=np.array(pair); fw=np.full((len(P),N),np.nan)
        for q,k in enumerate(P):
            c,p=ks[k]['CE'],ks[k]['PE']
            def mid(j):
                b,s=a[j,:,1].astype(float),a[j,:,3].astype(float); m=(b+s)/2
                m[~((b>0)&(s>=b)&(s<=1.1*b+1)&(age[j]<=10))]=np.nan; return m
            fw[q]=k+mid(c)-mid(p)
        d=np.abs(P[:,None]-spot[None,:]); d=np.where(np.isfinite(fw),d,1e9); 
        n=np.minimum(2,np.isfinite(fw).sum(0)); order=np.argsort(d,0)[:2]
        v=np.take_along_axis(fw,order,0) if len(P)>1 else fw
        with np.errstate(all='ignore'):
            F=np.nanmean(v,0)
        far=np.take_along_axis(d,order,0)[0]; F[(np.abs(F-spot)>150)|(far>175)]=np.nan
    basis=F-spot; med=np.nanmedian(basis[900:]) if np.isfinite(basis[900:]).any() else np.nan
    # gaps in the parity series: the median basis of the last minutes that had one
    bs=pd.Series(basis).rolling(61,min_periods=5,center=False).median().ffill(limit=600).fillna(med)
    fwd=spot+bs.values
    A_s=np.round(spot/50)*50; A_f=np.round(fwd/50)*50
    r=rec[rec.day==day]
    if len(r):
        s=(r.t-base).astype(int).values; ok=(s>=960)&(s<N-600); s=s[ok]; m=r.atm.values[ok]
        s2=np.maximum(s-1,0)
        chk.append((day,len(m),np.mean(A_s[s2]==m),np.mean(A_f[s2]==m),med,np.isfinite(basis[900:23400]).mean()))
    for id_,x in tr.iterrows():
        k=float(x.strike); s0=int(math.ceil(x.t_in-base)); s1=int(math.floor(x.end-base)); s1=max(s0,min(s1,N-1)); sec=np.arange(s0,s1+1)
        out={}
        dirn=1 if x.rr=='CE' else -1
        for nm,A in (('spot',A_s),('fwd',A_f)):
            g=dirn*(A[sec]-k)/50.             # strikes in the money: +1 = 1 ITM ... group holds -1,0,1,2
            o=(g>2)|(g<-1); opp=(g>1)|(g<-2)  # the option of the other side at the same strike: group holds it when -g is in -1..2
            run=best=0
            for f in o:
                run=run+1 if f else 0; best=max(best,run)
            fo=np.argmax(o) if o.any() else -1
            out.update({nm+'_in':g[0],nm+'_out_s':int(o.sum()),nm+'_deep_s':int((g>2).sum()),nm+'_otm_s':int((g<-1).sum()),nm+'_opp_out_s':int(opp.sum()),
                        nm+'_first':int(fo),nm+'_longest':best,nm+'_end':g[-1],nm+'_maxg':g.max(),nm+'_ming':g.min(),nm+'_last_out':bool(o[-1])})
        j=keys.index(x.key) if x.key in keys else -1
        rows.append(dict(id=id_,who=x.whos,day=day,rr=x.rr,strike=k,same_expiry=x.expiry==w0,held_s=len(sec),paid=x.paid_per_unit,sold=x.sold_per_unit,res=x.outcome_rs,pct=x.outcome_pct,has_px=j>=0,**out))
    print(day,len(tr),w0,'pairs',len(pair),'basis %.1f'%med,'%.1fs'%(time.time()-t0),flush=True)
tag='_'.join(sys.argv[1:3]) if len(sys.argv)>1 else 'all'
pd.DataFrame(rows).to_csv(f'out_{tag}.csv',index=False)
pd.DataFrame(chk,columns=['day','n','agree_spot','agree_fwd','basis','share_parity']).to_csv(f'chk_{tag}.csv',index=False)
