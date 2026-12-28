"""(b) entry quality, (c) losses and give-backs by exit reason, and rule R1. Reads only the shared bench."""
import sys,warnings; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); warnings.filterwarnings('ignore')
import bench as B,numpy as np,pandas as pd
rng=np.random.default_rng(4); T=B.trades()
BK=['noise_brk','ec_noise_brk','ch_break','edge_breakout','orbfade','rev_fbreak','spot_dc12_t12','spot_dc12_t12_first','spot_dc12_t12_first_r003','spot_dc12_t12_1130','spot_dc12_t12_nolock','spot_dc12_t12_r002','random_entry']
T=T[T.book.isin(BK)].copy()
sec=lambda h,m,s=0:(h-9)*3600+m*60+s
BAD={'2026-11-13':[(sec(11,30),sec(12,23))],'2026-12-24':[(sec(12,33,28),sec(12,50,33)),(sec(14,48,6),sec(14,50,31))]}
def trail(D,k,sg,i,pts=12.):
    s=sg*D.spot; b=s[i]
    for j in range(i+1,min(i+5400,sec(15,25))):
        if s[j]>b: b=s[j]
        if b-s[j]>=pts: break
    return j+1
rows=[];r1=[]
for d,g in T.groupby('day'):
    D=B.day(d)
    for r in g.itertuples():
        k=D.ix[B.key(r)]; i,j=D.sec(r.t_in),D.sec(r.t_out); sg=1 if r.rr=='CE' else -1
        if any(i<b and j>a for a,b in BAD.get(d,[])) or i>sec(15,15): continue
        a,b,s=D.ask[k],D.bid[k],sg*D.spot
        def h(i,n): return (b[min(i+n,B.N-1)]/a[i]-1)*100-B.FEES
        def rev(i):
            x=s[i:i+121]-s[i]; dn=np.flatnonzero(x<=-5); up=np.flatnonzero(x>=5)
            return float(len(dn)>0 and (len(up)==0 or dn[0]<up[0]))
        def feats(i): return [h(i,30),h(i,120),h(i,300),h(i,600),rev(i),np.nanmax(s[i:i+601])-s[i],s[i]-np.nanmin(s[i:i+601])]
        c=[feats(int(q)) for q in rng.integers(i+60,i+1800,6) if q<sec(15,15) and a[int(q)]>0]
        x=feats(i+1); m=np.nanmean(c,0) if c else [np.nan]*7
        rows.append([r.Index,d,r.book]+x+list(m)+[s[i]-s[i-60],s[i]-s[i-300]])
        if r.book=='spot_dc12_t12_first':
            i1=i+1; o1=(b[trail(D,k,sg,i1)]/a[i1]-1)*100-B.FEES; still=s[i+60]>s[i]-0.0    # the level is within a point of the index at the buy
            i2=i+61; o2=(b[trail(D,k,sg,i2)]/a[i2]-1)*100-B.FEES if still else np.nan; r1.append((d,o1,still,o2))
C=['h30','h120','h300','h600','rev','up10','dn10']; X=pd.DataFrame(rows,columns=['ix','day','book']+C+['c_'+c for c in C]+['n60','n300']).set_index('ix')
Z=T.join(X.drop(columns=['day','book']),how='inner'); Z.to_pickle('entry.pkl')
def ci(x,day):
    u=x.groupby(day).agg(['sum','count']).to_numpy(); q=rng.integers(0,len(u),(2000,len(u))); m=u[q].sum(1); return np.percentile(m[:,0]/m[:,1],[2.5,97.5]).round(2)
print('ENTRY  prem60/prem300 = % the option had risen before the buy; rev=index 5 points against before 5 for, in 2 min')
for b in BK:
    z=Z[Z.book==b]; dd=z.h300-z.c_h300
    print(f"{b:25} n{len(z):5} d{z.day.nunique():3} | up before: 60s {z.prem60.mean():+.2f}% 5m {z.prem300.mean():+.2f}% vs10mavg {z.vs_avg10.mean():+.1f}% top-of-10m-range {z.pos10.mean():.2f} idx60 {z.n60.mean():+.1f} idx5m {z.n300.mean():+.1f} | rev {z.rev.mean():.2f} vs {z.c_rev.mean():.2f} | net 30s {z.h30.mean():+.2f}/{z.c_h30.mean():+.2f} 2m {z.h120.mean():+.2f}/{z.c_h120.mean():+.2f} 5m {z.h300.mean():+.2f}/{z.c_h300.mean():+.2f} diff {dd.mean():+.2f} {ci(dd.dropna(),z.day[dd.notna()])} 10m {z.h600.mean():+.2f}/{z.c_h600.mean():+.2f} | idx best/worst 10m {z.up10.mean():.0f}/{z.dn10.mean():.0f} vs {z.c_up10.mean():.0f}/{z.c_dn10.mean():.0f} | actual {z.real_net.mean():+.2f} gross {z.ret.mean():+.2f} hold {z.hold_min.median()}")
print('EXIT REASONS')
def rs(x):
    x=x.replace('COUNCIL ','')
    for k in('TRAIL (locked','LOCK (','STOP (premium','STOP (futures','TARGET','TIME'):
        if x.startswith(k): return k
    return x[:22]
Z['rs']=Z.reason.map(rs)
for b in BK:
    z=Z[Z.book==b]; print(b,'| best +5 then lost:',int(((z.peak_bid>=5)&(z.real_net<=0)).sum()),'of',int((z.peak_bid>=5).sum()),'| best +10 then lost',int(((z.peak_bid>=10)&(z.real_net<=0)).sum()),'of',int((z.peak_bid>=10).sum()),'| losers never +3:',int(((z.real_net<=0)&(z.peak_bid<3)).sum()),'of',int((z.real_net<=0).sum()))
    for k,q in z.groupby('rs'): print(f"    {k:18} n{len(q):5} lost {int((q.real_net<=0).sum()):4} mean {q.real_net.mean():+6.2f} sum {q.real_net.sum():+8.0f} best {q.peak_bid.mean():+5.1f} after10 {q.after10_end.mean():+.1f}")
print('R1'); R=pd.DataFrame(r1,columns=['day','now','still','wait']).dropna(subset=['now']); days=sorted(R.day.unique()); od=R.day.isin(days[::2])
for n,q in(('all',R),('odd',R[od]),('even',R[~od])):
    s=q[q.still]; m=q[~q.still]; print(n,len(q),'as is: lost',int((q.now<=0).sum()),'mean',round(q.now.mean(),2),'sum',round(q.now.sum()),'| waited: taken',len(s),'lost',int((s.wait<=0).sum()),'mean',round(s.wait.mean(),2),'sum',round(s.wait.sum()),'| same trades bought at once mean',round(s.now.mean(),2),'| missed',len(m),'mean',round(m.now.mean(),2),'winners missed',int((m.now>0).sum()),'losers missed',int((m.now<=0).sum()))
