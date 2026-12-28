from lib import *
A=pd.read_pickle('A.pkl'); A=A[A.day>='2026-11-12']; _,B=load(); G=index(B); E=pd.read_pickle('ev.pkl'); E=E[E.day>='2026-11-12']; rng=np.random.default_rng(7)
print('EXIT/FILL DIFFERENCES from the source book')
A['diff']=A.cost-A.bcost; 
x=A[A['diff'].abs()>.3]; print(len(x),'of',len(A)); 
print(x.groupby('book').agg(n=('diff','size'),worse=('diff',lambda v:(v<0).sum()),s=('diff','sum'),acc_lost_book_won=('cost',lambda v:0)).to_string())
f=A[(A.cost<=0)&(A.bcost>0)]; print('account lost, book won',len(f)); print(f[['book','day','src','rr','strike','cost','bcost','bin','t_in','bout','t_out','reason']].drop_duplicates(['day','src','t_in']).to_string())
f=x.drop_duplicates(['day','src','t_in','t_out']).sort_values('diff'); print(f[['book','day','src','rr','strike','cost','bcost','bin','t_in','bout','t_out','reason']].head(25).to_string()); print(f[['book','day','src','cost','bcost','reason']].tail(12).to_string())
s=E[E.event.isin(['entry','occupied','rule_block','lost_priority'])].copy()
s['i']=[find(G,r.day,r.book,r.key,r.t) for r in s.itertuples()]; print('matched',s.groupby('event').i.apply(lambda v:v.notna().mean()))
s=s[s.i.notna()]; s['i']=s.i.astype(int); s['cost']=B.cost.reindex(s.i).values; s['z']=B.t_out.reindex(s.i).values; s['a']=B.t_in.reindex(s.i).values; s['trade']=B.trade.reindex(s.i).values
s.to_pickle('sig.pkl')
print('\nREFUSED / MISSED per account; distinct book trades; luck = random chooser on own signals')
O=[]
for a,q in s.groupby('acct'):
    e=q[q.event=='entry'].drop_duplicates('i'); T=set(e.trade)
    r=q[(q.event=='rule_block')&~q.trade.isin(T)].drop_duplicates('trade'); o=q[(q.event=='occupied')&~q.trade.isin(T)&~q.trade.isin(r.trade)].drop_duplicates('trade')
    ds=sorted(set(A[A.book==a].day)|set(q.day)); p=len(e)/(len(e)+len(r)) if len(e) else 1
    u=q.sort_values('t').drop_duplicates('i'); D={d:list(zip(g.t.values,g.z.values,g.cost.values)) for d,g in u.groupby('day')}
    def sim(p,shuf=True):
        v=[];n=0;s_=0.
        for d in ds:
            L_=D.get(d,[]); free=-1;m=1.
            if shuf: L_=[(t+rng.random()*1.2,z,c) for t,z,c in L_]
            for t,z,c in sorted(L_):
                if t<free: continue
                if rng.random()>p: continue
                m*=1+c/100; free=z; n+=1; s_+=c
            v.append((m-1)*100)
        return np.mean(v),n,s_/max(n,1)
    M=np.array([sim(p) for _ in range(400)]); al=np.array([sim(1.) for _ in range(60)])
    act=A[A.book==a]; dv=money(act,ds).mean()
    O.append(dict(acct=a,days=len(ds),taken=len(act),lost=int((act.cost<=0).sum()),avg=act.cost.mean(),refused=len(r),ref_lost=int((r.cost<=0).sum()),ref_won=int((r.cost>0).sum()),ref_avg=r.cost.mean(),ref_big=int((r.cost>=15).sum()),ref_days=r.day.nunique(),busy=len(o),busy_lost=int((o.cost<=0).sum()),busy_avg=o.cost.mean(),day=dv,rand_mid=np.median(M[:,0]),rand_n=M[:,1].mean(),beats=(M[:,0]<dv).mean()*100,takeall=np.median(al[:,0])))
O=pd.DataFrame(O).round(2); O.to_csv('refused.csv',index=False); print(O.to_string(index=False))
z=s[(s.event=='rule_block')].drop_duplicates(['acct','trade']); z['w']=z.why.str.replace(r'[-+]?\d[\d.,]*','#',regex=True).str[:75]; y=z.groupby(['acct','w']).cost.agg(['size',lambda v:int((v<=0).sum()),'mean']).round(2); y=y[y['size']>=4]; print(y.to_string())
