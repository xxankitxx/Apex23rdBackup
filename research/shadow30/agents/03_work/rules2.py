from sim import *
import pickle
R={'t12':dict(ext=5.),'first':dict(ext=0.)}
NEW=[('7b failed retest, other side',f'{e} pts','t12',dict(failb=e)) for e in(3,6,10)]+[('8 fade the runaway',f'{e} pts','t12',dict(fade=e)) for e in(10,15,20)]
S=[('0 base','old',b,{}) for b in R]
for b in R:
    S+=[('1 wider trail',n,b,k) for n,k in(('20 pts',dict(trail=20.)),('30 pts',dict(trail=30.)),('0.6 x range',dict(trel=.6)))]
    S+=[('2 quiet spell',f'{m} min',b,dict(quiet=m*60)) for m in(20,40,60)]
    S+=[('3 longer range',n,b,dict(w=w)) for n,w in(('30 min',1800),('60 min',3600),('day','day'))]
S+=[('4 trend hour',str(e),'first',dict(er=e)) for e in(.25,.35,.45)]
S+=[('5 hold outside',f'{e} s','first',dict(hold=e)) for e in(15,30,60)]
S+=[('6 runaway added',f'{e} pts','t12',dict(runaway=e)) for e in(10,15,20)]
S+=[('7 failed break added',f'{e} pts','t12',dict(failed=e)) for e in(3,6,10)]
S0L,out,C=pickle.load(open('rules.pkl','rb')); S0L=[(('7a failed break (never fires)' if a[0]=='7' else a),*r) for a,*r in S0L]; out={(('7a failed break (never fires)' if k[0][0]=='7' else k[0]),*k[1:]):v for k,v in out.items()}; S=NEW
for day in B.days():
    if day=='2026-12-03': continue
    s=Day(day)
    for idea,n,b,k in S: out[(idea,n,b,day)]=frame(day,run(s,**{**R[b],**k}))
pickle.dump((S0L+NEW,out,C),open('rules2.pkl','wb')); print('done',len(out))
