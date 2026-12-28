"""Agent 03 core: paths -> marks after charges. Written from Document 195's description (section 1 and 2), not from 195N's code."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import json,glob,math,numpy as np
H='D:/ApexOptions/research/ui30/doc195/03_work/'
def leg(price,q,day,buy):
    """charges on one leg, the document's stated proxy: 1.18 x (Rs 20 x slices + 0.0003563 x value) + stamp on the buy or STT on the sale"""
    v=price*q; slices=math.ceil(q/(3510 if day<'2026-11-02' else 1755))
    return 1.18*(20*slices+0.0003563*v)+(0.00003 if buy else 0.0015)*v
def fl(x):
    try: x=float(x); return x if math.isfinite(x) else None
    except Exception: return None
class T: pass
def load(which=None):
    out=[]
    for p in sorted(glob.glob(H+'paths_2026-*.npz')):
        with np.load(p,allow_pickle=False) as z: q=z['q'];off=z['off'];meta=json.loads(str(z['meta']))
        for i,m in enumerate(meta):
            if which and not which(m): continue
            t=T(); t.m=m; t.day=m['day']; t.book=m['book']; t.q=int(float(m['qty'])); t.ti=float(m['t_in'])
            t.to=fl(m['t_out']); t.clock='stored' if t.to else 'fill+hold'; t.to=t.to or t.ti+float(m['hold_s'])
            t.true=str(m['true_fill'])=='True'
            t.paid=fl(m['fill_entry']) if t.true else fl(m['entry']); t.sold=fl(m['fill_exit']) if t.true else fl(m['exit'])
            if t.true and (t.paid is None or t.sold is None): t.paid,t.sold=fl(m['entry']),fl(m['exit'])
            t.buyfee=leg(t.paid,t.q,t.day,True); t.cost=t.paid*t.q
            t.net=fl(m['net_rs']) if t.true and fl(m['net_rs']) is not None else (t.sold-t.paid)*t.q-t.buyfee-leg(t.sold,t.q,t.day,False)
            a=q[off[i]:off[i+1]].astype(float); s=np.arange(len(a))+m['s0']; b=m['base']
            t.s=s; t.last,t.bid,t.bq,t.ask,t.aq=(np.round(a[:,k],2) for k in range(5)); t.age=a[:,5]; t.at=s+b+1-t.ti     # at = seconds after the purchase, end of the bucket
            ok=(t.age==0)&(t.bid>0)&(t.ask>=t.bid)&(t.bq>0)&(t.aq>0)&(t.ask<=1.05*t.bid); t.ok=ok
            t.inside=(s>int(t.ti)-b)&(s<int(t.to)-b)
            j=np.where(ok&t.inside)[0]; t.j=j; t.t=t.at[j]; t.b=t.bid[j]
            t.mark=(t.b-t.paid)*t.q-t.buyfee-np.array([leg(x,t.q,t.day,False) for x in t.b]) if len(j) else np.zeros(0)
            t.full=t.bq[j]>=t.q
            n_in=max(0,int(t.to)-int(t.ti)-1); t.share=len(j)/n_in if n_in else 0
            e=np.where(s==int(t.ti)-b)[0]; t.near=100*(t.last[e[0]]/t.paid-1) if len(e) else float('nan')
            edge=np.r_[int(t.ti)-b,s[j],int(t.to)-b]; t.gapmax=int(np.max(np.diff(edge))-1) if len(j) else 999
            t.screen=bool(len(j)) and str(m['gap'])!='True' and abs(t.near)<=1 and t.share>=.8 and t.gapmax<=10 and t.t[0]<=5
            out.append(t)
    return out
def at(t,h,full=False,fresh=3.0):
    """the last qualifying mark no more than `fresh` seconds before the checkpoint, only while the trade is still open; else None"""
    if t.to-t.ti<h: return None
    k=np.where((t.t<=h)&(t.full if full else True))[0]
    return float(t.mark[k[-1]]) if len(k) and t.t[k[-1]]>=h-fresh else None
def median(x): return float(np.median(x)) if len(x) else float('nan')
