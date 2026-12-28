# replay the calibrator from the ledger itself, look at the p05 trades sold on FORECAST GONE
import pickle,numpy as np,sys,collections,pandas as pd,os
sys.path.insert(0,'D:/ApexOptions'); os.environ['APEX_PORT']='9870'
from apex.predict.models import Calibrator
R=pickle.load(open('raw.pkl','rb')); T=pd.DataFrame(R)
fc=pickle.load(open('fc.pkl','rb'))
FC=pd.DataFrame(fc,columns='day t inst role pT pA edge ec fid oc nul tag sid'.split())
B=pd.read_csv('../../trades_tape.csv',low_memory=False)[['day','book','t_in','t_out','strike','rr','real_net','net','peak_bid','low_bid']]
B['k']=B.t_in.round(1); T['k']=T.t_in.round(1); T=T.merge(B[['day','book','k','real_net','net']],on=['day','book','k'],how='left')
P=T[T.book.isin(['p02_clock','p02_top1','p02_ctl_mom','p05_adaptive'])].copy(); P['rs']=P.reason.str.extract(r'^([A-Z\-]+(?: GONE| \(premium\))?)')[0]
print(P.groupby(['book','rs']).agg(n=('real_net','size'),rn=('real_net','mean'),hold=('hold_s','median'),q10=('hold_s',lambda x:x.quantile(.1))).round(2))
for b,g in P.groupby('book'):
    g=g[g.rs=='FORECAST GONE']
    if len(g): print(b,'sold within 5/15/30s by forecast gone',[(int((g.hold_s<=s).sum()),round(g[g.hold_s<=s].real_net.mean(),2),round(g[g.hold_s<=s].real_net.sum(),1)) for s in (5,15,30)])
# raw vs calibrated edge at entry and at exit text
P['e_exit']=P.reason.str.extract(r'edge ([+\-][\d.]+)')[0].astype(float)
ent=FC[FC.role.isin(['p05_adaptive','p02_clock','p02_top1'])][['fid','edge','ec','pT','pA']]
P['fid']=[ (x or {}).get('id') for x in P.fc_sig]; P=P.merge(ent,on='fid',how='left')
g=P[(P.book=='p05_adaptive')&(P.rs=='FORECAST GONE')]
print(g[['edge','ec','e_exit']].describe().round(3)); 
print('p05 entries where the RAW edge was under the entry line',(P[P.book=='p05_adaptive'].edge<.0481).mean(),' under the exit line',(P[P.book=='p05_adaptive'].edge<-.0576).mean())
# calibrator state replay per day
rows=[]
for day,f in FC.groupby('day'):
    ev=[]; 
    for r in f.itertuples():
        st,first,to=r.oc
        if st=='ok' and first in('T','A','N') and r.role=='sample': ev.append((to,r.pT,r.pA,first))
    ev.sort(); q=P[(P.book=='p05_adaptive')&(P.day==day)]
    ts=[(t.trigger_t,'in',t.Index) for t in q.itertuples()]+[(t.exit_trigger_t if t.exit_trigger_t==t.exit_trigger_t and t.exit_trigger_t else t.t_out,'out',t.Index) for t in q.itertuples()]
    ts.sort(key=lambda x:x[0]); cT,cA=Calibrator(prior=200.),Calibrator(prior=200.); j=0
    for tt,w,ix in ts:
        while j<len(ev) and ev[j][0]<tt: _,a,b,fi=ev[j]; cT.update(a,1. if fi=='T' else 0.); cA.update(b,1. if fi=='A' else 0.); j+=1
        sh=[lambda k,c=c:( (c.s[k]-c.p[k])/(c.n[k]+c.prior)) for c in(cT,cA)]
        def jump(c,p):
            # change in the calibrated value when p crosses the nearest bin edge
            e=round(p*20)/20; return c.one(e+1e-6)-c.one(e-1e-6), abs(p-e)
        r=q.loc[ix]; rows.append((ix,w,cT.one(r.pT)-cA.one(r.pA) if r.pT==r.pT else np.nan,*jump(cT,r.pT),*jump(cA,r.pA),j) if r.pT==r.pT else (ix,w)+(np.nan,)*5+(j,))
Z=pd.DataFrame(rows,columns='ix w ecr jT dT jA dA nm'.split()); zi=Z[Z.w=='in'].set_index('ix')
P=P.join(zi,how='left'); g=P[P.book=='p05_adaptive']
print('replayed calibrated edge vs ledger: corr',g[['ec','ecr']].corr().iloc[0,1],'median abs diff',(g.ec-g.ecr).abs().median())
print('step size at the nearest table edge: |jT| median/90%',g.jT.abs().median(),g.jT.abs().quantile(.9),'|jA|',g.jA.abs().median(),g.jA.abs().quantile(.9))
s=g[(g.rs=='FORECAST GONE')&(g.hold_s<=5)]
print(s[['day','time_in','strike','rr','hold_s','pT','pA','edge','ec','e_exit','jT','dT','jA','dA','real_net']].round(3).sample(min(25,len(s)),random_state=1).to_string())
pickle.dump(P,open('P.pkl','wb')); T.to_pickle('T.pkl')
