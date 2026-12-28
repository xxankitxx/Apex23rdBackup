from sim import *; import pickle,time
W={'L30':Q.L30,'E16':Q.E16}; t=pd.concat([T(Q.L30),T(Q.E16)],ignore_index=True); t.index=range(len(t)); t.to_pickle('tall.pkl')
acc=t.book.str.startswith(('conductor','trial')); fam=('c20','fx_','fr_','rx_','tp_','pgb','pm_','lw_','st15','ts_','thr','RAW','apex_edge','edge_','spot_orb','spot_pb45')
OUT=[b for b in t.book[~acc].unique() if not b.startswith(fam) and b!='random_entry']
cfg=[('P2','late',m) for m in(5,15,30)]+[('L3','late',m) for m in(5,15,30)]+[('P2','switch',v) for v in('any','losing')]+[('L3','switch',v) for v in('any','losing')]+[('C5','last',None),('C5','first',None)]
res={}
for w,ds in W.items():
    for d in ds:                                  # one load per day
        for p in P: res.setdefault((w,p,'base',None,'pool'),[]).append(run([d],t,P[p]))
        for p,m,x in cfg:
            res.setdefault((w,p,m,x,'pool'),[]).append(run([d],t,P[p],m,x))
            if m in('late','switch'): res.setdefault((w,p,m,x,'random'),[]).append(run([d],t,P[p],m,x,['random_entry']))
            if m=='late': res.setdefault((w,p,m,x,'others'),[]).append(run([d],t,P[p],m,x,OUT))
    print(w,'done',flush=True)
res={k:pd.concat(v,ignore_index=True) for k,v in res.items()}; pickle.dump(res,open('res.pkl','wb'))
