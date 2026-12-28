"""Agent 03: what the page would have printed at 30, 60, 120 s for the same trades (tables of today, read only), against what happened."""
from record import *
import sys; sys.path.insert(0,'D:/ApexOptions')
from apex.engine import summit_odds as SO, winchance as WC
from collections import Counter
own=SO.load_pair(); tbl=SO.load(); wt=json.load(open('D:/ApexOptions/data/learning/win_chance.json',encoding='utf-8'))
print('pair table',own['first'],own['last'],own['trades'],'trades')
def page(t,h):
    """the number the live pair's card prints: under 60 s the book's own share, then the counted share of the band the old model picks"""
    if h<60: return 100*own['books'][t.book]['won']/own['books'][t.book]['n'],None,None
    k=np.where(t.t<=h)[0]
    if not len(k) or t.t[k[-1]]<h-3: return None,None,None
    ask=fl(t.m['entry_ask']) or t.paid; g=100*(t.b[k[-1]]/ask-1)
    p=100*SO.predict(tbl['weights'],t.book,h,g,t.m['expiry']==t.day); p=round(p,1); b=min(4,int(p/20)); return own['bands'][b]['happened'],b,p
def old(t,h):
    """the older in-trade number (winchance), still used for any account other than the pair"""
    k=np.where(t.t<=h)[0]
    if not len(k): return None
    r=WC.chance(wt,t.book,100*(t.b[k[-1]]/t.paid-1),h); return r and r['p_show']
rows=[]
for t in L:
    if not ok(t): continue
    for h in(30,60,120):
        v=at(t,h)
        if v is None: continue
        pg,b,p=page(t,h); rows.append(dict(t=t,h=h,v=100*v/t.cost,c=cell(100*v/t.cost),y=100.*(t.net>0),pg=pg,b=b,p=p,old=old(t,h)))
if __name__=='__main__':
    for h in(30,60,120):
        for c in('0-2','2-5','>5','not red'):
            x=[r for r in rows if r['h']==h and r['c']==c]
            print(f"{h:3d}s {c:8s} n {len(x):3d} counted {np.mean([r['y'] for r in x]):5.1f} | page says on average {np.mean([r['pg'] for r in x]):5.1f} (from {min(r['pg'] for r in x)} to {max(r['pg'] for r in x)}) | model behind it {np.mean([r['p'] for r in x]) if h>=60 else float('nan'):5.1f} | older winchance {np.mean([r['old'] for r in x]):5.1f} | bands {dict(sorted(Counter(r['b'] for r in x).items(),key=str))}")
        x=[r for r in rows if r['h']==h and r['c']!='not red']; print(f"{h:3d}s red all n {len(x)} counted {np.mean([r['y'] for r in x]):.1f} page {np.mean([r['pg'] for r in x]):.1f} older {np.mean([r['old'] for r in x]):.1f}  gap counted minus page, 95 % days",[round(z,1) for z in rng_([(r['t'].day,r['y']-r['pg']) for r in x])[:2]])
    # which is the better forecast? squared error, whole days resampled. in-sample for the page's table.
    for h in(60,120):
        x=[r for r in rows if r['h']==h]; base=np.mean([r['y'] for r in x])
        print(h,'squared error x100: page',round(np.mean([(r['y']-r['pg'])**2 for r in x])/1e2,2),'flat',round(np.mean([(r['y']-base)**2 for r in x])/1e2,2))
