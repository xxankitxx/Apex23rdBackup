"""two years, J1-J4, J6-J8. hist.py YYYY-MM YYYY-MM -> h_<from>.pkl (same rebuilt seconds as last night's 02)"""
import sys,os; lo_,hi_=sys.argv[1:3]
sys.path.insert(0,'D:/ApexOptions/research/live23dec/M'); sys.dont_write_bytecode=True
HERE='D:/ApexOptions/research/loss30/agents/02_work'; os.makedirs(HERE+'/apexdata',exist_ok=True)
src=open('D:/ApexOptions/research/live23dec/M/sim.py',encoding='utf-8').read(); import re,types
src=re.sub(r'SCR = r".*?"',lambda m:f'SCR = r"{HERE}/apexdata"',src).replace('"8996"','"9720"')
sim=types.ModuleType('sim'); sim.__file__='D:/ApexOptions/research/live23dec/M/sim.py'; sys.modules['sim']=sim; sys.argv=['sim.py']; exec(compile(src,'sim','exec'),sim.__dict__)
import idx_error,pickle,pandas as _pd
def tab(n,o=sim.tab):
    if n!='opt' or n in sim._T: return o(n)
    d=_pd.read_parquet(os.path.join(sim.H1,'opt.parquet'),filters=[('ts','>=',lo_+'-01'),('ts','<',hi_+'-32')]); d['m']=d.ts.str[11:13].astype(int)*60+d.ts.str[14:16].astype(int)-555; d=d[(d.m>=0)&(d.m<sim.NB)]
    e=d.groupby('day').expiry.transform('min'); d=d[d.expiry==e]; sim._T[n]={k:g.drop(columns=['ts','day']).copy() for k,g in d.groupby('day')}; return sim._T[n]
sim.tab=tab
from lb import *
sim.spot_from_fut=idx_error.anchored; rng=np.random.default_rng(7); R={}; days=[]; ad=lambda n,t:R.setdefault(n,[]).extend(t)
def ft(d,ctl=False):
    S=d.S; out=[]; i=720; best={}; E=min(21900,len(S)-62); H,Lo=d.H[720]
    while i<E:
        up=S[i:E]>H[i:E]; dn=S[i:E]<Lo[i:E]
        if 1 in best: up&=S[i:E]>best[1]
        if -1 in best: dn&=S[i:E]<best[-1]
        c=[(x,sg) for sg,m in((1,up),(-1,dn)) if (x:=f1(m,i)) is not None]
        if not c: break
        x,sg=min(c); s2=int(rng.choice([1,-1])) if ctl else sg; p=pick(d,x,s2)
        if p is None: i=x+30; continue
        q=p[2]; b=x+1; en=len(S)-3; seg=q[0][b+1:en]; m=(seg>=q[0][b]*1.1)|(seg<=q[0][b]*.9); y=f1(m,b+1); j=y if y is not None else en-1; f=lambda j:float((q[2][j+1]/q[1][b]-1)*100-d.cost)
        lev=S[x] if ctl else (H[x] if sg>0 else Lo[x]); upx=np.fmax.accumulate(q[2][b:j+1])>=q[1][b]*1.01; best={sg:float(np.max(S[b:j+1]*sg)*sg)}
        o=dict(day=d.day,t_in=b,t_out=j+1,sg=s2,cost=f(j),peak_bid=0.,n300=float((S[x]-S[x-300])*s2),x120=xs(q[0],S,x),ex=[bool(S[x]*sg>=np.max(S[max(0,x-w):x]*sg)) for w in(1800,3600,30000)])
        for cc in(5,10,15): z=f1(((S[b:j+1]-lev)*s2<=-cc)&~upx,b); o[f'c{cc}']=o['cost'] if z is None else f(z)
        out.append(o); i=j+2
    return out
for day in sorted(x for x in sim.tab('opt') if lo_<=x[:7]<=hi_):
    x=sim.load_hist(day)
    if isinstance(x,str): continue
    d=Hist(x,None); S=d.S; days.append(day); hi,lo=float(S[:OR].max()),float(S[:OR].min()); b=orb(d,hi,lo); ad('orb',b)
    for P in(150,180,210): ad(('J6',P),orb(d,hi,lo,P))
    for s in(5,10,20): ad(('J8',s),orb(d,hi,lo,second=s))
    for t in b:
        for i in rng.integers(OR,LAST,4):
            c=one(d,int(i),t['sg'],hi,lo,lev=S[i])
            if c is None: continue
            for P in(150,180,210):
                z=one(d,int(i),t['sg'],hi,lo,P,lev=S[i]); 
                if z: c[f'P{P}']=z['cost']
            ad('ctl',[c])
    s=pd.Series(S).shift(1).rolling(720,min_periods=715); d.H={720:(s.max().values,s.min().values)}
    ad('spot_ft_prem10',ft(d)); ad('random_entry',ft(d,True))
pickle.dump((R,days),open(HERE+f'/h_{lo_}.pkl','wb')); print(lo_,len(days),{k:len(v) for k,v in R.items()},flush=True)
