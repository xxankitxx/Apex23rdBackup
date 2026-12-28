import sys,pickle,rules as R
R.fair=lambda s,i,d,K,k:(100*(s.D.ltp[k,i]/s.D.ltp[k,i-300]-1) if s.zero and s.D.ltp[k,i-300]>0 else None)
S=[('8 expiry, option already up',f'{x} %',dict(dear=x)) for x in(15,25,35)]; out={}
for day in R.B.days():
    if day=='2026-12-03': continue
    s=R.Day(day)
    if not s.zero: continue
    for ext in(5,0):
        for n,t,k in S: out[(n,t,ext,day)]=R.run(s,ext,**k)
pickle.dump((S,out,[]),open('res8.pkl','wb')); print(len(out))
