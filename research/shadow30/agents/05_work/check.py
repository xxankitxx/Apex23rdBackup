from simx import *
g=pd.read_csv('xs.csv',low_memory=False); g=g[g.book=='t28_gap']; o=[]
for day,z in g.groupby('day'):
    D=B.day(day)
    for r in z.itertuples():
        k=D.ix[B.key(r)]; i=D.sec(r.k); x=run(D,k,i,1 if r.rr=='CE' else -1,J(r.pb),J(r.lv_ahead) or [],r.exp)
        o.append((day,r.time_in,r.exp,r.cost,x[0],x[1]-D.sec(r.t_out),r.reason[:30],x[2]))
o=pd.DataFrame(o,columns='day t exp real sim dsec reason why'.split()); o['df']=o.sim-o.real
print(o.groupby('exp')[['real','sim']].mean().round(2)); print('same sale within 5 s',(o.dsec.abs()<=5).mean().round(3),'| within 1 % result',(o.df.abs()<1).mean().round(3),'corr',np.corrcoef(o.real,o.sim)[0,1].round(3))
print(o[o.dsec.abs()>5].to_string())
