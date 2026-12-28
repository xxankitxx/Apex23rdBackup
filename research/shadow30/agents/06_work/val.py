from simx import *
opt={'t28_gap':'base','t28_ts':'ts','t28_mh15':'mh15','t28_tt8':'tt8','t28_st20':'st20','t28_fill':'cushion','t28_core_fill':'base','t28_d46_fill':'base'}
T=pd.concat([load('E',list(opt)),load('T',list(opt))]); print('no meta',T.lv.isna().sum()); R=[]
for day,g in T.groupby('day'):
    D=B.day(day)
    for r in g.itertuples():
        n,s,w=run(D,r,X[opt[r.book]],(10,7) if r.kind=='fill' else None); R.append((r.book,r.kind,day,r.cost,n,s-D.sec(r.t_out),w,r.reason[:28]))
R=pd.DataFrame(R,columns='book kind day live sim ds w reason'.split()); R.to_pickle('val.pkl')
R['ok']=R.ds.abs()<=5; R['d']=R.sim-R.live
print(R.groupby(['book','kind']).agg(n=('d','size'),same=('ok','mean'),live=('live','mean'),sim=('sim','mean'),mad=('d',lambda v:v.abs().mean()),corr=('d',lambda v:np.corrcoef(R.live[v.index],R.sim[v.index])[0,1])).round(3).to_string())
print(R[~R.ok].groupby('kind').w.value_counts()); print(R[(~R.ok)].drop_duplicates(['day','live']).sort_values('d',key=abs).tail(15).to_string())
