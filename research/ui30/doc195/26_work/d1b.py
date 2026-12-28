from c import *
T=[t for t in load() if t.acct]; D={}
for t in sorted(T,key=lambda t:t.to): D.setdefault(t.day,[]).append(t)
R=[]
for d,v in D.items():
    c=np.cumsum([t.net for t in v]); top=c.max()
    if top>0: R.append((round(float(top-c[-1]),2),d,round(float(top),2),round(float(c[-1]),2),v[int(c.argmax())].r.get('time_out'),v[0].book))
for x in sorted(R,reverse=True)[:22]: print(x)
