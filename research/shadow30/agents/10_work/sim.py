from com import *
FEE=0.30
def px(D,key):
    p=key.split('|'); return int(float(p[3])),0 if p[4]=='CE' else 1
def play(d,key,s,i,rule='12/12',tv=None,flat=None,f0=None):
    """buy at the ask at second i, sell at the bid one second after the futures rule fires. returns net %, j_exit, why"""
    D=day(d); f=D['f']; q=D['q'].get(px(D,key))
    if q is None or i>=22490: return None
    if f0 is None and not np.isfinite(f[i]): return None
    e=q[i,1]
    if not e>0: return None
    f0=f[i] if f0 is None or f0!=f0 else f0; best=0.; last=min(flat or 22500,(15*60+25-555)*60)
    x=(f[i+1:last]-f0)*s; ok=np.isfinite(x); b=np.maximum(np.maximum.accumulate(np.where(ok,x,-1e9)),0.)
    if rule=='12/20': st=np.where(b>=20,b-20,-12)
    elif rule=='12/6': st=np.where(b>=12,b-6,-12)
    elif rule=='half': st=np.where(b>=12,b/2,-12)
    else: st=np.where(b>=12,b-12,-12)
    with np.errstate(invalid='ignore'): h=np.flatnonzero(ok&(x<=st))
    k,why=(i+1+h[0],'TRAIL' if b[h[0]]>=12 else 'STOP') if len(h) else (last,'TIME')
    if rule.startswith('nft'):
        n=int(rule[3:]); 
        if n-1<len(x) and i+n<k and x[n-1]<=0: k,why=i+n,'NFT'
    if tv is not None and max(tv,i+1)<=k: k,why=max(tv,i+1),'TV'
    best=float(b[min(k-i-1,len(b)-1)]); m=k+1
    while m<22499 and not q[m,0]>0: m+=1
    return (q[m,0]/e-1)*100-FEE,m,why,best
