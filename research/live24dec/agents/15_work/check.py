"""Overlap again on trades_hist2.csv (the file behind the pair's published table) and three trades re-read from the database."""
import csv,sqlite3,collections
T=list(csv.DictReader(open("trades.csv"))); by=collections.defaultdict(list); mn=lambda s:int(s[:2])*60+int(s[3:5])+int(s[6:])/60-555
for r in csv.DictReader(open("../../../live23dec/M/trades_hist2.csv")):
    if r['mode']=='path': by[r['day']].append((r['book'],mn(r['time_in']),mn(r['time_out']),r['side'][0]=='C',float(r['net_ret'])))
C=collections.Counter()
for t in T:
    p=by[t['day']]; e,x,s=int(t['e']),int(t['x']),t['side']=='1'
    C['pair holding at entry']+=any(a<=e<b for _,a,b,_,_ in p); C['pair trade inside hold']+=any(a<x and b>e for _,a,b,_,_ in p)
    for k in ('apex_edge','spot_orb45'): C[k+' same side within 15 min']+=any(z==k and c==s and abs(a-e)<=15 for z,a,_,c,_ in p)
    C['pair entries blocked by our hold']+=sum(e<=a<x for _,a,_,_,_ in p); C['their net % summed (x100)']+=round(100*sum(v for _,a,_,_,v in p if e<=a<x))
    C['pair day lost']+=sum(z[4] for z in p)<0; C['both lost']+=sum(z[4] for z in p)<0 and float(t['gross'])<.51
print(len(T),"trades; pair trades on those days",sum(len(by[t['day']]) for t in T)); print(dict(C))
c=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True); E=dict(c.execute("select day,expiry from expiries")); h=lambda m:"%02d:%02d"%divmod(555+m,60)
for i in (5,200,400):
    t=T[i]; d=t['day']; e,x=int(t['e']),int(t['x']); q=lambda k,m,a:c.execute("select min(l),max(h) from bars where kind='spot' and strike=0 and interval='1minute' and ts>=? and ts<?",(d+" "+h(m),d+" "+h(a))).fetchone()
    r="call" if t['side']=='1' else "put"; o=lambda m:c.execute("select ts,o from bars where kind='opt' and interval='1minute' and expiry=? and strike=? and right=? and ts>=? order by ts limit 1",(E[d],float(t['strike']),r,d+" "+h(m))).fetchone()
    print(d,r,t['strike'],t['why'],"range",q(0,0,30),"before trigger",q(0,30,e-1) if e>31 else None,"trigger min",q(0,e-1,e),"entry",t['en'],o(e),"exit",t['ex'],o(x))
