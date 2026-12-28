from core import *
from ledger import books,R
A=load(lambda m:m['acct'] and (m['day'],m['time_in']) in {('2026-12-08','10:09:01'),('2026-12-15','09:47:06'),('2026-12-21','10:09:48'),('2026-12-24','09:28:57')})
lev={}
for d in sorted({t.day for t in A}):
    for k,b in books(R+d+'.json'):
        if k=='conductor':
            for x in b['trades']: lev[d,x['time_in']]=x
            break
for t in A:
    x=lev[t.day,t.m['time_in']]; sr=x.get('sr_in') or {}
    print(f"\n{t.day} {t.m['time_in']} {t.m['key']} src {t.m['src']} units {t.q} paid {t.paid} sold {t.sold} at {t.m['time_out']} held {t.to-t.ti:.0f}s reason {t.m['reason'][:60]} net {t.net:.0f} ({100*t.net/t.cost:+.1f}%) screen {t.screen} near {t.near:.2f}")
    print('  levels: sup',(sr.get('sup') or [])[:2],'res',(sr.get('res') or [])[:2],'px',sr.get('px'))
    s=(sr.get('sup') or [[None,None]])[0][0]; r=(sr.get("res") or [[None,None]])[0][0]
    a=t.ask[t.j]; 
    if s: h=np.where(a<s)[0]; print('  first ask below support at',round(t.t[h[0]],1) if len(h) else None)
    if r: h=np.where(t.b>r)[0]; print('  first bid above resistance at',round(t.t[h[0]],1) if len(h) else None)
    f=np.where(t.full&(t.t<=60))[0]; k=np.where(t.t<=60)[0][-1]
    print('  last full-quantity mark by 60 s: at',round(t.t[f[-1]],2),'Rs',round(t.mark[f[-1]]),f'({100*t.mark[f[-1]]/t.cost:+.2f}%)','| last top-bid mark at',round(t.t[k],2),'Rs',round(t.mark[k]),'| best full mark',round(t.mark[t.full].max()),'worst full',round(t.mark[t.full].min()),'| worst top',round(t.mark.min()),'at',round(t.t[t.mark.argmin()]),'s')
    w=np.where((t.t>50)&(t.t<70))[0]; print('  50-70 s:',[(round(t.t[i],1),round(t.b[i],2),int(t.bq[t.j[i]]),round(t.mark[i])) for i in w][::2])
