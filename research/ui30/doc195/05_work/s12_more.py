import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
import math, json, time, numpy as np, pandas as pd
W='D:/ApexOptions/research/ui30/doc195/05_work/'; T=time.time()
x=pd.read_pickle(W+'paths.pkl.gz'); a=pd.read_pickle(W+'acct.pkl.gz'); g=x.books.str.split('|'); P=x[(~x.tf)&g.map(lambda s:'apex_edge' in s or 'spot_orb45' in s)].copy()
print('--- how much of a loss the lowest offer of the first minute would have taken off (hindsight, the best anyone could have had)')
for nm,z in (('account, document screen',a[a.ok]),('live pair, all',P)):
    L=z[(z.net<0)&z.lows60.notna()].copy(); L['off']=(L.paid-L.lows60).clip(lower=0); L['need']=-L.net/L.qty; en=L[L.off>=L.need]; o=L[L.off<L.need]
    print(f"{nm:26s} losers {len(L)} lost {L.net.sum():+,.0f} | erased {len(en)}: they lost {en.net.sum():+,.0f}, usual {en.net.median():+,.0f} (the others usual {o.net.median():+,.0f}) | share of the loss taken off, usual {100*(L.off/L.need).clip(upper=1).median():.0f}% | all together {100*(np.minimum(L.off,L.need)*L.qty).sum()/-L.net.sum():.0f}%")
print('--- account on the recorded offer and bid instead of the last price, document screen')
z=a[a.ok&(a.entry_ask>0)&a.lows60.notna()&a.net_real.notna()]; off=z.entry_ask-z.lows60; L=z.net_real<0; V=z.net_real>0; need=-z.net_real/z.qty
print('lost',L.sum(),'cheaper',(L&(off>.001)).sum(),'enough',(L&(off>.001)&(off>=need)).sum(),'fall',round(off[L].median(),2),'need',round(need[L].median(),2),'| won',V.sum(),'cheaper',(V&(off>.001)).sum(),'never',(V&(off<=.001)).sum())
print('--- what getting in and out costs if nothing moves: spread at the purchase plus both charges')
def sellfee(v,q,sl): return 1.18*(20*math.ceil(q/sl)+.0003563*v)+.0015*v
def buyfee(v,q,sl): return 1.18*(20*math.ceil(q/sl)+.0003563*v)+.00003*v
for nm,z in (('account, all 334',a),('live pair, all 146',P),('live pair, December',P[P.session>='2026-12-01'])):
    z=z[(z.entry_ask>0)&(z.entry_bid>0)]; sl=[3510 if s<'2026-11-02' else 1755 for s in z.session]
    ch=np.array([buyfee(A*q,q,s)+sellfee(A*q,q,s) for A,q,s in zip(z.entry_ask,z.qty,sl)]); sp=((z.entry_ask-z.entry_bid)*z.qty).to_numpy(); v=(z.entry_ask*z.qty).to_numpy(); c=100*(ch+sp)/v
    print(f"{nm:22s} n {len(z)} charges {100*np.median(ch/v):.2f}% spread {100*np.median(sp/v):.2f}% together usual {np.median(c):.2f}% nine in ten between {np.percentile(c,5):.2f} and {np.percentile(c,95):.2f}% most {c.max():.2f}%  a unit usual {np.median((ch+sp)/z.qty):.2f}")
print('--- the eight trades'); 
for t in json.load(open(W+'eight.json')):
    e=[r for r in pd.read_pickle(W+'pairjson.pkl.gz').query("acct and session==@t['day'] and time_in==@t['time_in']").itertuples()][0]; q=t['qty']
    sp=(e.entry_ask-e.entry_bid)*q; ch=t['buy_fee']+sellfee(e.entry_bid*q,q,1755); print(t['day'][8:],t['time_in'],'charges',round(ch),'spread',round(sp),'depth',round((t['fill_entry']-e.entry_ask)*q),'together',round(ch+sp+(t['fill_entry']-e.entry_ask)*q),f"= {100*(ch+sp)/(t['fill_entry']*q):.2f}%")
print(round(time.time()-T,1),'s')
