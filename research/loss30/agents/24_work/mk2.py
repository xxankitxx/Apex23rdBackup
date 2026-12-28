"""two-year trades of rebuildable books -> two.pkl (book,day,a,z seconds after 09:15,s,cost) and prices facts"""
import pickle,glob,os,csv,numpy as np,pandas as pd
W='D:/ApexOptions/research/shadow30/agents/'; C="C:/Users/Ankit Madhogaria/AppData/Local/Temp/claude/s/656832260553/scratchpad/c09"; T=[]
def add(b,d,a,z,s,c): T.append((b,d,int(a),int(max(z,a+1)),int(s),float(c)))
hm=lambda x:int(x[:2])*3600+int(x[3:5])*60+int(x[6:8])-33300
for r in csv.DictReader(open('D:/ApexOptions/research/live23dec/M/trades_hist2.csv')):
    if r['mode']=='path': add({'apex_edge':'apex_edge','spot_orb45':'orb_right'}[r['book']],r['day'],hm(r['time_in']),hm(r['time_out']),1 if r['side']=='CE' else -1,r['net_ret'])
for f in glob.glob(W+'02_work/h_2*.pkl'):
    R,_,_=pickle.load(open(f,'rb'))
    for n,k in ((('I6',720),'spot_ft_prem10'),(('I6c',720),'ctl_ft_random_side'),(('I8','40/20'),'ft_40_20'),(('I7','mid'),'orbfade')):
        for t in R.get(n,[]): add(k,t['day'],t['t_in'],t['t_out'],t['sg'],t['cost'])
S,o,_=pickle.load(open(W+'03_work/two_hist.pkl','rb'))
for (i,n,b,d),v in o.items():
    k={('0 base','old','t12'):'spot_dc12_t12',('0 base','old','first'):'spot_dc12_t12_first',('8 fade the runaway','15 pts','t12'):None}.get((i,n,b))
    if k:
        for t in v: add(k,d,(t[0]+1)*60,t[2]*60,t[1],t[3])
R,_,used=pickle.load(open(W+'09_work/bench2.pkl','rb'))
for n,k in (('sq base','sq_expand'),('rv base','rev_fbreak'),('nb base','noise_brk'),('iv hold 1','itm_vw'),('ch base','ch_break')):
    print(k,'no sale time',sum(t[5] is None for t in R[n]),[t for t in R[n] if t[5] is None][:2])
    for t in R[n]:
        if t[5] is not None: add(k,t[0],t[1]+60,t[5],t[2],t[4])
x=pd.read_csv(W+'05_work/two.csv'); x=x[x.idea=='base']
for t in x.itertuples(): add('t28_gap_normal',t.day,(t.m+1)*60,t.j*60+30,1,t.cost)
# Leader (07's rules), two fades, random: with their sale times
src=open(W+'07_work/two.py').read(); exec(src[src.index('def exX'):src.index("X=[d for d in days")]); COST=.51; rng=np.random.default_rng(24); P={}
def br(o,q,up,dn,mx):
    e=o[q,0]
    for m in range(q,min(q+mx,365)):
        if o[m,2]<=e*(1-dn): return min(1-dn,o[m,0]/e if m>q else 9)-1,m
        if o[m,1]>=e*(1+up): return max(1+up,o[m,0]/e if m>q else 0)-1,m
    m=min(q+mx,365); return o[m,0]/e-1,m
