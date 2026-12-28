# Reads the visits written by strength.mjs. Groups and cuts as fixed in that file's heading. Whole days resampled, 2,000 draws, seed 195.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,sys,numpy as np
W,kind=sys.argv[1:3]; V=[];M=[]
for f in sorted(glob.glob(f'{W}/v_{kind}_*.json')):
    j=json.load(open(f)); V+=j['visits']; M+=j['mins']
rng=np.random.default_rng(195); nd=46 if kind=='real' else 10
draw=rng.multinomial(nd,np.ones(nd)/nd,size=2000)                       # how often each day is drawn
def per(day,v,m): return np.bincount(day[m],v[m],nd),np.bincount(day[m],minlength=nd).astype(float)
def share(day,v,m):
    a,n=per(day,v,m); return 100*a.sum()/n.sum(),100*(draw@a)/np.maximum(draw@n,1e-9)
rg=lambda b:np.percentile(b,[2.5,97.5]).round(1)
def auc(s,y,w=None):                                                     # chance that a held visit had the higher number; ties count half
    o=np.argsort(s,kind='stable'); s,y=s[o],y[o]; w=np.ones(len(s)) if w is None else w[o]
    u,b=np.unique(s,return_inverse=True); n1=np.bincount(b,w*y,len(u)); n0=np.bincount(b,w*(1-y),len(u)); c0=np.cumsum(n0)-n0
    return 100*((c0+.5*n0)*n1).sum()/(n1.sum()*n0.sum())
V=[v for v in V if v[10] in ('held','break','timeout')]
day=np.array([v[0] for v in V]); x=np.array([v[3] for v in V]); k=np.array([v[4] for v in V]); S=np.array([np.nan if v[7] is None else v[7] for v in V],float); D=np.array([v[8] for v in V])
how=np.array([v[10] for v in V]); y=(how=='held').astype(float); st=how=='timeout'; coin=np.clip((x+2)/4.5,0,1); bad=np.array([v[5]+v[6] for v in V]); al=np.ones(len(V),bool)
print(f'== {kind}: days {len(np.unique(day))}, settled visits {len(V)}, median start {np.median(x):.2f} widths; held {100*y.mean():.1f}% broke {100*(how=="break").mean():.1f}% stalled {100*st.mean():.1f}%; held of (held+broke) {100*y[~st].mean():.1f}%; coin toss from the same places {100*coin[~st].mean():.1f}%')
G=[('never held before',np.isnan(S)),('strength under 20',S<20),('20 to 39',(S>=20)&(S<40)),('40 or more',S>=40),('60 or more',S>=60)]
for name,m in G:
    if m.sum()<20: print('  ',name,m.sum()); continue
    a,b=share(day,y,m); c,e=share(day,y,m&~st); print(f'   {name:18s} visits {m.sum():5d} held {a:5.1f}% {rg(b)} | held of (held+broke) {c:5.1f}% {rg(e)} coin toss {100*coin[m&~st].mean():5.1f}%')
t=~np.isnan(S)
def diff(m1,m2,v=y):
    a,b=share(day,v,m1); c,e=share(day,v,m2); return round(a-c,1),rg(b-e)
print('   strong (40+) minus weak (<20), points of hold share',*diff(S>=40,S<20),'| without stalls',*diff((S>=40)&~st,(S<20)&~st))
print('   tested minus never tested',*diff(t,~t),'| without stalls',*diff(t&~st,~t&~st))
b=[auc(S[t],y[t],draw[i][day[t]].astype(float)) for i in range(300)]
print('   rank test on strength (50 = no information)',round(auc(S[t],y[t]),1),rg(b),'| depth',round(auc(D[t],y[t]),1),'| holds before',round(auc(k[t].astype(float),y[t]),1),'| failed or stalled before',round(auc(bad[t].astype(float),y[t]),1))
if kind=='real':
    for nm,m in (('Oct-Nov (28 days)',day<28),('December (18 days)',day>=28)): print('   ',nm,'strong minus weak',round(100*(y[m&(S>=40)].mean()-y[m&(S<20)].mean()),1),'visits',int((m&(S>=40)).sum()),int((m&(S<20)).sum()))
n3=k+bad; q=(n3==3); print('   levels showing exactly three tests:',int(q.sum()),'visits; printed "held 0,1,2,3 of 3":',np.bincount(k[q],minlength=4),'next visit held',[round(100*y[q&(k==i)].mean(),1) if (q&(k==i)).sum()>19 else None for i in range(4)])
m=np.array([[a[0],a[2],a[5]] for a in M],float); dy=m[:,0].astype(int); p=m[:,1]; r=m[:,2]
for lo in (.005,.5,1,2):
    j=(abs(p)>=lo)&(r!=0); h=(np.sign(p)==np.sign(r)).astype(float); a,b=share(dy,h,j); print(f'   futures points of {lo} or more: minutes {j.sum()}, index went that way five minutes later {a:.1f}% {rg(b)}, average move that way {(np.sign(p[j])*r[j]).mean():+.2f} pts')
print('   correlation points / next five minutes',round(float(np.corrcoef(p,r)[0,1]),3),'|points| p50/90/99/max',np.percentile(abs(p),[50,90,99,100]).round(2))
