import pickle,numpy as np,sys,pandas as pd,os
sys.path.insert(0,'D:/ApexOptions'); os.environ['APEX_PORT']='9870'
from apex.predict.models import Calibrator,auc
P=pickle.load(open('P.pkl','rb')); fc=pickle.load(open('fc.pkl','rb'))
FC=pd.DataFrame(fc,columns='day t inst role pT pA edge ec fid oc nul tag sid'.split()); S=FC[FC.role=='sample'].copy()
S['st']=[o[0] for o in S.oc]; S['first']=[o[1] for o in S.oc]; S['to']=[o[2] for o in S.oc]
# 1 raw edge nearest the exit
g=P[(P.book=='p05_adaptive')&(P.rs=='FORECAST GONE')].copy()
idx={k:(v.t.values,v.edge.values) for k,v in S.groupby(['day','inst'])}
def near(r,t):
    v=idx.get((r.day,f'{int(r.strike)}|{r.rr}')); 
    if v is None: return np.nan
    i=np.argmin(abs(v[0]-t)); return v[1][i] if abs(v[0][i]-t)<=8 else np.nan
g['raw_out']=[near(r,r.t_out) for r in g.itertuples()]
h=g[g.raw_out.notna()]
print('forecast-gone p05 trades with a raw sample near the exit',len(h),'median raw at entry',h.edge.median(),'at exit',h.raw_out.median(),'| calibrated',h.ec.median(),h.e_exit.median())
print('raw edge at the exit still ABOVE the exit line (-0.058):',(h.raw_out>=-.0576).mean().round(3),' quick(<=15s):',(h[h.hold_s<=15].raw_out>=-.0576).mean().round(3),len(h[h.hold_s<=15]))
g.to_pickle('g.pkl')
# 2 skill of the forecast
O=S[(S.st=='ok')&S['first'].isin(['T','A','N'])&(S.day>='2026-11-12')]
O=O.assign(T=(O['first']=='T'),A=(O['first']=='A'))
O['bin']=pd.cut(O.edge,[-1,-.1,-.058,-.02,.02,.048,.1,.2,1])
print(O.groupby('bin',observed=True).agg(n=('T','size'),days=('day','nunique'),pT=('pT','mean'),up=('T','mean'),pA=('pA','mean'),dn=('A','mean')).round(3))
def b(x): r=np.random.default_rng(1); return np.percentile([r.choice(x,len(x)).mean() for _ in range(4000)],[2.5,97.5]).round(3)
ev=O[(O['T']|O['A'])]; a=ev.groupby('day').apply(lambda d:auc(d.edge.values,d['T'].values)); print('AUC up-before-down by day mean',a.mean().round(3),b(a.values),'days>0.5',(a>.5).sum(),len(a)); print(a.round(3).to_dict())
hi=O[O.edge>=.0481].groupby('day').agg(d=('T','mean'),x=('A','mean'),n=('T','size')); hd=(hi.d-hi.x); al=O.groupby('day').agg(d=('T','mean'),x=('A','mean')); print('up minus down share, edge over the entry line',hd.mean().round(3),b(hd.values),' all samples',(al.d-al.x).mean().round(3))
w=[('12-30 Nov',O.day<'2026-12-01'),('Dec',O.day>='2026-12-01')]
for n,m in w: print(n,'auc',a[[d for d in a.index if (d<'2026-12-01')==(n!='Dec')]].mean().round(3))
# 3 step vs interpolated calibrator vs raw: persistence over the next 15 s sample
def interp(c,p):
    E=c.edges; mid=[(E[i]+E[i+1])/2 for i in range(20)]; sh=[(c.s[k]-c.p[k])/(c.n[k]+c.prior) for k in range(20)]
    return p+float(np.interp(p,mid,sh))
res={k:[0,0,0] for k in('raw','step','smooth')}; per=[]
for day,f in O.groupby('day'):
    f=S[(S.day==day)].sort_values('t'); evs=f[(f.st=='ok')&f['first'].isin(['T','A','N'])].sort_values('to')
    et=evs.to.values;ep=evs.pT.values;ea=evs.pA.values;ef=evs['first'].values;j=0
    cT,cA=Calibrator(prior=200.),Calibrator(prior=200.); last={}
    for r in f.itertuples():
        while j<len(et) and et[j]<r.t: cT.update(ep[j],float(ef[j]=='T')); cA.update(ea[j],float(ef[j]=='A')); j+=1
        v=dict(raw=r.edge,step=cT.one(r.pT)-cA.one(r.pA),smooth=interp(cT,r.pT)-interp(cA,r.pA))
        q=last.get(r.inst)
        if q and 10<r.t-q[0]<20:
            for k in v:
                if q[1][k]>=.0481: res[k][0]+=1; res[k][1]+= v[k]<-.0576
        last[r.inst]=(r.t,v); per.append((day,r.t,r.inst,v['raw'],v['step'],v['smooth'],r.st,r.first))
for k,v in res.items(): print(k,'over the entry line',v[0],'share under the EXIT line 15 s later %.3f'%(v[1]/v[0]))
Q=pd.DataFrame(per,columns='day t inst raw step smooth st first'.split()); Q=Q[(Q.st=='ok')&Q['first'].isin(['T','A','N'])]
for k in('raw','step','smooth'):
    e=Q[Q['first']!='N']; a=e.groupby('day').apply(lambda d:auc(d[k].values,(d['first']=='T').values)); x=Q[Q[k]>=.0481]; dd=x.groupby('day')['first'].apply(lambda s:(s=='T').mean()-(s=='A').mean()); print(k,'AUC',a.mean().round(3),'n over line',len(x),'up minus down',dd.mean().round(3),b(dd.values))