days=sorted(f[:10] for f in os.listdir(C) if f.startswith('20'))
for d in days:
    z=np.load(f'{C}/{d}.npz'); sp=pd.DataFrame(z['sp']).ffill().bfill().values.astype(float)
    if np.isfinite(z['sp'][:,3]).sum()<300: continue
    O={(int(k[:-1]),k[-1]):i for i,k in enumerate(z['k'])}; A=z['o'].astype(float); cc={}
    def opt(m,s,w=50):
        k=(int(round(sp[m,3]/50)*50-s*w),'c' if s>0 else 'p')
        if k not in O: return None
        if k not in cc:
            a=A[O[k]][:,:4].copy(); c=pd.Series(a[:,3]).ffill().values
            for q in range(4): a[:,q]=np.where(np.isfinite(a[:,q]),a[:,q],c)
            cc[k]=a
        a=cc[k]; return a if np.isfinite(a[m-2:m+8]).all() and a[m+1,0]>5 else None
    zero=str(z['exp'])==d; k=int(round(sp[5,3]/50)*50); a,b=O.get((k,'c')),O.get((k,'p'))
    P[d]=(A[a,5,3]+A[b,5,3] if a is not None and b is not None else np.nan,str(z['exp']))
    if zero:
        m=11
        while m<325:
            c=sp[m,3]; v=c-sp[m-3,3]; s=1 if c>sp[m-10:m,1].max() and v>=20 else -1 if c<sp[m-10:m,2].min() and -v>=20 else 0; o=opt(m,s) if s else None
            if o is None: m+=1; continue
            r,q=exX(o,sp,m+1,s); add('leader',d,(m+1)*60,q*60+30,s,100*r-COST); m=max(m+1,q+1)
    else:
        arm=None; free=0
        for m in range(21,345):
            c=sp[m,3]; v=c-sp[m-20,3]; s=1 if c>sp[m-20:m,1].max() and v>=40 else -1 if c<sp[m-20:m,2].min() and -v>=40 else 0
            if s:
                if arm is None or arm[0]!=s: arm=[s,sp[m-20,3],c,c,m]
                else: arm[2]=max(arm[2],c) if s>0 else min(arm[2],c); arm[3]=arm[2]
                continue
            if arm is None: continue
            if m-arm[4]>15: arm=None; continue
            s=arm[0]; e0=arm[2]; arm[2]=max(e0,c) if s>0 else min(e0,c); arm[3]=min(arm[3],c) if s>0 else max(arm[3],c); imp=abs(arm[2]-arm[1]); ret=abs(arm[2]-arm[3])
            if imp<=0 or ret<.5*imp: continue
            if ret>.75*imp: arm=None; continue
            if (c-arm[3])*s>=5:
                arm=None; o=opt(m,s) if m>=free else None
                if o is None: continue
                r,q=exN(o,sp,m+1,s); add('leader',d,(m+1)*60,q*60+30,s,100*r-COST); free=q+1
    m=13; b30=0                                    # fade of a 12-minute break (range book) and fade of a 30-minute, 0.35 % run
    while m<345:
        c=sp[m,3]; s=-1 if c>sp[m-12:m,1].max() else 1 if c<sp[m-12:m,2].min() else 0; o=opt(m,s,0) if s else None
        if o is None: m+=1; continue
        r,q=br(o,m+1,.2,.1,30); add('fade12',d,(m+1)*60,q*60+30,s,100*r-COST); m=q+1
    m=31
    while m<345:
        v=(sp[m,3]/sp[m-20,3]-1)*100; s=-1 if v>=.3 else 1 if v<=-.3 else 0; o=opt(m,s,0) if s else None
        if o is None: m+=1; continue
        r,q=br(o,m+1,.2,.1,30); add('fade20',d,(m+1)*60,q*60+30,s,100*r-COST); m=q+20
    for m in np.sort(rng.integers(11,340,6)):
        s=int(rng.choice([1,-1])); o=opt(m,s)
        if o is not None: r,q=br(o,m+1,.2,.1,30); add('random',d,(m+1)*60,q*60+30,s,100*r-COST)
X=pd.DataFrame(T,columns='book day a z s cost'.split()); X=X[(X.day<'2026-10-17')&np.isfinite(X.cost)]
rows=[]                                            # one position at a time inside each book
for (b,d),g in X.sort_values('a').groupby(['book','day'],sort=False):
    f=-1
    for r in g.itertuples(index=False):
        if r.a>=f: rows.append(r); f=r.z
X=pd.DataFrame(rows,columns=X.columns); X.to_pickle('two.pkl'); pickle.dump(P,open('strad.pkl','wb'))
g=X.groupby('book'); print(g.agg(days=('day','nunique'),n=('cost','size'),lost=('cost',lambda v:(v<=0).sum()),avg=('cost','mean')).round(2).to_string())
