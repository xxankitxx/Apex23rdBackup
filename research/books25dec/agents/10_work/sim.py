import sys,warnings,math,numpy as np,pandas as pd; warnings.simplefilter('ignore')
sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B
sys.path.insert(0,'D:/ApexOptions/research/books25dec/agents/03_work'); from lib import FAM
W='D:/ApexOptions/research/books25dec/agents/10_work/'
_c={}
def smooth(D):
    if _c.get('d')!=D.day:
        s=pd.Series(D.spot.astype(float)).ffill().ewm(alpha=.2,adjust=False).mean().values; _c.update(d=D.day,s=s)
    return _c['s']
def ncdf(x): return .5*(1+np.vectorize(math.erf)(x/1.41421356))
RULES=[('R1',s) for s in(30,60,120)]+[('R2',d,x) for d in(1,3) for x in(2,5)]+[('R3',b) for b in(0,5,10)]+[('R4',q) for q in(.2,.35)]+[('R5',x) for x in(8,12)]
SIB=['core','8x','y','ts','e','h','t','old','st15','pgb','v']
def prep(D,k,s,e,ce,exp,K,iv,dte):
    end=min(s+(900 if exp else 5400),21600 if exp else 22800)       # second 0 = 09:00
    if end<=s+5: return None
    sg=1 if ce else -1; fs=smooth(D); b=pd.Series(D.bid[k,s+1:end+2]).ffill().values.astype(float); q=fs[s+1:end+2]*sg; n=np.arange(1,len(b)+1)
    pk=np.maximum.accumulate(np.nan_to_num(b)); g=pk/e-1; r=b/e-1; best=np.maximum.accumulate(q); give=best-q
    new=np.r_[True,pk[1:]>pk[:-1]]; lp=np.maximum.accumulate(np.where(new,n,0)); age=n-lp
    tr=25.
    if not exp:
        T=np.maximum(dte*24*3600+23400-(s+n),600)/31536000.; v=max(iv or 12,5)/100
        dl=lambda sp,t:ncdf(sg*(np.log(sp/K)+.06*t+.5*v*v*t)/(v*np.sqrt(t)))
        sp=fs[s+1:end+2]; tr=40*np.clip(dl(fs[s],T[0])/np.maximum(dl(sp,T),.05),.8,1)
    return dict(b=b,q=q,n=n,pk=pk,g=g,r=r,give=give,age=age,tr=tr,q0=fs[s]*sg,lp=lp,D=D,k=k,s=s,e=e,exp=exp,sg=sg,best=best)
def fl_y(P,sib):
    g,age,exp=P['g'],P['age'],P['exp']; no=np.full(len(g),-9.)
    if sib=='core': return no
    if exp:
        lo=0. if sib=='old' else np.maximum(.02,.2*g); f=np.where(g>=.6,.7*g,np.where(g>=.15,lo,-9))
        if sib=='e': f=np.where(P['pk']-P['e']>=5,np.maximum(f,(P['pk']-6)/P['e']-1),f)
        if sib=='h': f=np.where(g>=.15,np.maximum(f,.5*g),f)
    elif sib=='8x': f=np.where(g>=.6,.7*g,np.where(g>=.15,np.maximum(.02,.2*g),-9))
    else:
        u=(g-.25)/.25; R=np.where(g<.25,.02,np.where(g<.5,np.maximum(.02,g*(.45+.25*u)),.7*g))
        if sib=='old': R=np.where(g<.25,0,R); f=np.where(g<.15,-9,R)
        else: f=np.where(g<.08,-9,np.where(age>=120,np.maximum(.02,.55*g),R))
    if sib=='t':
        fs=smooth(P['D'])*1.; i=P['s']+P['n']; j=np.arange(0,601,60); seg=np.stack([fs[np.maximum(i-600+x,0)] for x in j]); er=abs(seg[-1]-seg[0])/np.maximum(abs(np.diff(seg,axis=0)).sum(0),1e-6)
        on=np.maximum.accumulate((g>=.08)&(er<.35)); f=np.where(on,np.maximum(f,.6*g),f)
    return np.maximum.accumulate(f)
