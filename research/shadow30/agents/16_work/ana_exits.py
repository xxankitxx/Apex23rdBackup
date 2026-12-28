from sim import *
S=['E1_10','E1_30','E1_60','E2_20','E2_40','E2_none','E3_8','E3_15','E3_25','E4_2','E4_3','E4_4']
def walk(x,c):
    jc='own_j' if c=='own' else c+'_j'; keep=[];last=(None,-1)
    for n,d,i,j in zip(x.index,x.day.values,x.i.values,x[jc].values):
        if d!=last[0] or i>last[1]: keep.append(n); last=(d,j)
    return x.loc[keep,['day','i',c]].rename(columns={c:'v'})
def dayp(w,ds): return w.groupby('day').v.apply(lambda v:((1+v/100).prod()-1)*100).reindex(ds).fillna(0)
def lohi(z,n=2000):
    r=np.random.default_rng(1); m=[z[r.integers(0,len(z),len(z))].mean() for _ in range(n)]; return np.percentile(m,[5,95]).round(1)
if __name__=='__main__':
    rules=[]
    for ds,L in(('30',Q.L30),('early',Q.E16)):
        X=pd.read_pickle(W+f'X{ds}.pkl').sort_values(['day','i']).reset_index(drop=True); R=pd.read_pickle(W+f'R{ds}.pkl'); print('=====',ds,len(X))
        w8=X.fam.map(1/X.fam.value_counts())
        print('PER TRADE: setting | all entries avg, families weighted equally, day-mean range | random entries avg | winners(own>0) that now lose, losers that now win | families better than own exit')
        for s in ['own']+S:
            v=X[s]; fm=X.groupby('fam')[s].mean(); fo=X.groupby('fam').own.mean(); n=X.fam.value_counts(); ok=n[n>=20].index
            dm=X.groupby('day')[s].mean().reindex(L).dropna().values
            print(f"{s:8} {v.mean():+.2f} fam {fm[ok].mean():+.2f} day {dm.mean():+.2f} {lohi(dm)} losing days {(dm<0).sum()} | rnd {R[s].mean() if s in R else np.nan:+.2f} | {((X.own>0)&(v<=0)).sum()} {((X.own<=0)&(v>0)).sum()} | {(fm[ok]>fo[ok]).sum()}/{len(ok)}")
        print('ONE AT A TIME by family, avg day % (own first)'); tab={}
        for q,x in X.groupby('fam'):
            own=dayp(walk(x,'own'),L); tab[q]={'days':x.day.nunique(),'own':own.mean()}
            for s in S:
                w=walk(x,s); nd=dayp(w,L); tab[q][s]=nd.mean(); z=(nd-own).values
                tab[q][s+'_oe']=(z[::2].mean()>0)and(z[1::2].mean()>0)and((z.sum()-z.max())>0)
                if ds=='30': 
                    c=x.groupby('day').size().reindex(L).fillna(0).astype(int)
                    rules+=[dict(idea=s[:2],setting=s[3:],book='family:'+q,day=d,old_day_pct=round(own[d],3),new_day_pct=round(nd[d],3),changed_trades=int(c[d])) for d in L]
        T=pd.DataFrame(tab).T; print(T[['days','own']+S].astype(float).round(1).to_string()); print('odd, even and without-best-day all better:',{s:' '.join(T.index[T[s+'_oe'].astype(bool)]) for s in S})
    pd.DataFrame(rules).to_csv(W+'rules_exits.csv',index=False)
