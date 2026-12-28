import sys,json,pickle,zlib,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
R='D:/ApexOptions/research/'; sys.path[:0]=[R+'books25dec']; LASTBUY=20700-0   # seconds from 09:15; 14:45 = 19800
LAST=19800; END=20700
def ff(a):
    a=np.array(a,float); a[a<=0]=np.nan; ok=np.isfinite(a); ix=np.where(ok,np.arange(len(a)),0); np.maximum.accumulate(ix,out=ix); r=a[ix]; r[~np.maximum.accumulate(ok)]=np.nan; return r
def f1(m,a=0): j=int(np.argmax(m)) if m.any() else -1; return None if j<0 else a+j
def leave(q,S,b,d,kind,x):
    """own exits of the book on last price; b buy second. returns the second of the sign"""
    L=q[0]; e=L[b]; en=min(END,len(L)-3); en=min(b+1800,en) if kind=='pb' else en; a=b+1; g=L[a:en+1]/e-1; s=S[a:en+1]*d; ev=[en]
    c=(g<=-.1)
    if kind=='pb': c|=g>=.2
    else:
        r=np.fmax.accumulate(np.r_[e,L[a:en+1]])[1:]; c|=(r>=e*1.18)&(L[a:en+1]<=r*.9); c|=s<=x['far']*d
        if x.get('tgt') is not None: c|=s>=x['tgt']*d
    t=f1(c,a); return en if t is None else t
def net(q,b,t,cost): return float((q[2][min(t+1,len(q[2])-1)]/q[1][b]-1)*100-cost)
def play(q,S,b,d,kind,x,cost,C=True):
    """dict of results: base, C5/C8/C10, floor"""
    if b+5>=min(END,len(S)-5) or not(q[1][b]>0 and q[2][b]>0): return None
    t=leave(q,S,b,d,kind,x); o={'base':net(q,b,t,cost),'hold':t-b}
    n=(q[2][b:t+1]/q[1][b]-1)*100-cost; o['pk']=float(np.nanmax(n)); 
    if not C: return o
    s=S[b:t+1]*d
    for X in(5,8,10):
        u=f1(n>=X); y=None
        if u is not None:
            lv=np.min(s[:u+1]) if kind=='pb' else x['line']*d
            y=f1((s[u+1:]<lv) if kind=='pb' else (s[u+1:]<=lv),u+1)
        o[f'C{X}']=o['base'] if y is None else net(q,b,b+y,cost); o[f'f{X}']=y is not None; o[f'arm{X}']=u is not None
    m=q[0][b:t+1]/q[0][b]-1; u=f1(m>=.10); y=None if u is None else f1(q[2][b+u:t+1]/q[0][b]-1<=.03,u)
    o['PF']=o['base'] if y is None else net(q,b,b+y,cost); o['fPF']=y is not None
    return o
def sign_a(q,op,S,i,d,P,org):
    """second at which all three hold, within 300 s after i"""
    j=np.arange(i,min(i+301,LAST+300)); s=S[j]*d; tn=s-np.minimum.accumulate(s)>=P; bd=q[2][j]; u=bd>=np.fmin.accumulate(bd)*1.01
    m=(op[1][j]+op[2][j])/2; w=m<=np.fmax.accumulate(m)*.99; ok=tn&u&w
    if org is not None: ok&=~np.maximum.accumulate((s-org*d)<=0)
    t=f1(ok); return None if t is None else i+t
def sign_b(q,S,i,d,line,T):
    e=min(LAST,len(S)-5); out=(S[i:e]-line)*d>0
    if T=='N':
        v=np.abs(S[60:]-S[:-60]); z=pd.Series(np.r_[np.full(60,np.nan),v]).rolling(1800,min_periods=600).mean().values[i:e]; t=f1((S[i:e]-line)*d>=z); return None if t is None else i+t
    n=T if T!='60b' else 60; k=np.arange(len(out)); last=np.maximum.accumulate(np.where(~out,k,-1)); c=out&(k-last>=n)
    if T=='60b': c&=q[2][i:e]>=q[2][i]
    t=f1(c); return None if t is None else i+t
