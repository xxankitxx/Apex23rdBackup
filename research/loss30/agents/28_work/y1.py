# two years, own rebuild of the facts for stored trades + own random entries + a simple Leader + orbfade with real-like exits. arg = part 0..5
import sys,json,glob,pickle,sqlite3,math,numpy as np,pandas as pd
from scipy.special import ndtr
P=int(sys.argv[1]); W='D:/ApexOptions/research/loss30/agents/28_work/'; S='D:/ApexOptions/research/shadow30/agents/'
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
T={}
for l in open(S+'01_work/hist.jsonl'):
    r=json.loads(l)
    for b in ('apex_edge','edge_gate_only','edge_bracket_only','spot_pb45','edge_breakout','spot_dc12_t12','R|bracket'):
        for x in r.get('c',{}).get(b) or []: T.setdefault(r['day'],[]).append((b,x[0],x[1],1 if x[2]=='CE' else -1,float(x[3]),x[4]))
    T.setdefault(r['day'],[])
FA={}
for f in glob.glob(S+'02_work/h_*.pkl'):
    R=pickle.load(open(f,'rb'))[0]
    for x in R['right']: T.setdefault(x['day'],[]).append(('orb_right',x['t_in'],x['t_out'],x['sg'],float(x['K']),x['cost']))
    for x in R[('I7','mid')]: FA[x['day']]=x
def bs(s,k,t,v,ce):
    q=v*math.sqrt(t); d=(math.log(s/k)+.5*q*q)/q; c=s*ndtr(d)-k*ndtr(d-q); return c if ce else c-s+k
def iv(p,s,k,t,ce):
    lo,hi=.005,3.
    if not p>bs(s,k,t,lo,ce): return np.nan
    for _ in range(26):
        m=(lo+hi)/2
        if bs(s,k,t,m,ce)<p: lo=m
        else: hi=m
    return lo
def ffill(a): return pd.Series(a).ffill().bfill().to_numpy()
def zser(p):   # apex/engine/domino.py: 15 s change over the running mean size (half-life 20 min, seed 4, floor 5); starts at 15 s
    r=np.full(len(p),np.nan); r[15:]=p[15:]-p[:-15]; v,n=4.,0; z=np.zeros(len(p)); A=1-2**(-1/1200)
    for i in range(30,len(p)):
        x=r[i]
        if x==x: n+=1; v+=max(1/(n+1),A)*(abs(x)-v); z[i]=x/max(v,5.)
    return z
def runx(o,sp,q,s,kind):
    """bought at minute q's open. kind br: +20/-10/30 min; n: c20_9y ordinary-day exits (15 % stop, floors, 40 pt trail, 90 min); e: expiry (15 %, 15 min, 25 pt trail)"""
    e=o[q,0]; pk=e; fl=-1; bs_=sp[q-1,3]; lp=0; N=dict(br=30,n=90,e=15)[kind]
    for n in range(N):
        m=q+n
        if m>=345: return o[345,0]/e-1,345
        O,H,L,C=o[m]
        if kind=='br':
            if L<=e*.9: return (.9 if n==0 else min(.9,O/e))-1,m
            if H>=e*1.2: return (1.2 if n==0 else max(1.2,O/e))-1,m
            continue
        st=max(.85,1+fl)
        if L<=e*st: return (st if n==0 else min(st,O/e))-1,m
        if H>pk: pk=H; lp=n
        g=pk/e-1
        if kind=='n':
            if g>=.08: u=(g-.25)/.25; fl=max(fl,max(.02,.55*g) if n-lp>=2 else .02 if g<.25 else max(.02,g*(.45+.25*u)) if g<.5 else .7*g)
        else:
            if g>=.6: fl=max(fl,.7*g)
            elif g>=.15: fl=max(fl,.02,.2*g)
        c=sp[m,3]; bs_=max(bs_,c) if s>0 else min(bs_,c)
        if (bs_-c)*s>=(40 if kind=='n' else 25): return o[min(m+1,374),0]/e-1,m+1
    return o[min(q+N,374),0]/e-1,q+N
