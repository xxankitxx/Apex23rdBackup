# Second pass. Between two evidence rows the observer read one more publication (sometimes more) that left no row, and its exact
# time is not recorded. Here each of those is allowed to fall up to 0.3 s either side of its even place, and the search keeps the
# cheapest set of times that reproduces the evidence: every row's count of interruptions, and in every row with a breakdown whether
# the future was usable, `watch_s` and `gaps`. Output: one line for every restart.
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,gzip,sys,pickle,bisect,time
from collections import Counter
from rebuild import load,T,pubs
class Series:
    """Feed-table state as a function of time, from the recorded packets."""
    def __init__(s,P,tcol,vcol,pxcol=None,op=0):
        s.t=[];s.ltt=[];s.recv=[];s.px=[]; ltt=px=None
        for r in P:
            t,l=r[tcol],r[vcol]; d=int((l+19800)//86400); ok=True
            if ltt is not None:
                od=int((ltt+19800)//86400)
                if d<od: continue
                ok=not(d==od and l<ltt-2)
            if ok:
                ltt=l
                if pxcol is not None and r[pxcol]>0: px=r[pxcol]
            s.t.append(t);s.ltt.append(ltt);s.recv.append(t);s.px.append(px)
    def at(s,t): return bisect.bisect_right(s.t,t)-1
SH=[0,.04,-.04,.08,-.08,.13,-.13,.19,-.19,.26,-.26,.34,-.34]
def solve(dd,verbose=True,beam=60):
    day,op,E,P=load(dd); F=Series(P,1,6,2)
    I=None
    if dd=='24':
        Q=json.load(gzip.open('idx_24.json.gz','rt')); I=Series(Q,0,1)
    PB=pubs(E); t0=time.time()
    # state key: (dt,since,gaps,holdwhy,softkey,px) ; last ; stream ; soft count  -> (cost, events, holdt)
    S={(None,0,None,0):(0,None,None)}; worker=None; matched=miss=0; missed=[]; prevt=None; evlog=[]
    def flat(node):
        o=[]
        while node is not None: o.append(node[0]); node=node[1]
        return o[::-1]
    base=[]
    for t,r,a,b,k in PB:
        if b[4]!=worker:
            # a new observer process: every chart starts from nothing
            if worker is not None:
                best=min(S.items(),key=lambda x:x[1][0]); base+=flat(best[1][1]); d=best[0][0]
                base.append((t,'observer started again',0 if d is None else d[0]-d[1],True,None if d is None else d[0],None,None))
            worker=b[4]; S={(None,0,None,0):(0,None,None)}
        cand=[]
        if r is not None:
            cand=[(t,0.0),(t+.012,.01),(t+.03,.03)]
        else:
            lo,hi=a[1],b[1]
            cand=[(t+x,abs(x)) for x in SH if lo+.02<t+x<hi-.02] or [(t,0)]
        # A quote that lands in the 1 to 4 ms between reading the clock and reading the table has an age below zero, which the
        # publisher writes as `no age`: the future is then not usable for that publication. Tried only at a cost.
        lo,hi=(t,t+.004) if r is not None else (max(a[1]+.02,t-.34),min(b[1]-.02,t+.34))
        z=F.at(lo)+1
        while z<len(F.t) and F.t[z]<=hi:
            cand.append((F.t[z]-(.0005 if r is None else 0),(.5+abs(F.t[z]-t),'race',z))); z+=1
        N={}
        seenF={}
        for tt,c in cand:
            race=None
            if isinstance(c,tuple): c,_,race=c
            j=F.at(tt) if race is None else race; ii=I.at(tt) if I is not None and tt>=I.t[0] else None
            lag=None if ii is None else round(I.recv[ii]-I.ltt[ii],1)
            fut=None
            if j>=0:
                qa=tt-F.recv[j]; ta=tt-F.ltt[j]
                if r is not None: ta=t-F.ltt[j]; qa=max(0,t-F.recv[j]) if t-F.recv[j]>-.035 else t-F.recv[j]
                fut=(F.ltt[j],F.px[j],'quote mid-step') if race is not None else (F.ltt[j],F.px[j],'ok' if 0<=qa<=5 and 0<=ta<=5 and F.ltt[j]>=op else 'quote old' if not 0<=qa<=5 else 'stamp ahead' if ta<0 else 'no trade 5 s' if ta>5 else 'before open')
            if r is not None: halted=bool(r[8]); key=tuple(r[7][:2])
            else:
                key=tuple(a[7][:2]) if a[7][:2]==b[7][:2] else tuple(b[7][:2])
                if a[9] or b[9]: halted=bool(a[8]) if a[9] else False
                elif lag is not None: halted=lag<-1 or lag>5
                else: halted=bool(a[8] and b[8])
            sig=(fut,halted,key)
            if sig in seenF: continue
            seenF[sig]=1
            hw=None
            if halted:
                g=(r or a if (r or a)[9] else b)[9] if (r or a)[9] or b[9] else None
                hw='guard' if g else 'index stamp ahead'
            for (d,last,stream,soft),(cost,ev,ht) in S.items():
                nd=d; nl=last; ns=stream; nsoft=soft; e=ev; h=ht
                def hold(why):
                    global_=None
                if halted:
                    if last!=0 or soft==0 and False:
                        nsoft=soft+1
                    if d is not None and d[3] is None: nd=d[:3]+(hw,)+d[4:]; h=tt
                    nl=0; ns=None
                else:
                    if last and tt-last>4.5:
                        nsoft=soft+1
                        if d is not None and d[3] is None: nd=d[:3]+('publications stopped',)+d[4:]; h=tt
                    elif stream is not None and stream!=key:
                        nsoft=soft+1
                        if d is not None and d[3] is None: nd=d[:3]+('stream key',)+d[4:]; h=tt
                    ns=key; nl=round(tt,2)
                    if fut is None or fut[2]!='ok':
                        if nd is not None and nd[3] is None: nd=nd[:3]+(fut[2] if fut else 'quote old',)+nd[4:]; h=tt
                    else:
                        x=int(fut[0]); D=nd
                        if D is None or x<D[0]:
                            e=((tt,'first sample' if D is None else 'late print',0 if D is None else D[0]-D[1],True,None if D is None else D[0],x,None if D is None else D[3]),ev)
                            nd=(x,x,0,None,key,fut[1]); h=None
                        elif D[4]!=key or x-D[0]>5 or D[3] is not None:
                            e=((tt,D[3] or ('stream key' if D[4]!=key else 'print step over 5 s'),D[0]-D[1],False,D[0],x,h),ev)
                            nd=(x,x,D[2]+1,None,key,fut[1]); h=None
                        elif x!=D[0]: nd=(x,D[1],D[2],None,key,fut[1])
                q=(nd,nl,ns,nsoft); cc=cost+c
                if q not in N or N[q][0]>cc: N[q]=(cc,e,h)
        # evidence of this row
        if r is not None:
            soft=r[6]['soft']; Z={q:v for q,v in N.items() if q[3]==soft}
            if not Z: # keep, but take the evidence's count
                m=min(N.values(),key=lambda v:v[0]); Z={(q[0],q[1],q[2],soft):v for q,v in N.items()}
                missed.append((T(t),'interruptions',soft,sorted({q[3] for q in N})[:4]))
            if r[13] is not None and not r[8]:
                s=r[13]; got=s.get('fut') is not None
                W={}
                for q,v in Z.items():
                    d=q[0]; use=d is not None and d[3] is None
                    if got and use and s['watch_s']==d[0]-d[1] and s['gaps']==d[2]: W[q]=(v[0]+(0 if abs(s['fut']-d[5])<.01 else .5),)+v[1:]
                    elif not got and not use: W[q]=v
                if W: Z=W; matched+=1
                else:
                    miss+=1; best=min(Z.items(),key=lambda x:x[1][0]); d=best[0][0]
                    missed.append((T(t),'evidence',got and (s['watch_s'],s['gaps'],s['fut']),'rebuilt',None if d is None else (d[0]-d[1],d[2],d[3],d[5])))
                    if got:
                        j=F.at(t+.012); x=int(F.ltt[j]); Z={((x,x-s['watch_s'],s['gaps'],None,best[0][4-2] if False else tuple(r[7][:2]),s['fut']),round(t,2),tuple(r[7][:2]),soft):best[1]}
                    else:
                        Z={((d[:3]+(d[3] or 'unknown',)+d[4:]) if d else None,best[0][1],best[0][2],soft):best[1]}
            N=Z
        if len(N)>beam: N=dict(sorted(N.items(),key=lambda x:x[1][0])[:beam])
        S=N
    best=min(S.items(),key=lambda x:x[1][0]); base+=flat(best[1][1])
    if verbose:
        print(day,'rows with a breakdown matched',matched,'not',miss,'cost',round(best[1][0],1),round(time.time()-t0,1),'s')
        print(missed[:40]); print(Counter(x[1] for x in base),len(base))
    return base,missed,PB
if __name__=='__main__':
    dd=sys.argv[1]; b,m,PB=solve(dd); json.dump(dict(events=b,missed=m),open(f'restarts_{dd}.json','w'))
