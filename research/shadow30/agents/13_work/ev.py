import sys; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore'); pd.set_option('display.width',250)
A=pd.read_pickle('ALL.pkl'); O=pd.read_pickle('out.pkl'); L=Q.L30; E=Q.E16; rng=np.random.default_rng(5); ROW=[]; SUM=[]
BK='s01_transmit s01_ctl_cash s01_ctl_sfut s03_recruit p02_clock p02_top1 p02_ctl_mom p05_adaptive'.split()
def dd(x,ds): return Q.daily(x).reindex(ds).fillna(0).values if len(x) else np.zeros(len(ds))
def one(idea,st,b,old,new,filt,mask=None):
    o=old[old.day.isin(L)]; n=new[new.day.isin(L)]; a,z=dd(o,L),dd(n,L); g=z-a
    if filt: ch=(o.groupby('day').size().reindex(L).fillna(0)-n.groupby('day').size().reindex(L).fillna(0)).astype(int).values
    else: ch=np.maximum(o.groupby('day').size().reindex(L).fillna(0),n.groupby('day').size().reindex(L).fillna(0)).astype(int).values
    for d,p,q,c in zip(L,a,z,ch): ROW.append((idea,st,b,d,round(p,3),round(q,3),c))
    eo,en=old[old.day.isin(E)],new[new.day.isin(E)]; ed=sorted(set(eo.day)); eg=(dd(en,ed)-dd(eo,ed)).mean() if ed else np.nan
    r=dict(idea=idea,st=st,book=b,n=len(n),days=n.day.nunique(),avg=n.cost.mean(),gross=n.mid.mean() if 'mid' in n else np.nan,oldavg=o.cost.mean(),day=z.mean(),gain=g.mean(),odd=g[::2].mean(),even=g[1::2].mean(),nobest=(g.sum()-g.max())/29,early=eg,early_n=len(en),losedays=int((z<0).sum()))
    if filt:
        k=len(n); v=o.cost.values; r['won_lost']=int((o.cost>0).sum()-(n.cost>0).sum()); r['lost_saved']=int((o.cost<=0).sum()-(n.cost<=0).sum())
        if k: 
            m=np.array([v[rng.permutation(len(v))[:k]].mean() for _ in range(400)]); r['beats_rand']=(m<n.cost.mean()).mean()
            G=[]
            for _ in range(60): s=o.iloc[np.sort(rng.permutation(len(o))[:k])]; G.append((dd(s,L)-a).mean())
            r['rand_gain']=np.mean(G)
    SUM.append(r); return g
PICK=[]
def pick(idea,b,gs):   # gs {setting: day gain array}
    if len(gs)<2: return
    s=list(gs); o=max(s,key=lambda q:gs[q][::2].mean()); e=max(s,key=lambda q:gs[q][1::2].mean()); PICK.append((idea,b,o,round(gs[o][1::2].mean(),2),e,round(gs[e][::2].mean(),2)))
odd=set(L[::2]); even=set(L[1::2])
for b in BK:
    t=A[A.book==b]; tt=t[t.day.isin(L)]
    gs={}
    for q in(.5,.75,.9):
        c=tt.strn.quantile(q); one('2 STRONG',f'top{round(100-100*q)}%',b,t,t[t.strn>=c],True)
        # honest: cut from the picking half
        co,ce=tt[tt.day.isin(odd)].strn.quantile(q),tt[tt.day.isin(even)].strn.quantile(q)
        w=pd.concat([tt[tt.day.isin(even)&(tt.strn>=co)],tt[tt.day.isin(odd)&(tt.strn>=ce)]]).sort_values('t_in'); gs[f'{round(100-100*q)}%']=dd(w,L)-dd(tt,L)
    pick('2 STRONG',b,gs)
    pick('3 AGREE',b,{w:one('3 AGREE',f'{w}s',b,t,t[t.ago<=w],True) for w in(60,120,300)})
    pick('6 TREND',b,{m:one('6 TREND',f'{m}min',b,t,t[t[f'tr{m}']>0],True) for m in(5,15,30)})
    for idea in('1 HOLD','4 SIDE','5 FLOOR','7 CONFIRM','8 RUN','Q3 same exit 12/10'):
        x=O[(O.idea==idea)&(O.book==b)]
        if len(x): 
            pick(idea,b,{s:one(idea,s,b,t,x[x.setting==s],False) for s in x.setting.unique()})
S=pd.DataFrame(SUM); S.to_pickle('sum.pkl'); pd.DataFrame(ROW,columns='idea setting book day old_day_pct new_day_pct changed_trades'.split()).to_csv('rules.csv',index=False)
print(S.round(2).to_string()); print(pd.DataFrame(PICK,columns='idea book odd_pick on_even even_pick on_odd'.split()).to_string())
print('RANDOM pool'); print(O[(O.book=='RANDOM')&O.day.isin(L)].groupby(['idea','setting'])[['cost','mid']].agg(['size','mean']).round(2).to_string())
r=A[(A.book=='random_entry')]; print('random_entry trend',{m:(int((r[f'tr{m}']>0).sum()),round(r[r[f'tr{m}']>0].cost.mean(),2),round(r[r[f'tr{m}']<=0].cost.mean(),2)) for m in(5,15,30)})
