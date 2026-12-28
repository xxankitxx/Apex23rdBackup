"""two years of minute bars: ideas 1 (PANIC), 3 (LIMIT), 4 (PROOF) on last night's rebuilt trades of sq, rv, nb, ch, iv and on its random times. arg: part 0/1"""
import sys,pickle; sys.path.insert(0,'D:/ApexOptions/research/loss30/agents/09_work')
from lib09 import *
W='D:/ApexOptions/research/loss30/agents/09_work/w/'
if sys.argv[1]=='make':
    RB,RC,used=pickle.load(open('D:/ApexOptions/research/shadow30/agents/09_work/bench2.pkl','rb')); T=[]
    for n in ('sq base','rv base','nb base','ch base','iv hold 1'):
        x=frame(RB[n]); x['b']=n.split()[0]; T.append(x)
    r=pd.DataFrame(RC,columns=['tag','day','t_in','sg','strike','cost','t_out','peak_bid']); r['b']='rnd'; r['t_out']*=1; print(r.t_out.describe()); 
    r['t_out']=np.where(r.t_out<400,r.t_out*60,r.t_out); T.append(r.drop(columns='tag')); T=pd.concat(T).reset_index(drop=True); O=np.full((len(T),7),np.nan)
    for d,g in T.groupby('day'):
        S=Mins(d)
        for n,q in zip(g.index,g.itertuples()):
            m=int(q.t_in)//60; r_='c' if q.sg>0 else 'p'; j=S.o.get((int(q.strike),r_))
            if j is None or m<1: continue
            o=S.O[j]; c=S.c[j]; e=o[m+1,0]; z=int(q.t_out)//60; O[n,0]=(c[m]-c[m-1]-.55*q.sg*(S.f[m]-S.f[m-1]))/c[m-1]*100
            for a,k in enumerate((1,2,4)):
                lim=e*(1-k/100); lo=np.nanmin(o[m+1:m+3,2]) if m+3<375 else np.nan; O[n,1+a]=((1+(q.cost+.51)/100)*e/lim-1)*100-.51 if lo<=lim else 0
            for a,k in enumerate((1,2,3)):
                O[n,4+a]=q.cost
                if z>m+1+k<374 and np.nanmax(o[m+1:m+1+k,1])<e*1.01 and o[m+1+k,0]>0: O[n,4+a]=(o[m+1+k,0]/e-1)*100-.51
    T[['x','l1','l2','l4','p1','p2','p3']]=O; T['row']=T.index; T.to_pickle(W+'two.pkl'); T['used']=0; pickle.dump(used,open(W+'used.pkl','wb')); print(T.groupby('b').x.describe())
else:
    T=pd.read_pickle(W+'two.pkl'); used=pickle.load(open(W+'used.pkl','rb')); h=used[len(used)//2]; od=set(used[::2])
    def L_(a): return f"{a.mean():+.2f} ({len(a)}, lost {(a<=0).mean()*100:.0f}%)"
    for b in ('sq','rv','nb','ch','iv','rnd'):
        t=T[T.b==b]; print('\n',b,L_(t.cost))
        for k in (1,2,3):
            q=t[t.x>k]; w=t[~(t.x>k)]; g=q.groupby('day').cost.agg(['sum','size']).values; r=np.random.default_rng(1); s=g[r.integers(0,len(g),(1500,len(g)))].sum(1) if len(g) else np.ones((2,2)); s=s[:,0]/s[:,1]
            print(f"  panic>{k}: refused {L_(q.cost)} ({np.percentile(s,5):+.2f},{np.percentile(s,95):+.2f}) odd {q[q.day.isin(od)].cost.mean():+.2f} even {q[~q.day.isin(od)].cost.mean():+.2f} | kept {L_(w.cost)}")
        for k in (1,2,4): u=t[f'l{k}']; f=u[u!=0]; miss=t[u==0]; print(f"  limit-{k}: per signal {u.mean():+.2f} filled {len(f)} avg {f.mean():+.2f}; missed avg as bought {miss.cost.mean():+.2f}")
        for k in (1,2,3): u=t[f'p{k}']; c=(u-t.cost).abs()>1e-6; print(f"  proof {k}m: {t.cost.mean():+.2f}>{u.mean():+.2f} odd {(u-t.cost)[t.day.isin(od)].mean():+.2f} even {(u-t.cost)[~t.day.isin(od)].mean():+.2f} changed {c.sum()}: {t.cost[c].mean():+.2f}>{u[c].mean():+.2f} winners cut {(t.cost[c]>0).sum()} losers {(t.cost[c]<=0).sum()}")
    # rows for rules_two_years.csv
    R=[]
    nm=dict(sq='sq_expand',rv='rev_fbreak',nb='noise_brk',ch='ch_break',iv='itm_vw')
    dy=lambda t,v:pd.Series(v.values,index=t.day).groupby(level=0).apply(lambda y:((1+y/100).prod()-1)*100)
    for b,n in nm.items():
        t=T[T.b==b].sort_values('t_in'); o=dy(t,t.cost)
        S={('1 PANIC',f'>{k}%'):t.cost.where(~(t.x>k),0) for k in (1,2,3)}|{('3 LIMIT',f'-{k}%'):t[f'l{k}'] for k in (1,2,4)}|{('4 PROOF',f'{k*60}s'):t[f'p{k}'] for k in (1,2,3)}
        for (i,s),v in S.items():
            w=dy(t,v); c=((v-t.cost).abs()>1e-6).groupby(t.day).sum(); z=(w-o).reindex(used).fillna(0).values; print(n,i,s,f"day gain {z.mean():+.2f} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f}")
            R+= [(i,s,n,d,round(o[d],2),round(w[d],2),int(c[d])) for d in o.index if c[d]]
    pickle.dump(R,open(W+'rows_two.pkl','wb'))
