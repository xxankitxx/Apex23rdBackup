"""See RULE.md. Two-year test: Bank Nifty minute bars (history.db kind bnf) against the pair's simulated trades and random entries."""
import sqlite3,csv,collections,os,numpy as np,warnings; warnings.simplefilter("ignore")
R="D:/ApexOptions/research/"; NB=375; rng=np.random.default_rng(16)
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); EXP=dict(con.execute("select day,expiry from expiries"))
Tr=[r for r in csv.DictReader(open(R+"live23dec/M/trades_hist2.csv")) if r['mode']=='path' and r['day']<'2026-10-17' and r['net_ret']]
days=sorted({d for (d,) in con.execute("select day from expiries") if '2024-11-14'<=d<'2026-10-17'})
def arr(rows):
    a=np.full((NB,4),np.nan)
    for ts,*v in rows:
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB: a[m]=v
    for m in range(1,NB):
        if not np.isfinite(a[m,3]): a[m]=a[m-1,3]
    return a
def idx(k,d): return arr(con.execute("select ts,o,h,l,c from bars where kind=? and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(k,d+" 09:15",d+" 15:30")))
def states(b):
    """D1,D2 for an UP trade at the start of each minute: +1 with, -1 against, 0 mixed, 9 too early"""
    p=np.r_[np.nan,b[:-1,3]]; o=b[0,0]; L=lambda n:np.array([ (p[m]-(p[m-n] if m-n>=1 else o if m==n else np.nan)) for m in range(NB)])
    a=np.sign(p-o); s5=np.sign(L(5)); s15=np.sign(L(15)); d1=np.where(a==s5,a,0.); d1[~np.isfinite(s5)|~np.isfinite(a)]=9; d2=np.where(np.isfinite(s15),s15,9)
    return d1,d2
F="rand2y.npz"
if not os.path.exists(F):
    import sys,time; t0=time.time(); P="part_ret.npz"; ST=np.full((len(days),2,NB),9.); RET=np.full((len(days),2,NB),np.nan); a0=0
    if os.path.exists(P): z=np.load(P); ST,RET,a0=z["ST"],z["RET"],int(z["n"])
    for i,d in enumerate(days):
        if i<a0: continue
        if time.time()-t0>50: np.savez_compressed(P,ST=ST,RET=RET,n=i); print("part",i,"of",len(days)); sys.exit()
        b=idx('bnf',d); s=idx('spot',d)
        if np.isfinite(b[:,3]).sum()<300 or np.isfinite(s[:,3]).sum()<300: continue
        ST[i]=states(b); O={}
        for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")): O.setdefault((k,r),[]).append((ts,*v))
        O={k:arr(v) for k,v in O.items() if len(v)>200}
        for m in range(5,331):
            k=float(round(s[m-1,3]/50)*50)
            for j,r in enumerate(('call','put')):
                o=O.get((k,r))
                if o is None or not o[m,0]>5: continue
                e=o[m,0]; H,Lo=o[m:m+30,1]>=e*1.2,o[m:m+30,2]<=e*.9; h=np.argmax(H) if H.any() else 99; l=np.argmax(Lo) if Lo.any() else 99
                RET[i,j,m]=(100*(o[m+29,3]/e-1) if h==l==99 else 20. if h<l else -10.)-.51
    np.savez_compressed(F,days=np.array(days),ST=ST,RET=RET)
z=np.load(F); ST,RET=z["ST"],z["RET"]; ix={d:i for i,d in enumerate(z["days"])}; half=days[len(days)//2]
print("sessions",len(days),"with Bank Nifty and options",int(np.isfinite(RET).any((1,2)).sum()),"second half from",half)
T=[]
for r in Tr:
    h,m,s=map(int,r['time_in'].split(":")); q=h*60+m-555; c=1 if r['side']=='CE' else -1; i=ix[r['day']]
    st=[9 if x==9 else x*c for x in ST[i,:,q]]; T.append(dict(day=r['day'],i=i,b=r['book'],m=q,j=0 if c>0 else 1,x=float(r['net_ret']),s=st,h=int(r['day']>=half)))
NM={-1:"against",0:"mixed",1:"with",9:"too early"}
def rnd(L,D,g):
    v=[]
    for t in L:
        sg=1 if t['j']==0 else -1; rows=(np.arange(len(days))>=len(days)//2)==bool(t['h']); a=ST[rows][:,D,t['m']]; y=RET[rows][:,t['j'],t['m']]; k=(a!=9)&(a*sg==g)&np.isfinite(y)
        if k.any(): v.append(y[k].mean())
    return np.mean(v) if v else np.nan
def gap(L,D):
    dd=collections.defaultdict(lambda:[0,0,0,0])
    for t in L:
        if t['s'][D]==9: continue
        e=dd[t['i']]; o=0 if t['s'][D]==-1 else 2; e[o]+=t['x']; e[o+1]+=1
    a=np.array(list(dd.values()),float); q=a[rng.integers(0,len(a),(4000,len(a)))].sum(1); f=lambda v:v[...,0]/v[...,1]-v[...,2]/v[...,3]
    return "against minus the rest %+.2f (%+.2f to %+.2f)"%(f(a.sum(0)),*np.nanpercentile(f(q),[2.5,97.5]))
if __name__=="__main__":
    for D in (0,1):
        print("\n=====","D1 open+5 min" if D==0 else "D2 last 15 min")
        for nm,f in (("PAIR",lambda t:1),("Pullback",lambda t:t['b']=='apex_edge'),("Opening range",lambda t:t['b']=='spot_orb45')):
            for hn,hf in (("both",None),("first half",0),("second half",1)):
                L=[t for t in T if f(t) and (hf is None or t['h']==hf)]; print(nm,hn,"trades",len(L),"|",gap(L,D))
                for g in (-1,0,1,9):
                    x=np.array([t['x'] for t in L if t['s'][D]==g])
                    if len(x): print("   %-9s n %4d lost %4d (%.0f %%) won %4d mean %+.2f sum %+.0f"%(NM[g],len(x),(x<=0).sum(),100*(x<=0).mean(),(x>0).sum(),x.mean(),x.sum()),"" if g==9 else "| random same side+minute %+.2f"%rnd([t for t in L if t['s'][D]==g],D,g))
