import pickle,json,glob,os,re,pandas as pd,numpy as np
T=pd.DataFrame([{k:t[k] for k in('day','book','rr','strike','expiry','t_in','t_out','trigger_t','ret_pct','regime','delta_in','why','episode')} for t in pickle.load(open('tr.pkl','rb')) if t['book'] in('straddle_spike','premium_momentum')]); T['t']=T.trigger_t.fillna(T.t_in)
S=T[T.book=='straddle_spike']; sec=lambda s:int(s[:2])*3600+int(s[3:5])*60+int(s[6:8]); S=S.assign(s=((S.t+19800)%86400))
print('spike trades',len(S),'by day type expiry',(S.day==S.expiry).mean(), S.groupby(S.day==S.expiry).ret_pct.agg(['size','mean']))
age=[float(m.group(1)) if (m:=re.search(r'(\d+) s in',w)) else np.nan for w in S.why]; print('age at buy',pd.Series(age).describe().round(0).to_dict())
rows=[]
for p in sorted(glob.glob('D:/ApexOptions/data/paper/straddle_2026-*.jsonl')):
    d=os.path.basename(p)[9:19]
    for l in open(p):
        r=json.loads(l); s=sec(r['t0']); m=S[(S.day==d)&(S.rr==r['leg'])&(S.s>=s-2)&(S.s<=s+155)]; rows.append((d,r['t0'],r['leg'],r['K'],abs(r['delta0'] or np.nan),r['zero_dte'],r['excess0'],r.get('excess0_0dte'),r['thr'],len(m)>0,m.ret_pct.iloc[0] if len(m) else np.nan))
o=pd.DataFrame(rows,columns='day t0 leg K delta0 zd ex ex0 thr traded ret'.split()); o=o.drop_duplicates(['day','t0','leg']); a=o[(o.day>='2026-11-09')&(o.t0>='09:25')&(o.t0<'15:15')&~(o.zd.astype(bool)&(o.t0>='14:45'))]
print(len(a),'spikes from 9 Nov; traded',a.traded.sum()); print(a.groupby(['zd',a.delta0<.52]).agg(n=('traded','size'),tr=('traded','sum'),ret=('ret','mean')))
x=a[a.zd.astype(bool)]; print('expiry-day spikes that would not be spikes on the right decay clock',(x.ex0<x.thr).sum(),len(x),'traded of those',x[(x.ex0<x.thr)].traded.sum(),x[(x.ex0<x.thr)].ret.mean(),'others',x[(x.ex0>=x.thr)].ret.mean(),x[x.ex0>=x.thr].traded.sum()); print(a.groupby('day').agg(n=('t0','size'),tr=('traded','sum')).T.to_string())
