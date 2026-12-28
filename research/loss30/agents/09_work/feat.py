"""every trade of the eight books + random_entry: second-by-second facts, the loss split, ideas 1-4 re-pricing. Writes feat.pkl"""
import sys,json; sys.path.insert(0,'D:/ApexOptions/research/loss30'); import tools as L, pandas as pd, numpy as np
B=L.B; BK='sq_expand rev_fbreak ch_break adv_expand itm_vw ec_noise_brk noise_brk summit_turn random_entry'.split()
F=L.facts(); X=F[F.book.isin(BK)].reset_index(drop=True); R=[]
W={}
for d in X.day.unique():
    b=json.loads(open(f'D:/ApexOptions/data/paper/{d}.json','rb').read()); b=b.get('books',b)
    for k in BK:
        for t in (b.get(k) or {}).get('trades',[]):
            w=t.get('weather_trig') or {}; W[(d,k,round(t['t_in'],2))]=(w.get('bn300'),w.get('mv300'),w.get('wmove60'),w.get('dist_hi'),w.get('dist_lo'),t.get('spot_in'),t.get('fill_delay_s'))
for d,g in X.groupby('day'):
    D=B.day(d); sp=pd.Series(D.spot).ffill().values
    for n,r in g.iterrows():
        k=D.ix.get(f"NIFTY|OPT|{r.expiry}|{int(r.strike)}|{r.rr}"); 
        if k is None: continue
        i=D.sec(r.t_in); z=D.sec(r.t_out); sg=1 if r.rr=='CE' else -1; a=pd.Series(D.ask[k]).ffill().values; b=pd.Series(D.bid[k]).ffill().values; m=(a+b)/2
        o=dict(n=n,i=i,z=z); e=float(r.ask); dl=abs(r.delta) if r.delta==r.delta else .52
        for s in (30,60,120,300,900): o[f'nb{s}']=sg*(sp[i]-sp[max(900,i-s)])
        for s in (5,10,30,60,120,300): o[f'na{s}']=sg*(sp[min(i+s,B.N-1)]-sp[i]); o[f'oa{s}']=(b[min(i+s,B.N-1)]/e-1)*100
        o['nz']=sg*(sp[z]-sp[i]); o['expl60']=((m[i]-m[max(0,i-60)])-dl*o['nb60'])/m[max(0,i-60)]*100 if i>=960 else np.nan
        o['mfeN']=(sg*(sp[i:z+1]-sp[i])).max(); o['maeN']=(sg*(sp[i:z+1]-sp[i])).min()
        o['part_nifty']=dl*o['nz']/e*100; o['part_rest']=r.before_cost-o['part_nifty']
        # share of the move already done: the Nifty extreme of the last 15 min to now
        w=sg*sp[max(900,i-900):i+1]; o['run15']=w[-1]-w.min(); o['fromhi15']=w.max()-w[-1]
        for q in (1,2,4):
            lim=e*(1-q/100); h=np.flatnonzero(a[i+1:min(i+121,z)]<=lim); o[f'lim{q}']=(b[z]/lim-1)*100-B.FEES if len(h) else np.nan
        for s in (60,120,180):
            o[f'prf{s}']=r.cost; 
            if z-i>s and b[i+1:i+s+1].max()<e*1.01: o[f'prf{s}']=(b[i+s+1]/e-1)*100-B.FEES
        o['bn300'],o['mv300'],o['wm60'],o['dist_hi'],o['dist_lo'],_,o['delay']=W.get((d,r.book,round(r.t_in,2)),(np.nan,)*7)
        R.append(o)
Y=X.join(pd.DataFrame(R).set_index('n')); Y.to_pickle('D:/ApexOptions/research/loss30/agents/09_work/feat.pkl'); print(len(X),Y.i.isna().sum()); print(Y[['bn300','mv300','expl60','lim2','delay']].describe())
