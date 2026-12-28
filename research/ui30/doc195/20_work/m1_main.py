"""The six questions on the recorded days, exactly as PLAN.txt. Writes main.json and prints one line per group."""
from core import *
import json
from scipy.stats import spearmanr
B=10000
def fee(q,v,buy,day): return 1.18*(20*math.ceil(q/(3510 if day<'2026-11-02' else 1755))+.0003563*v)+v*(.00003 if buy else .0015)
def result(r,account):
    if account and r['true_fill']: return 100*r['net_rs']/(r['fill_entry']*r['qty'])
    a,b,q=r['entry_ask'],r['exit_bid'],r['qty']; return 100*((b-a)*q-fee(q,a*q,True,r['day'])-fee(q,b*q,False,r['day']))/(a*q)
def boot(days,V,stat,seed=20):
    """V: arrays by day; stat gets the resampled sums"""
    I=np.random.default_rng(seed).integers(0,len(days),(B,len(days))); return stat([v[I].sum(1) for v in V])
def rng_(z): z=z[np.isfinite(z)]; return [round(float(x),2) for x in np.percentile(z,[2.5,97.5,.4167,99.5833])]+[round(float(z.std()),2)]
def between(X,res,flag,strata):
    """yes minus no inside each stratum, combined"""
    X=[(r,v,f) for r,v,f in zip(X,res,flag) if f is not None]; days=sorted({r['day'] for r,_,_ in X}); ix={d:i for i,d in enumerate(days)}; S=sorted({strata(r) for r,_,_ in X}); V=[]
    for s in S:
        for y in (True,False):
            a,b=np.zeros(len(days)),np.zeros(len(days))
            for r,v,f in X:
                if strata(r)==s and bool(f)==y: a[ix[r['day']]]+=v; b[ix[r['day']]]+=1
            V+=[a,b]
    def stat(Z):
        num=den=0
        for i in range(len(S)):
            s1,n1,s0,n0=Z[4*i:4*i+4]
            with np.errstate(all='ignore'): w=np.where((n1>0)&(n0>0),n1*n0/(n1+n0),0); d=np.where(w>0,s1/n1-s0/n0,0)
            num=num+w*d; den=den+w
        with np.errstate(all='ignore'): return num/den
    pt=float(stat([np.array([v.sum()]) for v in V])[0]); z=boot(days,V,stat); h=len(days)//2; hv=[]
    for a,b in ((0,h),(h,len(days))): hv.append(round(float(stat([np.array([v[a:b].sum()]) for v in V])[0]),2))
    g=lambda y:[v for _,v,f in X if bool(f)==y]; o={}
    for y,nm in ((True,'yes'),(False,'no')):
        v=np.array(g(y)); o[nm]=dict(trades=len(v),days=len({r['day'] for r,_,f in X if bool(f)==y}),won=int((v>0).sum()),lost=int((v<=0).sum()),avg=round(float(v.mean()),2) if len(v) else None)
    o['per_book']={s:round(float((lambda q:q[0][0]/q[1][0]-q[2][0]/q[3][0])([np.array([v.sum()]) for v in V[4*i:4*i+4]])),2) if min(V[4*i+1].sum(),V[4*i+3].sum())>0 else None for i,s in enumerate(S)}
    r=rng_(z); o.update(diff=round(pt,2),r95=r[:2],r6=r[2:4],se=r[4],halves=hv,could_see=round(3.48*r[4],1)); return o
def seq(r): return inside(r)
def at(sec,bid,t):
    k=np.searchsorted(sec,t); return (float(sec[k]),float(bid[k])) if k<len(sec) else None
def moments(r):
    """when each of the three things was first known: question -> second after the purchase"""
    sec,b,a,q=seq(r); s=r['sr_in']; o={4:None,5:None,6:None}
    if not s or not len(sec): return o,sec,b
    if s.get('sup'):
        for st,bk,end in breaks(sec,b,a,s['sup'][0][0]):
            if o[4] is None and (bk or end)-st>=60: o[4]=st+60
            if o[5] is None and bk is not None and bk-st<60: o[5]=bk
    if s.get('res'):
        h=np.flatnonzero(b>s['res'][0][0]+1e-6)
        if len(h): o[6]=float(sec[h[0]])
    return o,sec,b
