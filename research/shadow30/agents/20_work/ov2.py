import sys;sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,pandas as pd
R=pd.read_csv('overlap.csv'); T=Q.t30()
z=R[(R.verdict=='RETIRE')&(R.any_kept<90)&~R.book.str.startswith(('conductor','trial'))]
for b in z.book:
    x=T[T.book==b]; print(b,len(x),'book-price',round(x.ret.mean(),2),'net',round(x.cost.mean(),2),'any_kept',int(z[z.book==b].any_kept.iloc[0]))
def side(a,b):
    n=0;f=T[T.book==b]
    A=T[T.book==a]
    for r in A.itertuples(): n+=((f.day==r.day)&(f.rr==r.rr)&((f.t_in-r.t_in).abs()<=3)).any()
    return a,b,n,len(A)
for p in (('t28_core_fill','t28_fill'),('t28_d46_fill','t28_fill'),('t28_all','t28_fill'),('t28_d46','t28_gap'),('spot_dc12_t12_first','spot_dc12_t12'),('spot_ft_prem10','spot_dc12_t12'),('p02_clock','p05_adaptive'),('lvl_trail_re','t28_gap'),('t28_gap','lvl_trail_re')): print('same second and side',*side(*p))