days=sorted(T)[P::6]; OUT=[]; OF=[]
for d in days:
    e=EXP.get(d); 
    if e is None: continue
    sb=np.full((375,4),np.nan)
    for ts,*v in con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<375: sb[m]=v
    if np.isfinite(sb[:,3]).sum()<300: continue
    c=ffill(sb[:,3]); 
    for j in range(3): sb[:,j]=np.where(np.isfinite(sb[:,j]),sb[:,j],c)
    sb[:,3]=c
    f=sorted(glob.glob(f'D:/ApexOptions/data/research/hist1s/fut_*_x_0_{d}.parquet')); z=None
    if f:
        q=pd.read_parquet(f[0],columns=['datetime','close']); i=(pd.to_datetime(q.datetime)-pd.Timestamp(d+' 09:15:00')).dt.total_seconds().to_numpy().astype(int); a=np.full(22501,np.nan); ok=(i>=0)&(i<22501); a[i[ok]]=q.close.to_numpy(float)[ok]; fs=ffill(a); z=zser(fs)
        F=fs[:22500].reshape(375,60); w=np.arange(60)/59.; p=F+(sb[:,0]-F[:,0])[:,None]*(1-w)+(sb[:,3]-F[:,-1])[:,None]*w; sec=np.clip(p,sb[:,2:3],sb[:,1:2]).ravel()
    else: continue
    A={}
    for ts,k,r,*v in con.execute("select ts,strike,right,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(e,d+" 09:15",d+" 15:30")):
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<375: A.setdefault((k,1 if r=='call' else -1),np.full((375,4),np.nan))[m]=v
    def opt(k,s):
        a=A.get((float(k),s))
        if a is None or np.isfinite(a[:,3]).sum()<200: return None
        if not np.isfinite(a).all():
            c=ffill(a[:,3])
            for j in range(4): a[:,j]=np.where(np.isfinite(a[:,j]),a[:,j],c)
        return a
    dte=(np.datetime64(e)-np.datetime64(d)).astype(int); tau=lambda m:max(dte*1440+375-m,1)/1440/365
    def facts(a,s,K):   # a = signal second from 09:15; everything up to the last COMPLETED minute, price carried to the second by delta
        o=opt(K,s); m=a//60-1
        if o is None or m<11: return None
        C=o[:,3]; S=sb[:,3]; ce=s>0; v={}
        for w in (0,1,3,5): v[w]=iv(C[m-w],S[m-w],K,tau(m-w),ce)
        fair=lambda w:bs(S[m],K,tau(m),v[w],ce) if v[w]==v[w] else np.nan
        px=lambda t:C[max(t//60-1,0)]+s*.55*(sec[t]-S[max(t//60-1,0)])       # price carried to a second
        r=dict(z0=s*z[a],z1=s*z[a-1],z2=s*z[a-2],z3=s*z[a-3],over180=(C[m]/fair(3)-1)*100,over60=(C[m]/fair(1)-1)*100,div300=(v[0]-v[5])*100,div60=(v[0]-v[1])*100,avg10=(C[m]/C[m-9:m+1].mean()-1)*100,up300=(C[m]/C[m-5]-1)*100,dl=np.nan)
        lo=max(0,a-2700); w=sec[lo:a+1]*s; ex=lo+int(w.argmax()); og=lo+int((sec[lo:ex+1]*s).argmin()); u=np.flatnonzero((sec[og:ex+1]-sec[a])*s<=0)
        if ex<a-5 and len(u) and og+u[-1]>=60: t0=og+int(u[-1]); r['dl']=(px(a)/px(t0)-1)*100
        return r
    ex=e==d; rng=np.random.default_rng(int(d.replace('-','')))
    L_=list(T[d])
    for _ in range(24):      # own random control: any minute, any side, one strike in the money, Pullback's exits
        m=int(rng.integers(15,330)); s=int(rng.choice([1,-1])); K=round(sb[m-1,3]/50)*50-s*50; o=opt(K,s)
        if o is None or not o[m,0]>5: continue
        r,q=runx(o,sb,m,s,'br'); L_.append(('rnd_br',m*60,q*60+30,s,K,100*r-.51))
        r,q=runx(o,sb,m,s,'e' if ex else 'n'); L_.append(('rnd_leader',m*60,q*60+30,s,K,100*r-.51))
    # a simple Leader: expiry = new 10-min extreme and 20 points in 3 min; other days = half give-back of a 40-point move, 5-point turn
    c=sb[:,3]; free=0
    if ex:
        m=11
        while m<325:
            v=c[m]-c[m-3]; s=1 if c[m]>sb[m-10:m,1].max() and v>=20 else -1 if c[m]<sb[m-10:m,2].min() and -v>=20 else 0; K=round(c[m]/50)*50-s*50; o=opt(K,s) if s else None
            if o is None or not o[m+1,0]>5: m+=1; continue
            r,q=runx(o,sb,m+1,s,'e'); L_.append(('leader',(m+1)*60,q*60+30,s,K,100*r-.51)); m=max(m+1,q+1)
    else:
        arm=None
        for m in range(21,345):
            x=c[m]; v=x-c[m-20]; s=1 if x>sb[m-20:m,1].max() and v>=40 else -1 if x<sb[m-20:m,2].min() and -v>=40 else 0
            if s:
                if arm is None or arm[0]!=s: arm=[s,c[m-20],x,x,m]
                else: arm[2]=x; arm[3]=x; arm[4]=m
                continue
            if arm is None: continue
            if m-arm[4]>15: arm=None; continue
            s=arm[0]; arm[3]=min(arm[3],x) if s>0 else max(arm[3],x); im=abs(arm[2]-arm[1]); rt=abs(arm[2]-arm[3])
            if rt<.5*im: continue
            if rt>.75*im: arm=None; continue
            if (x-arm[3])*s>=5:
                arm=None; K=round(x/50)*50-s*50; o=opt(K,s) if m>=free else None
                if o is None or not o[m+1,0]>5: continue
                r,q=runx(o,sb,m+1,s,'n'); L_.append(('leader',(m+1)*60,q*60+30,s,K,100*r-.51)); free=q+1
    for b,a,u,s,K,cost in L_:
        r=facts(int(a),s,K)
        if r: OUT.append(dict(day=d,book=b,a=int(a),z_=int(u),s=s,K=K,cost=cost,exp=ex,**r))
    # E: orbfade from its own code: smoothed forward = futures (5 s mean), range 09:15-09:30, minute closes to 11:45
    if not ex:
        sm=pd.Series(fs).rolling(5,min_periods=1).mean().to_numpy(); hi,lo=sm[5:900].max(),sm[5:900].min(); hit=None
        for m in range(15,150):
            x=sm[m*60+59]; s=-1 if x>hi else 1 if x<lo else 0
            if s: hit=(m,s); break
        if hit:
            m,s=hit
            for nm,(mm,ss) in dict(fade=(m,s),follow=(m,-s),**{f'rnd{j}':(int(rng.integers(15,150)),int(rng.choice([1,-1]))) for j in range(6)}).items():
                K=round(sb[mm,3]/50)*50-ss*50; o=opt(K,ss)
                if o is None or not o[mm+1,0]>5: continue
                K0=round(sb[mm,3]/50)*50; o0=opt(K0,ss); r1,q1=runx(o,sb,mm+1,ss,'n'); r2,q2=runx(o0,sb,mm+1,ss,'br') if o0 is not None and o0[mm+1,0]>5 else (np.nan,mm+2)
                # 23/24's exit: middle of the range on Nifty, or -10 %
                mid=(sb[:15,1].max()+sb[:15,2].min())/2; en=o[mm+1,0]; r3=None
                for t in range(mm+1,345):
                    if o[t,2]<=en*.9: r3,q3=(.9 if t==mm+1 else min(.9,o[t,0]/en))-1,t; break
                    if (sb[t,3]-mid)*ss>=0: r3,q3=o[t+1,0]/en-1,t+1; break
                else: r3,q3=o[345,0]/en-1,345
                OF.append(dict(day=d,who=nm,m=mm+1,s=ss,real=100*r1-.51,real_out=q1,br=100*r2-.51,br_out=q2,mid=100*r3-.51,mid_out=q3))
pd.DataFrame(OUT).to_pickle(W+f'y{P}.pkl'); pd.DataFrame(OF).to_pickle(W+f'of{P}.pkl'); print(P,len(days),len(OUT),len(OF))
