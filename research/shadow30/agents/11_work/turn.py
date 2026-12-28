from lib import *; import sys,json,sqlite3
MODE=sys.argv[1]; SET=[('plain',0.),('turn20',.2),('turn35',.35)]; FEE=.51
def signals(c,em,W,Z,f,m0=61,m1=315):
    """c = Nifty minute closes from 09:15; returns [(minute whose close gave the signal, side)]. f=0 fade at once, else wait for f of the stretch back, 30 minutes at most."""
    out=[]; last={1:-999,-1:-999}; arm=None
    for m in range(W,m1):
        mv=c[m]-c[m-W]; s=-1 if mv>=Z*em else 1 if mv<=-Z*em else 0          # s = side bought
        if s and m-last[s]>=W:
            last[s]=m
            if f==0: out.append((m,s))
            else: arm=[s,c[m-W],c[m],m]
        if arm and f>0:
            s0,ref,ext,ma=arm; ext=min(ext,c[m]) if s0>0 else max(ext,c[m]); arm[2]=ext
            if m-ma>30: arm=None
            elif (c[m]-ext)*s0>=f*abs(ext-ref) and m>ma: out.append((m,s0)); arm=None
    return [(m,s) for m,s in out if m>=10]
R=[]; RND=[]
if MODE=='tape':
    lv=json.load(open('D:/ApexOptions/data/learning/day_levels.json')); 
    for d in B.days():
        D=B.day(d); ch=C(D); cs=[float(lv[k]['close']) for k in sorted(lv) if k<d and lv[k].get('close')][-21:]
        if len(cs)<11: print(d,'too few closes',len(cs)); continue
        sp=pd.Series(D.spot.astype(float)).ffill().values; c=sp[[SEC(9,15)+60*m+59 for m in range(375)]]; em=sp[SEC(9,15)+5]*np.std(np.diff(np.log(cs)),ddof=1)
        rg=np.random.default_rng(int(d.replace('-','')))
        for W,Z in((60,.7),(20,.6)):
            for nm,f in SET:
                fr=-1
                for m,s in signals(c,em,W,Z,f):
                    i=SEC(9,15)+60*(m+1)
                    if i<fr or i>SEC(14,45): continue
                    a=ch.atm(i,'CE' if s>0 else 'PE')
                    if a is None: R.append(dict(day=d,W=W,set=nm,miss=1)); continue
                    x,j=bracket(D,a[1],i,last=SEC(15,0)); fr=j; R.append(dict(day=d,W=W,set=nm,miss=0,t_in=float(D.base+i),i=i,s=s,cost=x,peak_bid=peak(D,a[1],i,j),dte=ch.dte,K=a[0]))
else:
    og=open('D:/ApexOptions/research/live23dec/N/orb_grid.py',encoding='utf-8').read().split('RULES=')[0]; exec(og); closes=[]
    dc=con.execute("select substr(ts,1,10),c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and substr(ts,12,5)='15:29' order by ts").fetchall(); allc=dict(dc); ks=sorted(allc)
    for d in days:
        sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
        if np.isfinite(sp[:,3]).sum()<300 or d not in EXP: continue
        ff(sp); cs=[allc[k] for k in ks if k<d][-21:]
        if len(cs)<11: continue
        c=sp[:,3]; em=sp[0,0]*np.std(np.diff(np.log(cs)),ddof=1); O={}
        def opt(K,r):
            if (K,r) not in O:
                a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(K),r,d+" 09:15",d+" 15:30"))); O[(K,r)]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
            return O[(K,r)]
        def trade(m,s,last=344):
            K=round(c[m]/50)*50; o=opt(K,'call' if s>0 else 'put')
            if o is None or not o[m+1,0]>5: return None
            a=m+1; e=o[a,0]; b=min(a+30,last); H,Lw=o[a:b,1]>=e*1.2,o[a:b,2]<=e*.9; h=np.argmax(H) if H.any() else 999; l=np.argmax(Lw) if Lw.any() else 999
            if h==l==999: return 100*(o[b-1,3]/e-1)-FEE,b
            return (20.-FEE if h<l else -10.-FEE),a+min(h,l)+1
        for W,Z in((60,.7),(20,.6)):
            for nm,f in SET:
                fr=-1
                for m,s in signals(c,em,W,Z,f):
                    if m+1<fr or m>329: continue
                    x=trade(m,s)
                    if x is None: R.append(dict(day=d,W=W,set=nm,miss=1)); continue
                    fr=x[1]; R.append(dict(day=d,W=W,set=nm,miss=0,t_in=float(m),s=s,cost=x[0],peak_bid=np.nan,dte=0 if EXP[d]==d else 1))
                    y=trade(m,-s)
                    if y: R[-1]['other']=y[0]
x=pd.DataFrame(R); x.to_pickle(f'turn_{MODE}.pkl'); print('missed',x.groupby(['W','set']).miss.sum().to_dict())
x=x[x.miss==0]; alld=sorted(x.day.unique()); rng=np.random.default_rng(4)
P=[('30',lambda z:z[z.day.isin(Q.L30)]),('early',lambda z:z[~z.day.isin(Q.L30)])] if MODE=='tape' else [('first yr',lambda z:z[z.day<alld[len(alld)//2]]),('second yr',lambda z:z[z.day>=alld[len(alld)//2]]),('both',lambda z:z)]
for (W,nm),z in x.groupby(['W','set']):
    for pn,f in P:
        for tn,q in(('all',f(z)),('expiry',f(z[z.dte==0])),('normal',f(z[z.dte>0]))):
            if len(q)<2: continue
            g=q.groupby('day').cost.agg(['sum','size']); i=rng.integers(0,len(g),(2000,len(g))); b=g['sum'].values[i].sum(1)/g['size'].values[i].sum(1)
            print(f"fade{W} {nm:7}{pn:10}{tn:7} trades {len(q):4} days {len(g):3} lost {(q.cost<=0).mean():.0%} avg {q.cost.mean():+.2f} ({np.percentile(b,5):+.2f} to {np.percentile(b,95):+.2f})"+(f" other side {q.other.mean():+.2f}" if 'other' in q else ''))
if MODE=='tape':
    b30=x
    for W in(20,60):
        base=x[(x.W==W)&(x.set=='plain')]
        for nm in('plain','turn20','turn35'): 
            n=x[(x.W==W)&(x.set==nm)]; log('7 fade after turn',f'{W} {nm}',f'fade{W}',base if nm!='plain' else base.iloc[:0],n)
            if nm!='plain': print(W,nm,J(base[base.day.isin(Q.L30)],n[n.day.isin(Q.L30)]))
    flush('rules_turn.csv')
