import pandas as pd,numpy as np,io,sys
R='D:/ApexOptions/research/loss30/agents/'
def rd(a):
    f=f'{R}{a}_work/rules.csv'; ty={k:str for k in('idea','setting','book')}
    if a=='20':
        t=open(f,encoding='utf8').read().splitlines(); d=pd.read_csv(io.StringIO('\n'.join(x[1:-1] if x[:1]=='"' and x[-1:]=='"' and i==0 else x for i,x in enumerate(t))),dtype=ty)
    else: d=pd.read_csv(f,dtype=ty)
    d.columns=['idea','setting','book','day','old','new','ch']; d[['idea','setting','book']]=d[['idea','setting','book']].fillna('-'); d['ag']=a; return d
A=[f'{i:02d}' for i in range(1,29)]
if __name__=='__main__':
    sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L
    F=L.facts()[['day','book','cost']]; DF=(np.expm1(np.log1p(F.cost.clip(lower=-99)/100).groupby([F.book,F.day]).sum())*100).unstack()
    DF.to_pickle(R+'29_work/daily.pkl'); T3=set(L.L30)
    for a in A:
        d=rd(a); print(a); q=d[d.day.isin(T3)]; g=q.groupby(['idea','setting','book']); n=g.size(); 
        inb=q.book.isin(DF.index); m=q[inb]; ex=np.array([DF.at[b,x] if x in DF.columns else np.nan for b,x in zip(m.book,m.day)]); ex=np.nan_to_num(ex); e=np.abs(ex-m.old.values)
        s=n[n<30]; inc=len(s); tr=0;tot=0
        for (i,st,b),k in list(s.items())[:150]:
            if b in DF.index:
                have=set(q[(q.idea==i)&(q.setting==st)&(q.book==b)].day); mis=[x for x in T3 if x not in have]; tot+=len(mis); tr+=int(DF.loc[b].reindex(mis).notna().sum())
        print('  L30 settings',len(n),'incomplete',inc,'| missing days checked',tot,'of which the book traded',tr,'| rows on known books %.0f%%'%(100*inb.mean()),'old off by median %.2f, >1pt %.0f%%'%(np.nanmedian(e) if len(e) else -1,100*np.nanmean(e>1) if len(e) else -1),'| ch=0 rows with change',int(((q.ch==0)&((q.new-q.old).abs()>.01)).sum()),'| unknown books',list(q[~inb].book.unique())[:9])
