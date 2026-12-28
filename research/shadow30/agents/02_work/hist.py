"""two years: usage hist.py YYYY-MM YYYY-MM. seconds rebuilt as live23dec/M/sim2.py. Writes h_<from>.pkl"""
import sys,os; lo_,hi_=sys.argv[1:3]
sys.path.insert(0,'D:/ApexOptions/research/live23dec/M'); sys.dont_write_bytecode=True
HERE='D:/ApexOptions/research/shadow30/agents/02_work'; os.makedirs(HERE+'/apexdata',exist_ok=True)
src=open('D:/ApexOptions/research/live23dec/M/sim.py',encoding='utf-8').read(); import re,types
src=re.sub(r'SCR = r".*?"',lambda m:f'SCR = r"{HERE}/apexdata"',src).replace('"8996"','"9720"')
sim=types.ModuleType('sim'); sim.__file__='D:/ApexOptions/research/live23dec/M/sim.py'; sys.modules['sim']=sim; sys.argv=['sim.py']; exec(compile(src,'sim','exec'),sim.__dict__)
import idx_error,pickle,numpy as np
from lib import *
def plain(fs,sb):
    F=fs[:sim.NB*60].reshape(sim.NB,60); w=np.arange(60)/59.0
    p=F+(sb[0]-F[:,0])[:,None]*(1-w)+(sb[3]-F[:,-1])[:,None]*w; p=np.clip(p,sb[2][:,None],sb[1][:,None]); return np.r_[p.ravel(),p[-1,-1]]
keep={}
def both(fs,sb): keep['S1']=plain(fs,sb); return idx_error.anchored(fs,sb)
sim.spot_from_fut=both; rng=np.random.default_rng(7); R={}; C={}; days=[]
def add(n,t): R.setdefault(n,[]).extend(t)
def brk(q,i,sg,tp,sl,end):
    """bracket: returns second sold"""
    L=q[0]; seg=L[i+1:end]; m=(seg>=L[i]*(1+tp/100))|(seg<=L[i]*(1-sl/100)); x=f1(m,i+1); return x if x is not None else end-1
def ft(d,win,tp,sl,ctl=False):
    """12-minute first touch, +tp/-sl; same side again only past the last trade's best; win = the longer window the break must also clear"""
    S=pd.Series(d.S); out=[]; i=600; best={}; E=15*60*60+25*60-33300; E=min(E,len(d.S)-3)
    while i<E-600:
        up=S.values[i:E-600]>d.H[win][0][i:E-600]; dn=S.values[i:E-600]<d.H[win][1][i:E-600]
        if 1 in best: up&=S.values[i:E-600]>best[1]
        if -1 in best: dn&=S.values[i:E-600]<best[-1]
        c=[(x,sg) for sg,m in((1,up),(-1,dn)) if (x:=f1(m,i)) is not None]
        if not c: break
        x,sg=min(c); s2=sg if not ctl else int(rng.choice([1,-1])); p=pick(d,x,s2)
        if p is None: i=x+30; continue
        q=p[2]; b=x+1; j=brk(q,b,s2,tp,sl,E); best={sg:float(np.max(d.S[b:j+1]*sg)*sg)}
        out.append(dict(day=d.day,t_in=b,t_out=j+1,sg=s2,cost=float((q[2][j+1]/q[1][b]-1)*100-d.cost),peak_bid=0.,tag='base')); i=j+2
    return out
for day in sorted(x for x in sim.tab('opt') if lo_<=x[:7]<=hi_):
    x=sim.load_hist(day)
    if isinstance(x,str): continue
    d=Hist(x,None); S=d.S; days.append(day); hi,lo=float(S[:OR].max()),float(S[:OR].min()); base=day_orb(d,hi,lo); add('right',base)
    for k in(5,10): add(f'b{k}',day_orb(d,hi,lo,None,hi+k,lo-k))
    for ru in RULES:
        t=day_orb(d,hi,lo,ru); add(ru,t); C.setdefault(ru,[]).extend(control(d,t,hi,lo,rng,8))
    d.S=keep['S1']; h1,l1=float(d.S[:OR].max()),float(d.S[:OR].min()); add('second',day_orb(d,h1,l1)); C.setdefault('miss',[]).append((day,hi-h1,l1-lo)); d.S=S
    s=pd.Series(S); d.H={}
    for w in(720,1800,3600,20000):
        r=s.shift(1).rolling(w,min_periods=600); d.H[w]=(r.max().values,r.min().values)
    d.H[720]=(s.shift(1).rolling(720,min_periods=715).max().values,s.shift(1).rolling(720,min_periods=715).min().values)
    for w in(1800,3600,20000): d.H[w]=(np.fmax(d.H[w][0],np.where(np.isfinite(d.H[720][0]),d.H[720][0],np.inf)),np.fmin(d.H[w][1],np.where(np.isfinite(d.H[720][1]),d.H[720][1],-np.inf)))
    for w in(720,1800,3600,20000): add(('I6',w),ft(d,w,10,10)); add(('I6c',w),ft(d,w,10,10,True))
    for tp,sl in((20,10),(20,20),(40,20)): add(('I8',f'{tp}/{sl}'),ft(d,720,tp,sl)); add(('I8c',f'{tp}/{sl}'),ft(d,720,tp,sl,True))
    if not d.zero:                                                            # orbfade: first minute close outside 09:15-09:30, to 11:45, bought against it
        H,L=float(S[:900].max()),float(S[:900].min()); m=np.arange(959,9000,60); c=S[m]; w=np.where((c>H)|(c<L))[0]
        if len(w):
            i=int(m[w[0]]); sg=-1 if S[i]>H else 1
            for nm,g,ii in [('book',sg,i)]+[('ctl',int(rng.choice([1,-1])),int(rng.integers(959,9000))) for _ in range(5)]:
                p=pick(d,ii,g)
                if p is None: continue
                q=p[2]; b=ii+1; L0=q[0][b]; st=f1(q[0][b+1:END]<=L0*.9,b+1)
                for a,lv in(('mid',(H+L)/2),('far',H if g>0 else L),('60min',None)):
                    e=f1((S[b+1:END]-lv)*g>=0,b+1) if lv else b+3600
                    j=min(x for x in(st,e,END-1) if x is not None)
                    add(('I7' if nm=='book' else 'I7c',a),[dict(day=day,t_in=b,t_out=j+1,sg=g,cost=float((q[2][j+1]/q[1][b]-1)*100-.51),peak_bid=0.,tag='base')])
pickle.dump((R,C,days),open(HERE+f'/h_{lo_}.pkl','wb')); print(lo_,len(days),len(R['right']),flush=True)
