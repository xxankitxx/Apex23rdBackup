"""honest all-in walk of every book day. Writes books.csv, tr.csv."""
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
LOT=65
import datetime
def frz(day): return None
import os,sys; os.environ['APEX_PORT']='9770'; sys.path.insert(0,'D:/ApexOptions'); sys.dont_write_bytecode=True
from apex import config
FQ={}
def fees(q,v,buy,day):
    if day not in FQ: FQ[day]=config.freeze_qty(datetime.date.fromisoformat(day))
    return 1.18*(20*(-(-q//FQ[day]))+v*.0003563)+v*(.00003 if buy else .0015)
def afford(cash,px,day):
    l=config.all_in_lots(cash,px)
    while l>0:
        q=l*LOT
        if q*px+fees(q,q*px,True,day)<=cash+1e-8: return q
        l-=1
    return 0
d=pd.read_csv('rows.csv',low_memory=False).sort_values(['day','book','t_in','n']).reset_index(drop=True)
bin_=lambda x,t:np.array(t)[np.searchsorted([.25,.5,1,2,4,8],x,side='left')]
BU=[0,.008,.008,.016,.028,.045,.054]; SE=[0,0,.003,.024,.051,.055,.077]     # % beyond the best quote, 22-24 Dec, look.py
bad=(d.ea<d.eb)|~(d.ea>0)|~(d.xb>0); print('unusable quotes',bad.sum())
d['buyq']=np.where(bad,d.entry,d.ea); d['selq']=np.where(bad,d.exit,d.xb)
d['ret_q']=(d.selq/d.buyq-1)*100                                         # quotes only
rows=[];S={}
for (day,b),g in d.groupby(['day','book'],sort=False):
    c=dict(rule=1e5,hon=1e5,deep=1e5,two=1e5,fee=1e5)
    for r in g.itertuples():
        o={}
        q=config.all_in_lots(c['rule'],r.entry)*LOT; c['rule']+=q*(r.exit-r.entry); o['q0']=q
        for k,(bp,sp) in dict(hon=(r.buyq,r.selq),fee=(r.entry,r.exit),two=(r.ta2 if r.ta2>0 else r.buyq,r.tb2 if r.tb2>0 else r.selq),
             deep=(r.buyq*(1+bin_(r.qty/max(r.taq,1),BU)/100),r.selq*(1-bin_(r.qty/max(r.tbq,1),SE)/100))).items():
            q=afford(c[k],bp,day); n=q*(sp-bp)-(fees(q,q*bp,True,day)+fees(q,q*sp,False,day) if q else 0)
            c[k]+=n; o['n_'+k]=n; o['p_'+k]=n/(q*bp)*100 if q else 0.; o['q_'+k]=q
        rows.append((r.Index,o))
    S[(day,b)]=c
x=pd.DataFrame([o for _,o in rows],index=[i for i,_ in rows]); d=d.join(x)
P=pd.DataFrame(S).T.rename_axis(['day','book']); P=(P/1e5-1)*100; P.to_csv('daypct.csv')
chk=d[(d.tf==False)].groupby(['day','book']).cap.last(); e=(P.rule*1e3+1e5).reindex(chk.index)-chk; print('own record rebuilt: max Rs diff',e.abs().max().round(2),'books-days off >1:',(e.abs()>1).sum(),'of',len(e)); print(e[e.abs()>1].head(12))
d.to_csv('tr.csv',index=False); d['dist']=~d.duplicated(['day','key','t_in','t_out'])
n=len(d); print(n,'rows',d.dist.sum(),'distinct')
for nm,z in(('rows',d),('distinct',d[d.dist])):
    w=z.ret>0; h=z.p_hon>0
    print(nm,len(z),'rule mean',z.ret.mean().round(3),'quotes',z.ret_q.mean().round(3),'fee only',z.p_fee.mean().round(3),'honest',z.p_hon.mean().round(3),'deep',z.p_deep.mean().round(3),'2s later',z.p_two.mean().round(3),'| won',w.sum(),h.sum(),'win->loss',(w&~h).sum(),'loss->win',(~w&h).sum(),'win->loss by quotes alone',(w&(z.ret_q<=0)).sum())
z=d[d.dist]; print('rule fill was BELOW bid at buy',(z.entry<z.eb).mean().round(3),'above ask',(z.entry>z.ea).mean().round(3),'sale above ask',(z.exit>z.xa).mean().round(3),'below bid',(z.exit<z.xb).mean().round(3))
g=(z.ret-z.p_hon); print('gap per trade',g.describe(percentiles=[.01,.05,.5,.95,.99]).round(2).to_dict())
A=d.book.str.startswith(('conductor','trial_')); T=[]
for b,g in d.groupby('book'):
    p=P.xs(b,level='book'); s=(g.ret>0)&(g.p_hon<=0)
    T.append(dict(book=b,acct=b.startswith(('conductor','trial_')),days=len(p),n=len(g),won=(g.ret>0).sum(),won_h=(g.p_hon>0).sum(),flip=s.sum(),back=((g.ret<=0)&(g.p_hon>0)).sum(),
      mean=g.ret.mean(),mean_q=g.ret_q.mean(),mean_h=g.p_hon.mean(),tot=p.rule.sum(),fee=p.fee.sum(),hon=p.hon.sum(),deep=p.deep.sum(),two=p.two.sum(),dgreen=(p.rule>0).sum(),dgreen_h=(p.hon>0).sum()))
T=pd.DataFrame(T); T['gap']=T.tot-T.hon; s=~T.acct
for c in('tot','hon'): T['rk_'+c]=T[c].where(s).rank(ascending=False)
for c in('mean','mean_h'): T['rk_'+c]=T[c].where(s).rank(ascending=False)
T.round(3).to_csv('books.csv',index=False)
