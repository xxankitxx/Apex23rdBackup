import pandas as pd,numpy as np,glob,sys
W='D:/ApexOptions/research/loss30/agents/27_work/'; pd.set_option('display.width',300,'display.max_rows',900,'display.max_columns',40)
g=lambda pre,src,ps:pd.concat([pd.read_pickle(W+f'{pre}_{src}{p}.pkl') for p in ps],ignore_index=True)
Dt,D2=g('day','tape',range(3)),g('day','two',range(5)); Tt,T2=g('tr','tape',range(3)),g('tr','two',range(5))
AD=sorted(Dt.day.unique()); L30=AD[-30:];E16=AD[:-30]; T2D=sorted(D2.day.unique()); print(len(AD),len(T2D))
P={'odd':L30[::2],'even':L30[1::2],'last30':L30,'early':E16,'two':T2D,'two_a':T2D[:len(T2D)//2],'two_b':T2D[len(T2D)//2:]}
out=[];rng=np.random.default_rng(1)
rk=Dt[Dt.kind=='rand'].groupby(['book','idea','x','day']).pct.mean(); rk2=D2[D2.kind=='rand'].groupby(['book','idea','x','day']).pct.mean()
for (b,i,x),v in Dt[Dt.kind=='real'].groupby(['book','idea','x']):
    q=v[v.draw==0].set_index('day'); w=D2[(D2.book==b)&(D2.idea==i)&(D2.x==x)&(D2.kind=='real')].set_index('day'); r=dict(book=b,idea=i,x=x)
    t=Tt[(Tt.book==b)&(Tt.idea==i)&(Tt.x==x)]; t=t[t.day.isin(L30)]; r.update(n=int(t.lots.gt(0).sum()),lost=int((t.rs_lot<=0).sum()),nofund=int((t.lots==0).sum()),miss=int(q.miss.sum()),rs=t.rs_lot.mean(),wtr=t.rs_lot.min(),money=t.money.mean()*65)
    for p,ds in P.items():
        s=w if p.startswith('two') else q
        if p.startswith('two') and not len(w): continue
        a=s.pct.reindex(ds).fillna(0).values; o=s.old_pct.reindex(ds).fillna(0).values if i!='0' else a; r[p]=a.mean(); r['g_'+p]=(a-o).mean()
        sh=a.std()/max(o.std(),1e-9); r['x_'+p]=(a-sh*o).mean()
        m=(rk2 if p.startswith('two') else rk); m=m.loc[(b,i,x)].reindex(ds).fillna(0).values; r['r_'+p]=a.mean()-m.mean()
        if p in('last30','two','early'): r['ld_'+p]=int((a<0).sum()); r['worst_'+p]=a.min(); r['wb_'+p]=(a.sum()-a.max())/(len(a)-1)
        if p in('two','last30'): bs=a[rng.integers(0,len(a),(2000,len(a)))].mean(1); r['ci_'+p]='%.1f/%.1f'%(np.percentile(bs,5),np.percentile(bs,95))
    r['kind']=q.pct_kind.reindex(L30).fillna(0).mean(); 
    for dl in (2,5): r[f'd{dl}']=v[v.draw==dl].set_index('day').pct.reindex(L30).fillna(0).mean()
    if len(w): t=T2[(T2.book==b)&(T2.idea==i)&(T2.x==x)]; r.update(n2=int(t.lots.gt(0).sum()),lost2=int((t.rs_lot<=0).sum()),rs2=t.rs_lot.mean(),wtr2=t.rs_lot.min(),miss2=float(w.miss.sum()/(w.miss.sum()+len(t))))
    two=len(w)>0; ch=n30=r['n']; c1=all(r['g_'+p]>0 for p in('odd','even','early'))and(not two or r['g_two']>0); c2=r['last30']>0 and r['early']>0 and(not two or r['two']>0); c3=r['wb_last30']>0; c4=r['r_last30']>0 and r['x_last30']>0 and(not two or(r['r_two']>0 and r['x_two']>0)); c5=n30>=30 and t.day.nunique()>=15
    r.update(better=c1,above0=c2,nobest=c3,controls=c4,enough=c5,verdict='-' if i=='0' else 'HOLDS' if all((c1,c2,c3,c4,c5)) and two else 'LEAD' if c2 and c3 and c4 else 'FAILS'); out.append(r)
R=pd.DataFrame(out); R.to_pickle(W+'rep.pkl')
main=['book','idea','x','n','lost','nofund','miss','rs','money','last30','ci_last30','g_odd','g_even','g_early','early','x_last30','r_last30','wb_last30','ld_last30','worst_last30','kind','d2','d5','two','ci_two','g_two','x_two','r_two','n2','lost2','rs2','miss2','verdict']
print(R[main].round(1).to_string()); print(R[R.idea!='0'].verdict.value_counts())
a=Dt[(Dt.kind=='real')&(Dt.draw==0)&(Dt.idea!='0')]; b=D2[(D2.kind=='real')&(D2.idea!='0')]
c=pd.concat([a,b]); c['setting']=c.x; c=c.rename(columns=dict(old_pct='old_day_pct',pct='new_day_pct',n='changed_trades'))[['idea','setting','book','day','old_day_pct','new_day_pct','changed_trades']]; c.old_day_pct=c.old_day_pct.fillna(0); c.round(2).to_csv(W+'rules.csv',index=False); print(len(c))
