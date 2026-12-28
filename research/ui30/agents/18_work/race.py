import pickle,datetime as D,zlib,json
Q,ch=pickle.load(open("tape24.pkl","rb"))
IST=D.timezone(D.timedelta(hours=5,minutes=30)); ep=lambda s:int(D.datetime.fromisoformat("2026-12-24T"+s).replace(tzinfo=IST).timestamp())
for hm in ("11:07:00","11:07:10","11:08:00"):
  for r in("CE","PE"):
    q=Q[f"NIFTY|OPT|2026-12-29|25350|{r}"]; t=ep(hm)
    while t not in q:t+=1
    a=float(q[t][0]); hit=None
    for s in sorted(x for x in q if t<x<t+900):
        p=float(q[s][0])
        if p>=1.1*a: hit=("+10",s-t);break
        if p<=.9*a: hit=("-10",s-t);break
    print(hm,r,a,hit)
