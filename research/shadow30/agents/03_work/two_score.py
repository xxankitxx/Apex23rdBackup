import pickle,numpy as np,sys
rng=np.random.default_rng(1)
import sqlite3
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries")); 
TE={'2026-10-19':0}
def dy(t): return 100*(np.prod([1+x[3]/100 for x in t])-1) if t else 0.
for MODE in('tape','hist'):
    S,out,ctl=pickle.load(open(f'two_{MODE}.pkl','rb')); days=sorted({k[3] for k in out}); print('\n====',MODE,len(days),days[0],days[-1])
    base={b:{d:out[('0 base','old',b,d)] for d in days} for b in('t12','first')}
    for i,n,b,k in S:
        o=base[b]; x={d:out[(i,n,b,d)] for d in days}; v=np.array([t[3] for d in days for t in x[d]]); 
        A=np.array([dy(o[d]) for d in days]);C=np.array([dy(x[d]) for d in days]); z=C-A; m=np.array([z[rng.integers(0,len(z),len(z))].mean() for _ in range(1000)]); sm=np.array([sum(t[3] for t in x[d]) for d in days]); h=len(z)//2
        ba={(d,t[0]) for d in days for t in o[d]}; ad=np.array([t[3] for d in days for t in x[d] if (d,t[0]) not in ba]); xs={(d,t[0]) for d in days for t in x[d]}; wl=sum(t[3]>0 and (d,t[0]) not in xs for d in days for t in o[d]); lg=sum(t[3]<=0 and (d,t[0]) not in xs for d in days for t in o[d])
        ov=np.array([t[3] for d in days for t in o[d]]); drop=''
        if len(v)<len(ov):
            q=[]
            for _ in range(40):
                p=len(v)/len(ov); q.append(np.mean([dy([t for t in o[d] if rng.random()<p]) for d in days])-A.mean())
            drop=f' randdrop {np.mean(q):+.1f} beats {np.mean(np.array(q)<z.mean())*100:.0f}%'
        lt=[t[3] for d in days for t in x[d] if t[5] in('RUNAWAY','FAILED','FADE')]
        print(f"{i:29}{n:12}{b:6} n {len(v):6} lost {100*(v<=0).mean():.0f}% avg {v.mean():+.3f} beforecost {v.mean()+.51:+.3f} day {C.mean():+6.2f} losedays {(C<0).sum()} gain {z.mean():+.2f} ({np.percentile(m,5):+.2f},{np.percentile(m,95):+.2f}) odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f} halves {z[:h].mean():+.2f} {z[h:].mean():+.2f} winLost {wl} losersGone {lg}{drop}"+(f' | new kind {len(lt)} avg {np.mean(lt):+.3f}' if lt else ''))
    c={}
    for d,n,x in ctl: c.setdefault(n,[]).append(x)
    print('random minutes',{n:(len(x),round(float(np.mean(x)),3)) for n,x in c.items()})
    if MODE=='hist': 
        for b in('t12','first'):
            for z in(0,1):
                for i,n in(('0 base','old'),('4 trend hour','0.25'),('4 trend hour','0.35'),('4 trend hour','0.45'),('3 longer range','day'),('1 wider trail','30 pts'),('1 wider trail','20 pts')):
                    if (i,n,b,days[0]) in out:
                        D=[d for d in days if (EXP[d]==d)==bool(z)]; v=np.array([t[3] for d in D for t in out[(i,n,b,d)]]); print('expiry' if z else 'normal',b,i,n,len(D),'days',len(v),'avg %+.3f'%v.mean(),'day',round(np.mean([dy(out[(i,n,b,d)]) for d in D]),2))
        # trades on normal days: with the last hour or not; and the expiry afternoon
        for b in('t12',):
            for nm,f in(('expiry before 11:30',lambda t:t[0]<135),('expiry after 11:30',lambda t:t[0]>=135)): v=np.array([t[3] for d in days if EXP[d]==d for t in base[b][d] if f(t)]); print(nm,len(v),'avg %+.3f'%v.mean())
