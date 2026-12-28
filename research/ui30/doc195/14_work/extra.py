from stats import *
c=pd.read_csv(H+'res_x_0_2_90.csv'); days=sorted(c.day.unique()); rng=np.random.default_rng(7)
for g,k in groups(c): q=line(c[np.asarray(k)],days,rng); print(f'{g:14}',{a:round(float(b),2) for a,b in q.items() if a in('n','real','none','diff','lo','hi')})
