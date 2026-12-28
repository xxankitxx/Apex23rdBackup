"""The engine's UP-break rule (strike_levels.py) rewritten for one price a second: 1 % beyond a level at least five minutes old; each level breaks once.
Levels: day high, swing high (minute beats two on each side), opening range high. Previous-day levels only if given. px = array, one price a second, NaN = none."""
def ups(px,prior=()):
    px=px.tolist(); hi=None; hi_t=0; orh=None; bm=-1; bh=0.; bars=[]; piv=[]; done=set(); last=None; out=[]; t=-1
    for p in px:
        t+=1
        if p!=p or p<=0: continue
        if hi is None: hi,hi_t,last=p,t,p
        elif p>last:                                      # only a rise can break upward
            if p>hi*1.01 and last<=hi*1.01 and t-hi_t>=300: 
                k=('day high',round(hi,2)); 
                if k not in done: done.add(k); out.append((t,k[1],k[0],p))
            for a,b in piv:
                if last<=a*1.01<p and t-b>=300:
                    k=('swing high',a)
                    if k not in done: done.add(k); out.append((t,a,k[0],p))
            if orh is not None and last<=orh*1.01<p:
                k=('OR high',round(orh,2))
                if k not in done: done.add(k); out.append((t,k[1],k[0],p))
            for a,n in prior:
                if last<=a*1.01<p and (n,a) not in done: done.add((n,a)); out.append((t,a,n,p))
        if p>hi: hi,hi_t=p,t
        if t<900: orh=p if orh is None or p>orh else orh
        m=t//60
        if m!=bm:
            if bm>=0:
                bars.append((bm,bh)); del bars[:-5]
                if len(bars)==5:
                    c=bars[2][1]
                    if c>bars[0][1] and c>bars[1][1] and c>bars[3][1] and c>bars[4][1]: piv=(piv+[(round(c,2),bars[2][0]*60+60)])[-6:]
            bm,bh=m,p
        elif p>bh: bh=p
        last=p
    return out
