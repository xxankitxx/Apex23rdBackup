"""two years, expiry days, rebuilt Leader trigger of shadow30/07 (minute bars). A,B refuse; C,E,G change the sale or the contract."""
import sys,numpy as np,os,csv
os.chdir('D:/ApexOptions/research/live23dec/N');src=open("orb_grid.py",encoding="utf-8").read().split("RULES=")[0];exec(src);os.chdir('D:/ApexOptions/research/loss30/agents/08_work')
rng=np.random.default_rng(4)
def exX(o,sp,q,s,lev=None,back=None,arm=.15,clk=15):
    e=o[q,0];pk=e;fl=-1;bs=sp[q-1,3]
    for n in range(clk):
        m=q+n
        if m>=365:return o[365,0]/e-1,m
        O,H,Lo,C=o[m];st=max(.85,1+fl) if fl>-1 else .85
        if Lo<=e*st:return min(st,O/e)-1 if n else st-1,m
        if pk/e-1>=.7 and Lo<=.92*pk:return min(.92*pk,O)/e-1,m
        pk=max(pk,H);g=pk/e-1
        if g>=.6:fl=max(fl,.7*g)
        elif g>=arm:fl=max(fl,.02,.2*g if g>=.15 else .02)
        c=sp[m,3];bs=max(bs,c) if s>0 else min(bs,c)
        if g<.7 and (bs-c)*s>=25:return o[min(m+1,374),0]/e-1,m+1
        if back is not None and (c-lev)*s<=-back:return o[min(m+1,374),0]/e-1,m+1
    return o[min(q+clk,374),0]/e-1,q+clk
OUT={}
for d in days:
    if EXP[d]!=d:continue
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300:continue
    ff(sp);O={};lo0,hi0=np.nanmin(sp[:,2])-300,np.nanmax(sp[:,1])+300
    for k,r,ts,*v in con.execute("select strike,right,ts,o,h,l,c from bars where kind='opt' and expiry=? and interval='1minute' and ts between ? and ?",(EXP[d],d+" 09:15",d+" 15:30")):
        if not lo0<=k<=hi0:continue
        m=int(ts[11:13])*60+int(ts[14:16])-555
        if 0<=m<NB:O.setdefault((int(k),r),np.full((NB,4),np.nan))[m]=v
    for a in O.values():ff(a)
    def opt(m,s,w=50,mn=0):
        for extra in range(0,301,50):
            o=O.get((int(round(sp[m,3]/50)*50-s*(w+extra)),'call' if s>0 else 'put'))
            if o is None or not np.isfinite(o[m-2:m+8]).all():
                if mn:continue
                return None
            if o[m+1,0]>max(5,mn):return o
            if not mn:return None
        return None
    def chain(nm,A=None,Bm=None,C=None,E=None,G=None,rnd=None):
        m=11;fail={};it=iter(rnd) if rnd else None
        while m<325:
            if it is not None:
                z=next(it,None)
                if z is None:break
                if z[0]<m:continue
                m,s=z
            else:
                c=sp[m,3];v=c-sp[m-3,3];s=1 if c>sp[m-10:m,1].max() and v>=20 else -1 if c<sp[m-10:m,2].min() and -v>=20 else 0
            o=opt(m,s) if s else None
            if o is None:m+=1;continue
            ref=(A is not None and (o[m,3]-o[m-1,3]-.6*s*(sp[m,3]-sp[m-1,3]))/o[m,3]*100>=A) or (Bm is not None and s in fail and (sp[m,3]-fail[s])*s<Bm)
            if ref:
                OUT.setdefault('refused '+nm,[]).append((d,100*exX(o,sp,m+1,s)[0]-COST));m+=1;continue
            if E and o[m+1,0]<E:
                o2=opt(m,s,50,E);o=o if o2 is None else o2
            lev=sp[m-10:m,1].max() if s>0 else sp[m-10:m,2].min()
            r,q=exX(o,sp,m+1,s,lev,C,G/100 if G else .15);r=100*r-COST;OUT.setdefault(nm,[]).append((d,r))
            if r<=0:
                b=(sp[m+1:q+1,3]*s).max();fail[s]=max(b,fail.get(s,-9e9)*s)*s
            m=max(m+1,q+1)
    R=sorted((int(rng.integers(11,325)),(1,-1)[rng.integers(2)]) for _ in range(10))
    for t,rr in(('',None),('RND ',R)):
        chain(t+'base',rnd=rr)
        for x in(4,7,10):chain(t+f'A{x}',A=x,rnd=rr)
        for x in(0,5,10):chain(t+f'B{x}',Bm=x,rnd=rr)
        for x in(5,10,15):chain(t+f'C{x}',C=x,rnd=rr)
        for x in(60,80,100):chain(t+f'E{x}',E=x,rnd=rr)
        for x in(8,10,12):chain(t+f'G{x}',G=x,rnd=rr)
D=sorted({d for d,_ in OUT['base']});half=len(D)//2;day=lambda n:np.array([sum(r for q,r in OUT.get(n,[]) if q==d) for d in D])
print('days',len(D))
for n in OUT:
    r=np.array([v for _,v in OUT[n]])
    if n.startswith('refused'):print(n,len(r),'lost',(r<=0).sum(),'won',(r>0).sum(),f'avg {r.mean():+.2f}');continue
    z=day(n)-day('RND base' if n.startswith('RND') else 'base');q=z[rng.integers(0,len(z),(3000,len(z)))].mean(1)
    print(f"{n:10s} n{len(r)} lost {(r<=0).sum()} avg {r.mean():+.2f} | points a day vs base {z.mean():+.2f} ({np.percentile(q,5):+.2f} to {np.percentile(q,95):+.2f}) y1 {z[:half].mean():+.2f} y2 {z[half:].mean():+.2f} odd {z[::2].mean():+.2f} even {z[1::2].mean():+.2f}")
w=csv.writer(open('rules_c.csv','w',newline=''))
from collections import Counter
for n in OUT:
    if n in('base','RND base') or n.startswith('refused'):continue
    b='RND base' if n.startswith('RND') else 'base'
    for d in D:
        o=[round(v,3) for q,v in OUT[b] if q==d];z=[round(v,3) for q,v in OUT[n] if q==d];w.writerow((n.replace('RND ','')[0],n.replace('RND ','')[1:],'two_year_random_points' if n.startswith('RND') else 'two_year_leader_points',d,round(sum(o),2),round(sum(z),2),max(sum((Counter(o)-Counter(z)).values()),sum((Counter(z)-Counter(o)).values()))))
rf=np.array([v for _,v in OUT['refused A4']]);kp=np.array([v for _,v in OUT['A4']]);dd=sorted({d for d,_ in OUT['refused A4']});H=D[len(D)//2]
for n in('A4','A7'):
    R=OUT['refused '+n];K=OUT['base'];ds=np.array(D);RS=np.array([[sum(v for q,v in R if q==d),sum(q==d for q,_ in R)] for d in D]);KS=np.array([[sum(v for q,v in K if q==d),sum(q==d for q,_ in K)] for d in D]);i=rng.integers(0,len(D),(3000,len(D)));q=RS[i,0].sum(1)/RS[i,1].sum(1)-KS[i,0].sum(1)/KS[i,1].sum(1);print(n,'refused minus base',np.percentile(q,[5,50,95]).round(2),'y1',np.mean([v for a,v in R if a<H]).round(2),'y2',np.mean([v for a,v in R if a>=H]).round(2))
