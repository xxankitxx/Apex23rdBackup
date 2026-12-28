import hdr; from hdr import *
import numpy as np
SP=sys.argv[1];V=[];M=[]
for f in sorted(glob.glob(SP+"/s?.json")):
    j=json.load(open(f));V+=j["V"];M+=j["M"]
rng=np.random.default_rng(27);nd=46;D=rng.multinomial(nd,np.ones(nd)/nd,size=2000)
q=np.array([v[0] for v in V],int);S=np.array([np.nan if v[6] is None else v[6] for v in V],float);k=np.array([v[4] for v in V]);y=np.array([v[8]=="held" for v in V],float);br=np.array([v[8]=="broke" for v in V],float);x=np.array([v[3] for v in V])
def sh(m,y=y):
    a=np.bincount(q[m],y[m],nd);n=np.bincount(q[m],minlength=nd).astype(float);return 100*a.sum()/n.sum(),100*(D@a)/np.maximum(D@n,1e-9),int(m.sum())
r=lambda b:np.percentile(b,[2.5,97.5]).round(1)
print("days",len(set(q)),"visits",len(V),"held",round(100*y.mean(),1),"broke",round(100*br.mean(),1),"stalled",round(100*(1-y-br).mean(),1),"| visit starts at",round(np.median(x),2),"widths")
G=[("never held before",np.isnan(S)),("under 20",S<20),("20 to 39",(S>=20)&(S<40)),("40 or more",S>=40),("60 or more",S>=60)]
for n,m in G:a,b,c=sh(m);print(f"  {n:18s} visits {c:5d} held {a:.1f} % {r(b)}")
a,b,_=sh(S>=40);c,e,_=sh(S<20);print("40 or more minus under 20:",round(a-c,1),r(b-e))
a,b,_=sh(~np.isnan(S));c,e,_=sh(np.isnan(S));print("held before minus never:",round(a-c,1),r(b-e))
for lo,hi,n in((0,28,"first 28 days"),(28,46,"last 18 days")):
    m=(q>=lo)&(q<hi);print("  ",n,"40+",round(100*y[m&(S>=40)].mean(),1),"under 20",round(100*y[m&(S<20)].mean(),1))
A=np.array(M,float);p=A[:,2];z=A[:,3];qq=A[:,0].astype(int)
for lo in(.005,1,2):
    m=(np.abs(p)>=lo)&(z!=0);h=(np.sign(p)==np.sign(z)).astype(float);a=np.bincount(qq[m],h[m],nd);n=np.bincount(qq[m],minlength=nd).astype(float)
    b=100*(D@a)/np.maximum(D@n,1e-9);print(f"points of {lo} or more: minutes {int(m.sum())} right five minutes later {100*a.sum()/n.sum():.1f} % {r(b)}, average {np.mean(np.sign(p[m])*z[m]):+.2f} points")
print("points, middle / 90th / 99th / largest",np.percentile(np.abs(p),[50,90,99,100]).round(2))
