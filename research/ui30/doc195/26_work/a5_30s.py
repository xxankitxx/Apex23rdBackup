"""The win number from 30 s: the real function, the real quotes; bands counted again without the day being judged."""
from c import *
import sys,json; sys.path.insert(0,'D:/ApexOptions')
from apex.engine import summit_odds as SO
tbl=SO.load(); own=SO.load_pair()
P=[t for t in load() if t.pair and abs(t.near)<=1]
def gain(t,h):
    j=np.flatnonzero(t.mt<=h)
    if t.to-t.ti<h or not len(j) or t.mt[j[-1]]<h-3: return None
    ask=t.r.get('entry_ask') or t.paid; return 100*(t.bid[t.k[j[-1]]]/ask-1)
def band(t,h,g): return min(4,int(round(100*SO.predict(tbl['weights'],t.book,max(h,0),g,t.r['expiry']==t.day),1)/20))
# whole minutes 1..30 -> the bands each trade stood in
stood={}
for t in P:
    s=set()
    for m in range(1,31):
        g=gain(t,60*m)
        if g is not None: s.add(band(t,60*m,g))
    stood[t]=s
def counted(b,skip=None,lo='2026-11-09',hi='2026-12-23'):
    x=[t for t in P if b in stood[t] and t.day!=skip and lo<=t.day<=hi]; return (100*np.mean([t.net>0 for t in x]) if x else np.nan),len(x)
print('my count of the five bands',[(round(counted(b)[0],1),counted(b)[1]) for b in range(5)],'| file',[(b['happened'],b['n']) for b in own['bands']])
print('share won over all pair trades used',round(100*np.mean([t.net>0 for t in P]),1),len(P))
def rng(v): return days(v)[1].round(2)
for h in (30,45,60,90,120):
    Z=[]
    for t in P:
        g=gain(t,h)
        if g is None: continue
        b=band(t,h,g); y=100.*(t.net>0); bk=own['books'][t.book]; flat=100*bk['won']/bk['n']
        x=[u for u in P if u.book==t.book and u.day!=t.day and '2026-11-09'<=u.day<='2026-12-23']; fl_=100*np.mean([u.net>0 for u in x])
        Z.append((t,b,y,own['bands'][b]['happened'],flat,counted(b,t.day)[0],fl_))
    e=lambda i,j:[(z[0].day,((z[2]-z[j])**2-(z[2]-z[i])**2)/100) for z in Z]      # >0: i guesses better than j
    print(f'{h:3d}s n {len(Z)} | error page band {np.mean([(z[2]-z[3])**2 for z in Z])/100:.2f} book share {np.mean([(z[2]-z[4])**2 for z in Z])/100:.2f} gain {np.mean([v for _,v in e(3,4)]):+.2f} {rng(e(3,4))} | day left out: band {np.mean([(z[2]-z[5])**2 for z in Z])/100:.2f} book {np.mean([(z[2]-z[6])**2 for z in Z])/100:.2f} gain {np.mean([v for _,v in e(5,6)]):+.2f} {rng(e(5,6))}')
    for b in range(5):
        q=[z for z in Z if z[1]==b]
        if q: print(f'      would print {q[0][3]} -> won {np.mean([z[2] for z in q]):.0f} of 100, {len(q)} trades, range {rng([(z[0].day,z[2]) for z in q]).round()}')
