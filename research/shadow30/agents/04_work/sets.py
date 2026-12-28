"""The settings, one place, used on tape and on two years. A base = the book's other sales rules."""
from lib import *
import re
ROUND=lambda n:n.isdigit()
BASE={'RG':RG,'LT':dict(LT,lvl=False)}
def real(lv): return [a for a in lv if not ROUND(a[1])]
def rnd(lv): return [a for a in lv if ROUND(a[1])]
def far(lv,x,sp,d): return [a for a in lv if (a[0]-sp)*d>=x]
def moved(lv,rng,sp,d): 
    o=[(a[0]+rng.uniform(15,85)*rng.choice([-1,1]),'R') for a in lv]; return sorted([a for a in o if (a[0]-sp)*d>=5],key=lambda a:(a[0]-sp)*d)
def level0(why): 
    m=re.search(r'min (?:high|low) ([\d.]+)',why or ''); return float(m[1]) if m else None
def settings(lv,sp,d,pb,exp):
    """name -> (idea, rule changes, levels). Same entry in all of them."""
    S={}
    for b,p in BASE.items():
        L=dict(p,lvl=True)
        S[b,'none']=(p,lv); S[b,'A1']=(L,lv); S[b,'A2']=(L,real(lv)); S[b,'A3']=(L,rnd(lv))
        for x in(15,25,40): S[b,f'B{x}']=(L,far(lv,x,sp,d))
        S[b,'G']=(dict(L,be=(8,2)),lv)
        for x in(3,6,9): S[b,f'D{x}']=(dict(L,lost=x) if exp else L,lv)
        for x in(16,20,30): S[b,f'E{x}']=(dict(L,trail=float(x)) if exp else L,lv)
    return S
