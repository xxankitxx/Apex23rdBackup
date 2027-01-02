"""Exploratory market readings. Learn cut points in the first older year only."""
from pathlib import Path
import pickle
import numpy as np


def previous_loss(trades, at):
    """A simultaneous exit has no known ordering in second-level records."""
    prior = [trade for trade in trades if trade.get("o") is not None and trade["o"] < at]
    if not prior:
        return 0.
    last = max(trade["o"] for trade in prior)
    flags = {trade["ret"] <= 0 for trade in prior if trade["o"] == last}
    return float(flags.pop()) if len(flags) == 1 else np.nan


def rows(v,kind):
    o=[]
    for d,x,q in v:
        for t in q:
            if not t.get('f') or not t.get('g'): continue
            k='orb' if t['b']!='apex_edge' else ('retest' if t['dte']==0 else 'pullback')
            f={**t['g'],**{a:t['f'][a] for a in('rng','imp_min','pull_min','eff','day_rng','day_side','pos','avg_side','m')}}; f['dte']=t['dte']; f['day_vs_move']=t['f']['day_rng']/(t['g']['rv']*t['f']['m']**.5) if t['g']['rv'] else np.nan
            f['target_sig']=2*f['stop_sig']; f['imp_sig']=t['f']['rng']/(t['g']['rv']*45**.5) if t['g']['rv'] else np.nan; f['call']=float(t['rr']=='CE'); f['after_loss']=previous_loss(q, t['i'])
            if k==kind: o.append((t['ret'],f,t))
    return o
def s(a):
    a=np.array(a); return f"{(a<=0).sum():3}/{len(a):3} {100*(a<=0).mean():3.0f}% {a.mean():+5.1f}" if len(a) else "   -            "

def main():
    base = Path(__file__).resolve().parent
    A = sorted(pickle.loads((base / "older_g.pkl").read_bytes()))
    Z = pickle.loads((base / "recent_g.pkl").read_bytes())
    h = len(A) // 2
    S={"year 1":A[:h],"year 2":A[h:],"live weeks":Z}; print({k:(v[0][0],v[-1][0]) for k,v in S.items()})
    for kind,nm in(('pullback','PULLBACK (not expiry)'),('retest','RETEST (same book, expiry day)'),('orb','OPENING RANGE')):
        D={k:rows(v,kind) for k,v in S.items()}; print(f"\n=== {nm}   all: "+' | '.join(f"{k} {s([r[0] for r in v])}" for k,v in D.items()))
        fs=[f for f in D['year 1'][0][1] if f not in('target_sig',)]; res=[]
        def diff(v,f,a,b):
            x=np.array([r[1].get(f,np.nan) for r in v],float); y=np.array([r[0] for r in v]); lo,hi=y[x<=a],y[x>b]
            if len(lo)<5 or len(hi)<5: return None
            return lo,hi,(hi.mean()-lo.mean())/np.sqrt(hi.var()/len(hi)+lo.var()/len(lo)+1e-9)
        for f in fs:
            x=np.array([r[1].get(f,np.nan) for r in D['year 1']],float); x=x[np.isfinite(x)]
            if not len(x): continue
            if f in('call','after_loss'): a=b=.5
            else: a,b=np.percentile(x,[33.3,66.7])
            if f == 'vix': a, b = round(a, 2), round(b, 2)  # match published VIX boundaries
            e=diff(D['year 1'],f,a,b)
            if e: res.append((f,a,b,e))
        res.sort(key=lambda r:-abs(r[3][2])); ok2=ok3=0
        print(f"{'reading':12}{'low if <=':>9}{'high if >':>10} | year 1: lost low, high | year 2 | live weeks | t")
        for f,a,b,e in res:
            u=[e]+[diff(D[k],f,a,b) for k in('year 2','live weeks')]; sg=[np.sign(z[2]) if z else 0 for z in u]; same=sg[0]==sg[1]==sg[2]
            ok2+=sg[0]==sg[1]; ok3+=same
            print(f"{f:12}{a:9.2f}{b:10.2f} | "+' | '.join(f"{s(z[0])}  {s(z[1])}" if z else '-'.center(36) for z in u)+f" | {' '.join(f'{z[2]:+.1f}' if z else '  - ' for z in u)}{'  <== same way in all three' if same and abs(u[0][2])>1 and abs(u[1][2])>1 else ''}")
        print(f"same direction in year 2: {ok2}/{len(res)}, in all three: {ok3}/{len(res)}")


if __name__ == "__main__":
    main()