def has(r,q): s=r['sr_in']; return bool(s and s.get('sup' if q<6 else 'res'))
def within(X,res,q,strata):
    M=[moments(r) for r in X]; ev=[]
    for i,(r,(o,sec,b)) in enumerate(zip(X,M)):
        if not has(r,q) or o[q] is None: continue
        k=at(sec,b,o[q]+1)
        if k is None: continue
        g=100*(k[1]/r['entry_ask']-1); h=100*(r['exit_bid']/k[1]-1); c=[]
        for j,(r2,(o2,s2,b2)) in enumerate(zip(X,M)):
            if j==i or strata(r2)!=strata(r) or not has(r2,q) or (o2[q] is not None and o2[q]<=k[0]): continue
            k2=at(s2,b2,k[0]-.5)
            if k2 is None or k2[0]>k[0]+2: continue
            if abs(100*(k2[1]/r2['entry_ask']-1)-g)<=2: c.append(100*(r2['exit_bid']/k2[1]-1))
        ev.append((r['day'],h,(h-float(np.mean(c))) if len(c)>=3 else np.nan,g,k[0],len(c),i))
    n=[i for i,r in enumerate(X) if has(r,q)]; yes={e[-1] for e in ev}; out={}
    for nm,I in (('yes',[i for i in n if i in yes]),('no',[i for i in n if i not in yes])):
        v=np.array([res[i] for i in I]); out[nm]=dict(trades=len(v),days=len({X[i]['day'] for i in I}),won=int((v>0).sum()),lost=int((v<=0).sum()),avg=round(float(v.mean()),2) if len(v) else None)
    days=sorted({X[i]['day'] for i in n}); ix={d:i for i,d in enumerate(days)}
    def mean_(vals):
        a,b=np.zeros(len(days)),np.zeros(len(days))
        for e,v in vals: a[ix[e[0]]]+=v; b[ix[e[0]]]+=1
        with np.errstate(all='ignore'): z=boot(days,[a,b],lambda Z:Z[0]/Z[1])
        h=len(days)//2; hv=[round(float(a[u:w].sum()/b[u:w].sum()),2) if b[u:w].sum() else None for u,w in ((0,h),(h,len(days)))]; r=rng_(z)
        return dict(n=len(vals),mean=round(float(a.sum()/b.sum()),2),r95=r[:2],r6=r[2:4],se=r[4],halves=hv,could_see=round(3.48*r[4],1),better=int(sum(v>0 for _,v in vals)))
    out['hold_minus_sell']=mean_([(e,e[1]) for e in ev]); m=[(e,e[2]) for e in ev if e[2]==e[2]]
    out['against_equal_trades']=mean_(m) if len(m)>=5 else None
    out['gain_when_known']=round(float(np.median([e[3] for e in ev])),1); out['second_when_known']=round(float(np.median([e[4] for e in ev]))); return out
if __name__=='__main__':
    O={}; Q={1:q1,2:q2,3:q3}
    for nm,X in cohorts().items():
        acc=nm=='Account'; res=[result(r,acc) for r in X]; st=(lambda r:'all') if acc else (lambda r:r['book']); O[nm]=dict(trades=len(X),avg=round(float(np.mean(res)),2),won=int(sum(v>0 for v in res)),lost=int(sum(v<=0 for v in res)))
        for q,f in Q.items(): O[nm][q]=between(X,res,[f(r) for r in X],st)
        for q in (4,5,6): O[nm][q]=within(X,res,q,st)
        rm=[(r['sr_in']['room_up_pct'] if r['sr_in'].get('res') else 99,v) for r,v in zip(X,res) if r['sr_in']]; O[nm]['rank1']=[round(float(x),3) for x in spearmanr(*zip(*rm))]
        rn=[(min([v for v in nifty_levels(r).values() if v>zn(r)] or [9999])/(.1*r['entry']/abs(r['delta_in'])),v) for r,v in zip(X,res) if r['delta_in']]; O[nm]['rank2']=[round(float(x),3) for x in spearmanr(*zip(*rn))]
    json.dump(O,open(W+'main.json','w'),indent=1,default=str)
    for nm,o in O.items():
        print('=====',nm,o['trades'],'trades, won',o['won'],'lost',o['lost'],'average',o['avg'],'| rank correlations',o['rank1'],o['rank2'])
        for q in range(1,7):
            x=o[q]
            if q<4: print(q,'YES',x['yes'],'NO',x['no'],'\n    yes minus no',x['diff'],'95 %',x['r95'],'for six',x['r6'],'halves',x['halves'],'per book',x['per_book'],'could see',x['could_see'])
            else: print(q,'YES',x['yes'],'NO',x['no'],'\n    holding after it',x['hold_minus_sell'],'\n    against equal trades',x['against_equal_trades'],'| gain when known',x['gain_when_known'],'second',x['second_when_known'])
