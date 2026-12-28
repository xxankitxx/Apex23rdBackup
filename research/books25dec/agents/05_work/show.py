import pandas as pd,numpy as np
d=pd.read_pickle('m.pkl'); d['oth']=np.where(d.fam=='account','account','book')
u=d[d.fam!='account'].drop_duplicates(['day','key','trig_t','t_in','t_out'])
print('rows',len(d),'distinct',len(u),'days',u.day.nunique())
def T(x,by):
    return x.groupby(by).agg(n=('delay','size'),days=('day','nunique'),wait=('delay','median'),w90=('delay',lambda s:s.quantile(.9)),c_ltp=('c_ltp','mean'),c_mid=('c_mid','mean'),c_mid_med=('c_mid','median'),c_ask=('c_ask','mean'),nx=('xdelay','count'),xwait=('xdelay','median'),x90=('xdelay',lambda s:s.quantile(.9)),x_ltp=('x_ltp','mean'),x_bid=('x_bid','mean'),rs_e=('rs_e','mean'),rs_x=('rs_x','mean')).round(3).to_string()
u=u.assign(all=1); print(T(u,'all')); print(T(u,'fam')); print(T(u,'tod')); print(T(u,'day'))
u['bin']=pd.cut(u.delay,[0,.3,.6,1,1.5,2,3,10]); print(T(u,'bin')); u['xbin']=pd.cut(u.xdelay,[0,.3,.6,1,1.5,2,3,5,11]); print(T(u,'xbin'))
u['g']=pd.cut(u.gap,[0,.15,.3,.6,1,2,20]); print(T(u,'g'))
print(u.c_mid.std(),u.c_mid.count(),u.x_bid.std(),u.x_bid.count())
print(d[d.fam=='account'].assign(all=1).pipe(T,'all'))
