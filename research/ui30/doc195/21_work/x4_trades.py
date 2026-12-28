"""Every different purchase in the 46 ledgers (day, contract, second): first moment 5 to 20 minutes on, still inside the trade, with the index about 20 / 40 points away."""
import sys,time
from x2_sample import *
import pandas as pd
P=pickle.load(open('state.pkl','rb'));c=P['col'];G_='purch.pkl'
if not os.path.exists(G_):
    T_=pd.read_csv('D:/ApexOptions/research/books25dec/trades.csv',usecols=['day','book','rr','strike','expiry','t_in','t_out']);n0=len(T_)
    T_=T_[T_.t_in.notna()&T_.t_out.notna()&(T_.t_out>T_.t_in)];n2=len(T_);T_['pair']=T_.book.isin(['apex_edge','spot_orb45']);T_['acct']=T_.book.eq('conductor');T_['sec']=T_.t_in.round().astype(np.int64)
    g=T_.groupby(['day','rr','strike','expiry','sec']).agg(t_in=('t_in','min'),t_out=('t_out','max'),books=('book','nunique'),pair=('pair','max'),acct=('acct','max')).reset_index();g.to_pickle(G_)
    print('ledger rows',n0,'| with purchase and sale times',n2,'| different purchases',len(g),'| of the pair',int(g.pair.sum()),'| of the account',int(g.acct.sum()),flush=True)
g=pd.read_pickle(G_);f='trades_x.pkl';o=pickle.load(open(f,'rb')) if os.path.exists(f) else {};t0=time.time()
for d in P['days']:
    if d in o:continue
    if time.time()-t0>32:print('more');break
    K,Q,mid,exp,F,S,Fs,T,t=load(d,'engine' if d in P.get('lab_fwd',{}) else 'lab');FL=load(d)[6] if d in P.get('lab_fwd',{}) else Fs;R=P['R'][d];R=R[R[:,2]==0];q=g[g.day==d];n=len(q)
    i=np.ceil((q.t_in.values-t[0])/5).astype(int);e=np.floor((q.t_out.values-t[0])/5).astype(int);k=q.strike.values.astype(float);rr=(q.rr.values=='PE').astype(int);j=np.searchsorted(K,k);jj=np.minimum(j,len(K)-1)
    ok=(q.expiry.values==exp)&(i>=0)&(i<N-60)&(K[jj]==k);ii=np.clip(i,0,N-1);call=rr==0;p=mid[ii,jj,rr];cs=K[jj]>=Fs[ii]
    csl=K[jj]>=FL[ii];voL=iv(np.where(csl,mid[ii,jj,0],mid[ii,jj,1]),FL[ii],K[jj],T[ii],csl);v=iv(p,Fs[ii],K[jj],T[ii],call);vo=iv(np.where(cs,mid[ii,jj,0],mid[ii,jj,1]),Fs[ii],K[jj],T[ii],cs);ok&=np.isfinite(v)&np.isfinite(vo)&np.isfinite(S[ii])
    vv=np.where(np.isfinite(v),v,.1);gr=greeks.greeks(np.where(np.isfinite(Fs[ii]),Fs[ii],25000.),K[jj],T[ii],vv,call);mn=np.clip((ii-60)//12,0,344);pm=R[:,0].astype(int);a=R[np.clip(np.searchsorted(pm,mn),0,len(pm)-1)]
    kc={};rows=[]
    for z0 in np.where(ok)[0]:
        i0=ii[z0];w0=np.arange(i0+60,min(i0+240,e[z0],4379)+1)
        if not len(w0):continue
        x=np.abs(S[w0]-S[i0]);good=np.isfinite(x)&np.isfinite(mid[w0,jj[z0],rr[z0]])&np.isfinite(Fs[w0])
        for lab,lo,up in (('20',15,25),('40',35,45),('still',0,5)):
            m=good&(x>=lo)&(x<=up)
            if lab=='still':m&=w0==i0+120
            if not m.any():continue
            z=w0[np.argmax(m)];h=i0//12
            if h not in kc:kc[h]=CK.k_ts(datetime.fromtimestamp(t[i0],config.IST),exp,T[i0])[0]
            b,k_=Q[i0,jj[z0],rr[z0]];b1,k1=Q[z,jj[z0],rr[z0]]
            rows.append((dict(zip(('20','40','still'),(20,40,0)))[lab],i0,z,rr[z0],k[z0],d==exp,p[z0],b,k_,S[i0],F[i0],Fs[i0],T[i0],kc[h],v[z0],vo[z0],*[float(np.ravel(gr[y])[z0]) for y in ('delta','gamma','theta_min','vega')],a[z0,c.index('beta')],a[z0,c.index('drift')],(z-i0)/12.,mid[z,jj[z0],rr[z0]],b1,k1,S[z],F[z],Fs[z],q.pair.values[z0],q.acct.values[z0],q.books.values[z0],FL[i0],voL[z0] if np.isfinite(voL[z0]) else vo[z0]))
    o[d]=dict(rows=np.array(rows,float),skip=int((~ok).sum()),n=n);print(d,n,'purchases',len(rows),'rows',round(time.time()-t0,1),flush=True)
else:print('ALL DONE')
pickle.dump(o,open(f,'wb'));print(len(o),'days',sum(len(v['rows']) for v in o.values()),'rows; purchases',sum(v['n'] for v in o.values()),'left out',sum(v['skip'] for v in o.values()))
