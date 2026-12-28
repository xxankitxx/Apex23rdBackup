# The watch of the futures chart, publication by publication, 23 and 24 December 2026. Repair OFF (as it ran).
#  recorded: every row of the evidence (time, count of interruptions, paused or not, and every second when held / every fifth when
#            flat: whether the future was usable, `watch_s`, `gaps`, price) and every quote packet of the future.
#  not recorded: the time of the one publication in the same second that left no row. It is searched for between the row and the
#            end of that second (a publication in a new second always writes a row).
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,gzip,sys,time,math
from collections import Counter
from rebuild import load,T
from rebuild2 import Series
def publications(E):
    """(time, row or None, row before, row after). One entry for every publication the observer worked on."""
    out=[]
    for k,r in enumerate(E):
        if k:
            a=E[k-1]
            if r[4]==a[4] and r[3]>a[3]:
                m=(r[3]-a[3])//2; missed=(r[14]-a[14])+(r[15]-a[15]); take=max(0,m-1-missed)
                end=math.floor(a[1])+1
                for j in range(1,take+1):
                    t=a[1]+min(.55*j,(r[1]-a[1])*j/(take+1) if not missed else .55*j)
                    out.append((min(t,end-.01),None,a,r))
        out.append((r[1],r,r,r))
    return out
