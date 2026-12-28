from sim import *
import pickle
R={'t12':dict(ext=5.),'first':dict(ext=0.)}
S=[('0 base','old',b,{}) for b in R]
for b in R:
    S+=[('1 wider trail',n,b,k) for n,k in(('20 pts',dict(trail=20.)),('30 pts',dict(trail=30.)),('0.6 x range',dict(trel=.6)))]
    S+=[('2 quiet spell',f'{m} min',b,dict(quiet=m*60)) for m in(20,40,60)]
    S+=[('3 longer range',n,b,dict(w=w)) for n,w in(('30 min',1800),('60 min',3600),('day','day'))]
S+=[('4 trend hour',str(e),'first',dict(er=e)) for e in(.25,.35,.45)]
S+=[('5 hold outside',f'{e} s','first',dict(hold=e)) for e in(15,30,60)]
S+=[('6 runaway added',f'{e} pts','t12',dict(runaway=e)) for e in(10,15,20)]
S+=[('7 failed break added',f'{e} pts','t12',dict(failed=e)) for e in(3,6,10)]
out={}; ctl=[]
for day in B.days():
    if day=='2026-12-03': continue
    s=Day(day)
    for idea,n,b,k in S: out[(idea,n,b,day)]=frame(day,run(s,**{**R[b],**k}))
    r=np.random.default_rng(int(day.replace('-',''))); H,L=s.hilo(720)
    for i in r.integers(S0+660,s.end-60,60):
        d=int(r.choice([-1,1])); i=int(i)
        if s.age[i]>5: continue
        for n,t in(('12',12.),('20 pts',20.),('30 pts',30.),('0.6 x range',max(12.,.6*(H[i]-L[i])))):
            z=trade(s,i,d,t,True,'R')
            if z: ctl.append((day,n,i,z[6],z[10],z[5]-i))
pickle.dump((S,out,pd.DataFrame(ctl,columns='day set i cost gross hold'.split())),open('rules.pkl','wb')); print('done',len(out))
