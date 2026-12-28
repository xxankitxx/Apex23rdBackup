import sys,os,json; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import numpy as np,pandas as pd,bench30 as Q,bench as B
END=20700; LAST=19800; OR=2701
LV=json.load(open('D:/ApexOptions/data/learning/day_levels.json',encoding='utf-8'))
def ff(a):
    a=np.array(a,float); a[a<=0]=np.nan; ok=np.isfinite(a); ix=np.where(ok,np.arange(len(a)),0); np.maximum.accumulate(ix,out=ix); r=a[ix]; r[~np.maximum.accumulate(ok)]=np.nan; return r
class Live:
    cost=.30
    def __init__(s,day):
        s.day=day; s.D=B.day(day); s.S=ff(s.D.spot)[900:900+END+60]; p=[k for k in sorted(LV) if k<day]; s.prior=LV[p[-1]] if p else {}
        s.exp=min(k.split('|')[2] for k in s.D.keys if '|OPT|' in k and k.split('|')[2]>=day); s.zero=s.exp==day; s.c={}
    def px(s,K,rr):
        if (K,rr) not in s.c:
            k=s.D.ix.get(f'NIFTY|OPT|{s.exp}|{int(K)}|{rr}')
            s.c[(K,rr)]=None if k is None else tuple(ff(a[k][900:900+END+60]) for a in (s.D.ltp,s.D.ask,s.D.bid))
        return s.c[(K,rr)]
class Hist:
    cost=.51
    def __init__(s,x,bar): s.day=x.day; s.x=x; s.S=x.spot; s.prior=x.prior; s.exp=x.exp; s.zero=x.exp==x.day; s.bar=bar
    def px(s,K,rr):
        p=s.x.P.get((float(K),rr)); return None if p is None else (p,p,p)
