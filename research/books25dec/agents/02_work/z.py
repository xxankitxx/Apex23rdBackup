import pandas as pd,numpy as np,json,sys
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
r=pd.read_csv('q.csv'); print('ask at fill vs ask 1 s later: mean',((1+r.a1/100)*(1+r.e_vs_a/100)-1).mean()*100,'median',((1+r.a1/100)*(1+r.e_vs_a/100)-1).median()*100)
x=((1+r.a1/100)*(1+r.e_vs_a/100)-1)*100; print('jump>=5 before',x[r.pre60>=5].mean(),(r.pre60>=5).sum(),'less',x[r.pre60<5].mean()); print('ask higher by 1%+ a second later',(x>=1).sum())
print('win/lose medians'); w=r.ret>.51; print(r.groupby(w)[['pre60','pre120','past','slip','dip','up','n60','orw']].median().round(2)); print('dip<=-4:',(r[w].dip<=-4).mean(),(r[~w].dip<=-4).mean(),'mean slip pct',r.slip.mean(),'rise total 60 s',((1+r.pre60/100)*(1+r.slip/100)-1).mean()*100)
print('time buckets',pd.to_datetime(r.tm).dt.hour.value_counts().to_dict(),'within 60 s of 10:00',(r.tm<'10:01').sum(), r[r.tm<'10:01'].ret.tolist())
L=[q for q in json.load(open('live.json')) if q['kind']=='book']
for nm,c in(('before 2 Dec',lambda q:q['day']<'2026-12-02'),('from 2 Dec',lambda q:q['day']>='2026-12-02')):
    z=[q for q in L if c(q)]; print(nm,len(z),{k:round(np.mean([0 if q['o'][k] is None else q['o'][k][0] for q in z if q['o'][k]!='nostrike']),2) for k in('base','R1_0','R1_1','R1_2','R1_4','R2_5','R2_10','R2_15','R3_5','R4_itm','R4_otm')})
n={k:len([1 for q in L if isinstance(q['o'][k],list)]) for k in L[0]['o']}; print(n)
for k in('R1_1','R2_5','R2_10','R2_15'):
    print(k,'saving on filled',np.median([(q['o'][k][3]/q['o']['base'][3]-1)*100 for q in L if q['o'][k]]).round(2),'missed',[(q['day'][5:],q['o']['base'][0]) for q in L if q['o'][k] is None])
    print('  losers turned winners',[(q['day'][5:],q['tm'][:5],q['o']['base'][0],q['o'][k][0]) for q in L if q['o'][k] and q['o']['base'][0]<=0<q['o'][k][0]],'reverse',[(q['day'][5:],q['o']['base'][0],q['o'][k][0]) for q in L if q['o'][k] and q['o']['base'][0]>0>=q['o'][k][0]])
