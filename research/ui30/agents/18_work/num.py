import pickle,sys,datetime as D,collections as C
Q,ch=pickle.load(open("tape24.pkl","rb"))
IST=D.timezone(D.timedelta(hours=5,minutes=30))
ep=lambda s:D.datetime.fromisoformat("2026-12-24T"+s).replace(tzinfo=IST).timestamp()
print(len(Q),len(ch)); 
for k in list(Q): print(k,len(Q[k]),end=" | ")
def at(k,t,w=120):
    q=Q[k]
    for d in range(w):
        if int(t)-d in q: return q[int(t)-d]
print()
for k in Q:
    if any(x in k for x in("25450|PE","25400|CE","HDFCBANK")):
        for hm in("10:10:00","11:09:00","13:45:00","15:10:00"):
            a,b,c=at(k,ep(hm)),at(k,ep(hm)-300),at(k,ep(hm)-1860)
            if a and b and c and a[6]: print(k,hm,"OI",a[6],"5min",a[6]-b[6],"31min",a[6]-c[6],"ltp",a[0])
# seconds with any packet per minute gaps
allsec=set()
for q in Q.values(): allsec|=set(q)
s0,s1=int(ep("09:15:00")),int(ep("15:30:00"))
print("live secs share",sum(1 for s in range(s0,s1) if s in allsec)/(s1-s0))
t=[c[0] for c in ch]; t=[x/1e9 if x>1e12 else x for x in t]
g=[(round(b-a),D.datetime.fromtimestamp(a,IST).strftime("%H:%M:%S")) for a,b in zip(t,t[1:])]
print("chain gaps",sorted(g,reverse=True)[:6],"median",sorted(g)[len(g)//2] if g else None)
