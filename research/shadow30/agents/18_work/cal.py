# which minute rebuild finds the Leader's live normal-day buys? (46 taped days, forward from pairs, within 2 minutes)
from lib import *
exec(open('live4.py').read().split("y=bk('c20_9y')")[0]); sys.argv=['x','C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/hist']; exec(open('two2.py').read().split("if __name__")[0].split('exec(src)')[1].join(['','']) if 0 else open('two2.py').read()[open('two2.py').read().index('def leader'):open('two2.py').read().index('if __name__')])
y=bk('c20_9y')
for w in ('close','range'):
    hit=n=sig=0
    for d in E16+L30:
        g=y[(y.day==d)&(y.dte>0)]
        if not (T[T.day==d].dte>0).all(): continue
        F=pd.Series(fwd(d)[0]).ffill().values[900:900+22500].reshape(375,60); sp=np.stack([F[:,0],F.max(1),F.min(1),F[:,-1]],1); L=leader(sp,w); sig+=len(L)
        for r in g.itertuples(): n+=1; m=(r.i-900)/60; hit+=any(abs(a+1-m)<=2 and s==(1 if r.rr=='CE' else -1) for a,s,_ in L)
    print(w,'signals',sig,'live buys',n,'found',hit)
