"""second pass, where my number and theirs disagree: old move (4 rebuild ways), 12-minute break +40/-20 with the book's own 'only past the last best' rule, channel break rent, younger false break"""
import sys; src=open('two.py').read().split("prev=None; hist=[]")[0]; exec(src)
import datetime as dt
def exS(o,cl,M,s,kind):
    if kind=='simple': return walk(o,M,min(M+30,370),20,10)
    st=[cl[M-1],0.]
    def ex(q,en):
        st[0]=max(st[0]*s,cl[q]*s)*s; g=o[q,3]/en-1; st[1]=max(st[1],o[q,1]/en-1); p=st[1]
        fl=-9 if p<.08 else .02 if p<.25 else p*(.45+(p-.25)) if p<.5 else .7*p
        return (st[0]-cl[q])*s>=40 or g<=fl
    return walk(o,M,min(M+90,370),None,15,ex)
def leader(sp,way):
    cl=sp[:,3]; arm=None; out=[]
    for m in range(21,344):
        v=cl[m]-cl[m-20]
        if way=='close': hi,lo=sp[m-20:m,1].max(),sp[m-20:m,2].min()
        else: hi,lo=cl[m-20:m].max(),cl[m-20:m].min()
        s=1 if cl[m]>hi and v>=40 else -1 if cl[m]<lo and v<=-40 else 0
        if s:
            if arm is None or arm[0]!=s: arm=[s,cl[m-20],cl[m],cl[m],m]
            else: arm[2]=arm[3]=cl[m]
            continue
        if arm is None: continue
        if m-arm[4]>15: arm=None; continue
        s=arm[0]; a,b=(cl[m],cl[m]) if way=='close' else (sp[m,1 if s>0 else 2],sp[m,2 if s>0 else 1])
        arm[2]=max(arm[2]*s,a*s)*s; arm[3]=min(arm[3]*s,b*s)*s; im=abs(arm[2]-arm[1]); rt=abs(arm[2]-arm[3])
        if rt>.75*im: arm=None; continue
        if rt>=.5*im and (cl[m]-arm[3])*s>=5: out.append((m,s,m-arm[4])); arm=None
    return out
if __name__=='__main__':
    for d in DAYS:
        z=np.load(f'{C}/{d}.npz'); sp=ff(z['sp']); b=np.flatnonzero(np.isfinite(sp[:,3]))[0]; sp[:b]=sp[b,0]; cl=sp[:,3]
        Z=dict(O={(int(k),str(r)):ff(a) for k,r,a in zip(z['k'],z['r'],z['o'])}); dte0=str(z['exp'])==d; dleft=(dt.date.fromisoformat(str(z['exp']))-dt.date.fromisoformat(d)).days
        atm=lambda m:round(cl[m-1]/50)*50
        if not dte0:
            for way in ('close','range'):
                for kind in ('simple','ladder'):
                    bz=0
                    for m,s,a in leader(sp,way):
                        o=opt(Z,atm(m+1)-50*s,s)
                        if m+1<bz or not ok(o,m+1): continue
                        c,q=exS(o,cl,m+1,s,kind); bz=q+1; add(f'L {way} {kind} '+('old' if a>11 else 'fresh'),d,m+1,c,s)
        # 12-minute break
        for ctl in (0,1):
            for itm in ((0,50) if not ctl else (0,)):
                best={}; m=13
                while m<350:
                    hi,lo=sp[m-13:m-1,1].max(),sp[m-13:m-1,2].min(); c0=cl[m-1]; s=1 if c0>hi and c0>best.get(1,-1e9) else -1 if c0<lo and -c0>best.get(-1,-1e9) else 0
                    s2=s if not ctl else (1 if rng.random()<.5 else -1); o=opt(Z,atm(m)-itm*s2,s2) if s else None
                    if s and ok(o,m):
                        c,q=walk(o,m,370,40,20); best={s:max(cl[m-1:q+1]*s)}; add(f'B12 {"random side" if ctl else "itm%d"%itm} '+('expiry' if dte0 else 'normal'),d,m,c,s2); m=q+2; continue
                    m+=1
        # channel break and rent: 1-minute squares over 15 minutes against the option's own decay
        last={1:-99,-1:-99}; bz=0
        for m in range(16,344):
            s=1 if cl[m]>sp[m-10:m,1].max() else -1 if cl[m]<sp[m-10:m,2].min() else 0
            if not s or m-last[s]<10: continue
            K=round(cl[m]/50)*50; o=opt(Z,K-50*s,s); oa=opt(Z,K,s)
            if not ok(o,m+1) or not ok(oa,m+1): continue
            t=dleft/365+(375-m)/375/365*375/1440; t=max(t,1e-5); iv=bsiv(oa[m,3],cl[m],K,t,s); rv=np.mean(np.diff(cl[m-15:m+1])**2); rent=rv*365*375/(cl[m]**2*iv*iv)*1.0
            if rent<1.0: continue
            last[s]=m
            if m+1<bz: continue
            c,q=exS(o,cl,m+1,s,'ladder'); bz=q+1; add('CH rent 1-1.5' if rent<1.5 else 'CH rent 1.5+',d,m+1,c,s)
        # false break with only the younger levels, closes and bar extremes
        if not dte0:
            for way in ('close','range'):
                sig={}
                for age in (20,10):
                    L=[]
                    for sg in (1,-1):
                        x=cl*sg; h=x if way=='close' else (sp[:,1] if sg>0 else -sp[:,2]); lv=h[0]; li=0; ep=None
                        for m in range(1,316):
                            if ep is None:
                                if h[m]>lv and m-li>=age: ep=[lv,m,h[m]]
                            else: ep[2]=max(ep[2],h[m])
                            if ep:
                                if m-ep[1]>15 or ep[2]-ep[0]>30: ep=None
                                elif x[m]<=ep[0]-3:
                                    if ep[2]-ep[0]>=3 and m>=45: L.append((m,-sg))
                                    ep=None
                            if h[m]>lv: lv,li=h[m],m
                    sig[age]=sorted(L)
                for m,s in sig[10]:
                    o=opt(Z,atm(m+1),s)
                    if ok(o,m+1): add(f'FB {way} '+('20' if (m,s) in sig[20] else 'young only'),d,m+1,walk(o,m+1,min(m+41,370),20,13)[0],s)
    pickle.dump((DAYS,R),open(C+'/../two_res2.pkl','wb'))