import datetime as _dt
def itm(d,i):
    n=(_dt.date.fromisoformat(d.exp)-_dt.date.fromisoformat(d.day)).days      # least points in the money, fitted on the recorded buys of the index books (dec8.py), not on results
    return 20 if n>=3 else 59 if n>=1 else [70,55,48,45,33,27][min(5,int((i+900)//3600))]
def pick(d,i,sg):
    rr='CE' if sg>0 else 'PE'; m=itm(d,i); K=np.floor((d.S[i]-m)/50)*50 if sg>0 else np.ceil((d.S[i]+m)/50)*50
    for o in (0,sg*-50,sg*50,sg*-100,sg*100):
        q=d.px(K+o,rr)
        if q is not None and np.isfinite(q[1][i+1]) and q[1][i+1]>5: return K+o,rr,q
def f1(m,a): 
    j=int(np.argmax(m)) if m.any() else -1; return None if j<0 else a+j
def orbexit(d,q,i,sg,far,tgt):
    """bought at second i (index of the buy). first rung; returns (second sold, why)"""
    L=q[0]; e=L[i]; a=i+1; seg=L[a:END]; ss=d.S[a:END]*sg; ev=[(END-1,9,'TIME')]
    x=f1(ss<=far*sg,a); ev+= [(x,0,'FAR')] if x is not None else []
    if tgt is not None:
        x=f1(ss>=tgt*sg,a); ev+= [(x,1,'BOOK')] if x is not None else []
    x=f1(seg<=e*.9,a); ev+= [(x,2,'STOP')] if x is not None else []
    r=np.fmax.accumulate(np.r_[e,seg])[1:]; x=f1((r>=e*1.18)&(seg<=r*.9),a); ev+= [(x,3,'LOCK')] if x is not None else []
    return min(ev)[0],min(ev)[2]
def tgt(d,i,sg,hi,lo):
    sp=d.S[i]; c=round(sp/100)*100.; v=[d.prior.get(k) for k in('hi','lo','close')]+[float(np.nanmax(d.S[:i])),float(np.nanmin(d.S[:i])),hi,lo]+[c+k*100 for k in(-2,-1,0,1,2)]
    v=[x for x in v if x and (x-sp)*sg>=15]; return min(v,key=lambda x:(x-sp)*sg) if v else None
def trade(d,i,sg,hi,lo,tag):
    p=pick(d,i,sg)
    if p is None: return None
    K,rr,q=p; b=i+1; T=tgt(d,b,sg,hi,lo); far=lo if sg>0 else hi
    if tag!='base' and (d.S[b]-far)*sg<=20: far=d.S[b]-sg*200          # an added trade may start inside the range: the option stop does the work
    j,w=orbexit(d,q,b,sg,far,T); r=(q[2][min(j+1,len(q[2])-1)]/q[1][b]-1)*100-d.cost
    return dict(day=d.day,t_in=b,t_out=j+1,sg=sg,K=K,cost=float(r),why=w,tgt=T,best=float((np.nanmax(d.S[b:j+1]*sg))*sg),tag=tag,peak_bid=float((np.nanmax(q[2][b:j+1])/q[1][b]-1)*100),pre=float((q[0][b]/q[0][max(0,b-60)]-1)*100))
def day_orb(d,hi,lo,rule=None,ehi=None,elo=None):
    ehi=hi if ehi is None else ehi; elo=lo if elo is None else elo; S=d.S; i=OR; done=set(); out=[]; want=[]; added=set()
    while i<LAST:
        c=[]
        for sg,m in ((1,S[i:LAST]>ehi),(-1,S[i:LAST]<elo)):
            if sg not in done:
                x=f1(m,i); c+=[(x,0,sg,'base')] if x is not None else []
        for w in want:
            x=w[0](i); c+=[(x,1,w[1],'add')] if x is not None and x<LAST else []
        if not c: break
        x,_,sg,tag=min(c); 
        if tag=='base': done.add(sg)
        else: want=[w for w in want if w[1]!=sg]; added.add(sg)
        t=trade(d,x,sg,hi,lo,tag)
        if t is None: i=x+1; continue
        out.append(t); i=t['t_out']+1
        if rule and tag=='base':
            z=i; e=ehi if sg>0 else elo; n,a=rule
            if n=='I3' and t['cost']<=0 and sg not in added:
                if a=='recross': 
                    y=f1((S[z:LAST]-e)*sg<=0,z); fn=(lambda k,y=y,e=e,sg=sg: None if y is None else f1((S[max(k,y):LAST]-e)*sg>0,max(k,y)))
                elif a=='newbest': fn=lambda k,b=t['best'],sg=sg: f1((S[k:LAST]-b)*sg>0,k)
                else: fn=lambda k,z=z,e=e,sg=sg: (max(k,z+300) if z+300<LAST and (S[max(k,z+300)]-e)*sg>0 else None) if k<=z+300 else None
                want.append((fn,sg))
            if n=='I4' and t['cost']<=0:
                lv={'in10':e-10*sg,'mid':(hi+lo)/2}.get(a); fn=(lambda k,lv=lv,sg=sg: f1((S[k:LAST]-lv)*sg<=0,k)) if lv else (lambda k,z=z: k if k==z else None)
                want.append((fn,-sg))
            if n=='I5' and t['why']=='BOOK' and sg not in added:
                want.append((lambda k,lv=t['tgt']+a*sg,sg=sg: f1((S[k:LAST]-lv)*sg>=0,k),sg))
    return out
RULES=[('I3','recross'),('I3','newbest'),('I3','wait5'),('I4','in10'),('I4','mid'),('I4','now'),('I5',10),('I5',20),('I5',30)]
def control(d,tr,hi,lo,rng,n=20):
    """for every added trade: same day, same side, random second between the previous sale and 14:45"""
    o=[]
    for k,t in enumerate(tr):
        if t['tag']!='add': continue
        a=tr[k-1]['t_out']+1
        for i in rng.integers(a,LAST,n):
            r=trade(d,int(i),t['sg'],hi,lo,'ctl'); o+=[r['cost']] if r else []
    return o
def show(nm,old,new):
    c=['day','t_in','cost','peak_bid']; j=Q.judge(pd.DataFrame(old)[c],pd.DataFrame(new)[c]); return nm,j
