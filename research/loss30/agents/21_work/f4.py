from lib21 import *
import pickle
G,fam,_=pd.read_pickle(W+'panel.pkl'); PR=('apex_edge','orb_right'); r=np.random.default_rng(1); L3=set(L.L30)
X=[b for b in fam if b not in PR and sum(len(G.get((b,d),())) for d in L.L30)>=5]+['random_entry']; rows=[]; dl=[]; chk=[]; real=[]
AC={b:[] for b in X}; ZZ={b:{} for b in X}
for d in L.ALL:
    D=L.B.day(d); B0=dayres(PR,G,d); g0=comp(B0); pb=[x[0] for x in G.get(('apex_edge',d),())]; f0=min(pb,default=10**9)
    for b in X:
        f=-1; o=[]
        for x in L.legs(b,d):
            a,z,c=x['a'],x['z'],x['cost']; k=D.ix.get(f"NIFTY|OPT|{x['expiry']}|{int(x['strike'])}|{x['rr']}"); 
            if k is not None and len(chk)<4000: chk.append((x['ask'],D.ask[k,min(a,24599)]))
            busy=any(q[2]<=a<q[3] for q in B0)
            if b in ('sq_expand','rev_fbreak','orbfade','noise_brk','RAW') and d in L3 and not busy and k is not None:
                S=D.spot; real.append(dict(book=b,day=d,t=f'{9+a//3600}:{a//60%60:02d}:{a%60:02d}',opt=f"{int(x['strike'])}{x['rr']}",ask=x['ask'],cost=c,how=x['how'],dear_n=x['dear_n'],prem60=x['prem60'],vs_avg10=x['vs_avg10'],pos10=x['pos10'],peak=x['peak_bid'],hold=x['hold_min'],n60=S[a]-S[a-60],ask30=(D.ask[k,min(a+30,24599)]/x['ask']-1)*100,ask120=(D.ask[k,min(a+120,24599)]/x['ask']-1)*100,reason=str(x['reason'])[:38]))
            if a<f or a<7200 or f0<=a or busy: continue
            nx=min([q[2] for q in B0 if q[2]>a],default=10**9)
            if nx<z and k is not None: c=(D.bid[k,nx+1]/x['ask']-1)*100-.30; z=nx
            o.append(c); f=z
        AC[b]+=[(d,c) for c in o]; m=(1+g0/100)*np.prod([1+c/100 for c in o]); ZZ[b][d]=(m-1)*100-g0; dl.append(('F1 filler quiet Pullback','from 11:00',b,d,round(g0,3),round((m-1)*100,3),len(o)))
    L.B.day.cache_clear()
c=np.array(chk,float); print('ask at my second equals the record in',round(np.nanmean(abs(c[:,0]-c[:,1])<=.051),2),'of',len(c),'| within 0.5 %',round(np.nanmean(abs(c[:,1]/c[:,0]-1)<.005),2))
for b in X:
    z=np.array([ZZ[b][d] for d in L.L30]); e=np.array([ZZ[b][d] for d in L.E16]); q=[v for d,v in AC[b] if d in L3]; rows.append((b,len(q),sum(np.array(q)<=0),len({d for d,_ in AC[b] if d in L3}),np.mean(q) if q else np.nan,z.mean(),z[::2].mean(),z[1::2].mean(),(z.sum()-z.max())/29,e.mean()))
pd.set_option('display.width',300); t=pd.DataFrame(rows,columns='book added lost days avg gain odd even nobest early'.split()).sort_values('gain',ascending=False).round(2); print(t.to_string()); u=t[t.book!='random_entry']; print('hurt',(u.gain<0).sum(),'helped',(u.gain>0).sum(),'mean',u.gain.mean(),'all added',int(u.added.sum()),'lost',int(u.lost.sum()),'avg',round((u.added*u.avg).sum()/u.added.sum(),2))
pd.DataFrame(dl,columns='idea,setting,book,day,old_day_pct,new_day_pct,changed_trades'.split(',')).query("book!='random_entry'").to_csv(W+'r_f4.csv',index=False)
R=pd.DataFrame(real).round(2)
for n,x in (('worst straight',R[R.how=='STRAIGHT']),('worst dear',R[(R.dear_n>=2)&(R.cost<0)]),('worst give-back',R[R.how=='UP_10'])): print('\n',n); print(x.nsmallest(5,'cost').to_string())