def solve(dd,op=None,beam=80,race_cost=.5):
    day,op,E,P=load(dd); F=Series(P,1,6,2); PB=publications(E); t0=time.time()
    S={(None,0,None,0):(0,None,None,None)}; worker=None; ok=0; missed=[]; base=[]; tbase=[]; idx=-1
    def flat(n):
        o=[]
        while n is not None: o.append(n[0]); n=n[1]
        return o[::-1]
    path=[]
    for t,r,a,b in PB:
        idx+=1
        if b[4]!=worker:
            if worker is not None:
                q,v=min(S.items(),key=lambda x:x[1][0]); base+=flat(v[1]); tbase+=flat(v[3]); d=q[0]
                base.append([t,'observer started again',0 if d is None else d[0]-d[1],True,None if d is None else d[0],None,None,None])
            worker=b[4]; S={(None,0,None,0):(0,None,None,None)}
        if r is not None: cand=[(t,0,None),(t+.004,.02,None)]; lo,hi=t,t+.004
        else:
            lo,hi=a[1]+.05,min(b[1]-.02,math.floor(a[1])+1-.0005)
            grid=[t+i*.02*s for i in range(0,25) for s in (1,-1)]
            cand=[(x,abs(x-t),None) for x in grid if lo<=x<=hi] or [(min(max(t,lo),hi),0,None)]
        z=F.at(lo)+1
        while z<len(F.t) and F.t[z]<=hi:
            cand.append((F.t[z],race_cost+abs(F.t[z]-t),z)); z+=1
        seen={}
        for tt,c,race in cand:
            j=F.at(tt) if race is None else race
            now=t if r is not None else tt
            fut=None
            if j>=0:
                qa=now-F.recv[j]; ta=now-F.ltt[j]
                if race is not None: st='quote mid-step'
                elif not (-.0045<=qa<=5): st='quote over 5 s old'
                elif ta<0: st='future stamp ahead'
                elif ta>5: st='no trade over 5 s'
                elif F.ltt[j]<op: st='before the open'
                else: st='ok'
                fut=(F.ltt[j],F.px[j],st)
            # the pause: the published feed delay is worked out once in each clock second, so it is that of the row of this second
            if r is not None: opts=[(bool(r[8]),tuple(r[7][:2]),bool(r[9]))]
            elif a[9] or b[9]: opts=[(bool(a[8]),tuple(a[7][:2]),bool(a[9])),(bool(b[8]),tuple(b[7][:2]),bool(b[9]))]
            else: opts=[(bool(a[8]),tuple(a[7][:2]),False)]
            for o in opts:
                sig=(fut,o)
                if sig not in seen or seen[sig][1]>c: seen[sig]=(now,c,race)
        N={}
        for (fut,(halted,key,guard)),(tt,c,race) in seen.items():
            for (d,last,stream,soft),(cost,ev,ht,tm) in S.items():
                nl,ns,nsoft,e,h=last,stream,soft,ev,ht
                def hold(d,why,h):
                    if d is None: return d,h
                    if d[3] is None: return d[:3]+((why,),)+d[4:],tt
                    return (d if why in d[3] else d[:3]+(d[3]+(why,),)+d[4:]),h
                if halted:
                    if last!=0: nsoft=soft+1
                    nd,h=hold(d,'data guard' if guard else 'index stamp ahead',h); nl=0; ns=None
                else:
                    nd=d
                    if last and tt-last>4.5: nsoft=soft+1; nd,h=hold(nd,'publications stopped',h)
                    elif stream is not None and stream!=key: nsoft=soft+1; nd,h=hold(nd,'stream key',h)
                    ns=key; nl=round(tt,2)
                    if fut is None or fut[2]!='ok': nd,h=hold(nd,fut[2] if fut else 'quote over 5 s old',h)
                    else:
                        x=int(fut[0]); D=nd
                        if D is None or x<D[0]:
                            e=([tt,'first sample' if D is None else 'late print',0 if D is None else D[0]-D[1],True,None if D is None else D[0],x,h,None if D is None else D[3]],ev)
                            nd=(x,x,0,None,key,fut[1]); h=None
                        elif D[4]!=key or x-D[0]>5 or D[3] is not None:
                            e=([tt,D[3][0] if D[3] else 'stream key' if D[4]!=key else 'trade stamps over 5 s apart',D[0]-D[1],False,D[0],x,h,D[3]],ev)
                            nd=(x,x,D[2]+1,None,key,fut[1]); h=None
                        elif x!=D[0]: nd=(x,D[1],D[2],None,key,fut[1])
                q=(nd,nl,ns,nsoft); cc=cost+c
                if q not in N or N[q][0]>cc: N[q]=(cc,e,h,((idx,tt,race,halted,guard,key),tm))
        if r is not None:
            soft=r[6]['soft']; Z={q:v for q,v in N.items() if q[3]==soft}
            if not Z:
                missed.append((T(t),'interruptions',soft,sorted({q[3] for q in N})[:4])); Z={(q[0],q[1],q[2],soft):v for q,v in N.items()}
            if r[13] is not None and not r[8]:
                s=r[13]; got=s.get('fut') is not None; W={}
                for q,v in Z.items():
                    d=q[0]; use=d is not None and d[3] is None
                    if got and use and s['watch_s']==d[0]-d[1] and s['gaps']==d[2]: W[q]=(v[0]+(0 if abs(s['fut']-d[5])<.01 else .5),)+v[1:]
                    elif not got and not use: W[q]=v
                if W: Z=W; ok+=1
                else:
                    q,v=min(Z.items(),key=lambda x:x[1][0]); d=q[0]
                    missed.append((T(t),'evidence',got and (s['watch_s'],s['gaps'],s['fut']),'rebuilt',None if d is None else (d[0]-d[1],d[2],d[3],d[5])))
                    if got:
                        x=int(F.ltt[F.at(t+.004)]); k=tuple(r[7][:2]); Z={((x,x-s['watch_s'],s['gaps'],None,k,s['fut']),round(t,2),k,soft):v}
                    else: Z={((d[:3]+(d[3] or ('unknown',),)+d[4:]) if d else None,q[1],q[2],soft):v}
            N=Z
        if len(N)>beam: N=dict(sorted(N.items(),key=lambda x:x[1][0])[:beam])
        S=N
    q,v=min(S.items(),key=lambda x:x[1][0]); base+=flat(v[1]); tbase+=flat(v[3])
    print(day,'publications',len(PB),'rows with a breakdown and not paused: reproduced',ok,'not',sum(m[1]=='evidence' for m in missed),
        '| interruption count wrong on',sum(m[1]=='interruptions' for m in missed),'| cost',round(v[0],1),round(time.time()-t0,1),'s')
    return base,missed,PB,E,tbase
if __name__=='__main__':
    dd=sys.argv[1]; b,m,PB,E,tb=solve(dd); print(m[:30]); c=Counter(x[1] for x in b); print(c,len(b)); json.dump(dict(events=b,missed=m),open(f'restarts_{dd}.json','w')); json.dump(tb,gzip.open(f'pubs_{dd}.json.gz','wt')); print('publications kept',len(tb))
