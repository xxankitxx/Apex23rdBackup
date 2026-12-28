"""two-year experts from last night's rebuilt lists -> two.pkl : day table (book x day, % a day) and trade lists"""
import json,pickle,numpy as np,pandas as pd,collections
A='D:/ApexOptions/research/shadow30/agents/'; T=collections.defaultdict(list)   # book -> (day,in_s,out_s,side,cost)
for l in open('D:/ApexOptions/research/live23dec/M/out2/hist.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if 'skip' in r or r['day']>='2026-10-17': continue
    for b in('apex_edge','spot_orb45'):
        for q in r[b+':path']: T[b if b!='spot_orb45' else 'orb_right'].append((r['day'],q['i'],q['o'],q['rr'],q['ret']-.51))
d=pd.read_csv(A+'05_work/two.csv'); d=d[d.idea=='base']
T['t28_core']=[(r.day,r.m*60,r.j*60,None,r.cost) for r in d.itertuples()]
o,_=pickle.load(open(A+'07_work/two_exp.pkl','rb')); n,_=pickle.load(open(A+'07_work/two_norm.pkl','rb')); print('07 keys',{k:len(v) for k,v in o.items()},{k:len(v) for k,v in n.items()})
for k in (o['base'],n['PB']): T['c20_9y']+=[(a,b*60,None,'CE' if c>0 else 'PE',float(x)) for a,b,c,x in k]
S,out,_=pickle.load(open(A+'03_work/two_hist.pkl','rb'))
for (i,st,b,d),v in out.items():
    if i=='0 base' and b=='t12' and d<'2026-10-17': T['spot_dc12_t12']+=[(d,x[0]*60,x[2]*60,'CE' if x[1]>0 else 'PE',float(x[3])) for x in v]
for l in open(A+'04_work/two.jsonl'):
    r=json.loads(l)
    if 'skip' in r: continue
    for x in r['tr']: T['lvl_trail'].append((r['day'],x['i'],x['o'],'CE' if x['d']>0 else 'PE',x['ret']-.51))
f=pd.read_csv(A+'10_work/two.csv'); T['futures_only']=[(r.day,r.m*60,None,'CE' if r.s>0 else 'PE',r.cost) for r in f.itertuples()]
h=pd.read_csv(A+'09_work/rules_two_years.csv'); D={}
for i,b in (('1 SQ-FAIL','sq_expand'),('3 FB-MORE','rev_fbreak'),('4 NB-AGAIN','noise_brk'),('5 CH-RENT','ch_break'),('8 ITM-HOLD','itm_vw')):
    q=h[h.idea==i]; q=q[q.setting==q.setting.iloc[0]]; D[b]=q.set_index('day').old_day_pct
for b,v in T.items():
    v=pd.DataFrame(v,columns='day a z s c'.split()); print(b,len(v),v.day.nunique(),round(v.c.mean(),2)); D[b]=v.groupby('day').c.apply(lambda x:((1+x/100).prod()-1)*100)
pickle.dump((dict(T),D),open('two.pkl','wb')); X=pd.DataFrame(D); print(X.agg(['count','mean','std']).T.round(2))
