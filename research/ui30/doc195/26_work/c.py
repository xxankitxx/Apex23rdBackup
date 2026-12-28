"""Agent 26: core. My own trade objects from the ledgers and the second archive."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import numpy as np,pickle,gzip,glob,math
W='D:/ApexOptions/research/ui30/doc195/26_work/'
def slices(q,day): f=(3510 if day<'2026-11-02' else 1755); return -(-q//f)
def fee(v,q,buy,day):                       # v = price*units, may be an array
    return 1.18*(20*slices(q,day)+v*.0003563)+v*(.00003 if buy else .0015)
class Tr: pass
def load():
    out=[]
    for f in sorted(glob.glob(W+'pth_*.pkl.gz')):
        for r in pickle.load(gzip.open(f)):
            t=Tr(); t.r=r; t.day=r['day']; t.book=r['book']; t.acct=r['acct']; t.pair=r['pair']; t.q=int(r['qty']); t.ti=r['t_in']; t.to=r['to_']
            tf=bool(r.get('true_fill')) and r.get('fill_entry') is not None and r.get('fill_exit') is not None; t.tf=tf
            t.paid=round(r['fill_entry'],2) if tf else r['entry']; t.sold=round(r['fill_exit'],2) if tf else r['exit']
            t.paid=r['fill_entry'] if tf else r['entry']; t.sold=r['fill_exit'] if tf else r['exit']
            t.V=t.paid*t.q; t.fb=fee(t.V,t.q,True,t.day)
            t.net=r['net_rs'] if tf and r.get('net_rs') is not None else (t.sold-t.paid)*t.q-t.fb-fee(t.sold*t.q,t.q,False,t.day)
            Q=r['q']; t.ok_=Q is not None and len(Q)>0
            if t.ok_:
                a=np.round(Q[:,:5].astype(float),2); t.last,t.bid,t.bq,t.ask,t.aq=a.T; t.age=Q[:,5]
                sec=np.arange(len(a))+r['s0']; t.i0=int(t.ti)-r['base']; t.i1=int(t.to)-r['base']; t.sec=sec
                t.at=sec+r['base']+1-t.ti                                  # end of the second, counted from the purchase
                t.good=(t.age==0)&(t.bid>0)&(t.ask>=t.bid)&(t.bq>0)&(t.aq>0)&(t.ask<=1.05*t.bid)
                t.k=np.flatnonzero(t.good&(sec>t.i0)&(sec<t.i1))
                n=t.i1-t.i0-1; e=np.r_[t.i0,sec[t.k],t.i1]
                t.share=len(t.k)/n if n>0 else 0; t.gap=int(np.diff(e).max())-1 if len(t.k) else 999
                z=np.flatnonzero(sec==t.i0); t.near=100*(t.last[z[0]]/t.paid-1) if len(z) else np.nan
                t.scr=bool(len(t.k) and not r.get('gap') and abs(t.near)<=1 and t.share>=.8 and t.gap<=10 and t.at[t.k[0]]<=5)
                b=t.bid[t.k]; t.m=(b-t.paid)*t.q-t.fb-fee(b*t.q,t.q,False,t.day); t.mt=t.at[t.k]; t.full=t.bq[t.k]>=t.q; t.g=100*(b/t.paid-1)
            else: t.scr=False; t.k=np.zeros(0,int); t.m=np.zeros(0); t.mt=np.zeros(0); t.full=np.zeros(0,bool); t.g=np.zeros(0)
            out.append(t)
    return out
def mark(t,h,full,fresh=3):
    if t.to-t.ti<h: return None
    j=np.flatnonzero((t.mt<=h)&(t.full if full else True))
    return float(t.m[j[-1]]) if len(j) and t.mt[j[-1]]>=h-fresh else None
def days(vals,B=20000,seed=26,f='sum'):
    """vals: list of (day,v). whole days redrawn; 95 % range of the sum, and of the mean"""
    d={}
    for a,v in vals: d.setdefault(a,[]).append(v)
    k=sorted(d); s=np.array([sum(d[x]) for x in k]); n=np.array([len(d[x]) for x in k]); r=np.random.default_rng(seed).integers(0,len(k),(B,len(k)))
    S=s[r].sum(1); N=n[r].sum(1); return np.percentile(S,[2.5,97.5]),np.percentile(S/N,[2.5,97.5]),len(k)