def extra(P,R):
    g,r,n,b=P['g'],P['r'],P['n'],P['b']; m=R[0]
    if m=='R1': return (r<=np.maximum.accumulate(np.where((g>=.08)&(P['age']>=R[1]),np.maximum(.02,.55*g),-9))) if P['exp'] else np.zeros(len(b),bool)
    if m=='R2': qp=P['best'][np.maximum(P['lp']-1,0)]; return (g>=.05)&(P['q']>=qp+R[1])&(P['q']>=P['best']-1e-9)&(b<=P['pk']*(1-R[2]/100))
    if m=='R3': return (g>=.05)&(P['q']<=P['q0']-R[1])
    if m=='R4':
        D,k,s=P['D'],P['k'],P['s']; i=s+1; bq=D.bidq[k,i-10:i+len(b)].astype(float); aq=D.askq[k,i-10:i+len(b)].astype(float); w=bq/np.maximum(bq+aq,1); w=pd.Series(w).rolling(10).mean().values[10:]
        return (g>=.05)&(r>0)&(w<=R[1])
    if m=='R5':
        bb=pd.Series(P['D'].bid[P['k'],P['s']-9:P['s']+1+len(b)]).ffill().values.astype(float); return (r>=.05)&(b/bb[:len(b)]-1>=R[1]/100)&(n>=1)
def run(P,sib='y',R=None):       # returns net %, seconds held, reason
    if P is None: return np.nan,0,''
    b,r,g,exp=P['b'],P['r'],P['g'],P['exp']; f=fl_y(P,sib); c={'SL':r<=-.15}
    trail=P['give']>=P['tr']
    if exp and sib not in('core','8x'):
        arm=g>=.7; c['PREM']=arm&(b<=P['pk']*.92); trail=trail&~arm
    c['FLOOR']=r<=f
    if sib=='ts' and exp: c['TP']=r>=.6
    if sib in('ts','st15') and not exp: c['STALL']=(P['n']>=900)&(g<.08)&(abs(r)<.04)
    if sib in('pgb','v') and not exp:
        sb=pd.Series(b).ewm(alpha=.05,adjust=False).mean().values; k=np.maximum.accumulate(sb)/P['e']-1; c['PGB']=(k>=.15)&(sb<=P['e']*(1+.6*k))
    if sib=='v' and not exp:
        q=P['q']; best=P['best']; z=np.floor(P['q0']/50)*50; nx=np.array([z+50*x for x in range(0,30)]); nx=nx[nx>P['q0']+3]; lv=nx[np.minimum(np.searchsorted(nx,best-8,side='left'),len(nx)-1)]
        c['LVL']=(best>=lv-13)&(best-q>=10)&(r>=.06)&(g<.2)
    c['TRAIL']=trail
    if R: c['RULE']=extra(P,R)
    A=np.stack(list(c.values())); h=A.any(0); j=int(np.argmax(h)) if h.any() else len(b)-1; why=list(c)[int(np.argmax(A[:,j]))] if h.any() else 'TIME'
    j2=min(j+1,len(b)-1); return (b[j2]/P['e']-1)*100-B.FEES,j2+1,why
def bad(day,s,j):
    if day!='2026-12-24': return False
    h=lambda a,b_,c_:(a-9)*3600+b_*60+c_
    return any(s<=y and j>=x for x,y in((h(12,33,28),h(12,50,33)),(h(14,48,6),h(14,50,31))))
def fam():
    T=B.trades(); L=T[T.book.isin(FAM)].copy(); L['m']=L.book=='c20_9y'; L=L.sort_values(['day','rr','strike','expiry','t_in','m'])
    L['sig']=(L.groupby(['day','rr','strike','expiry']).t_in.diff().fillna(99)>10).cumsum(); return L
