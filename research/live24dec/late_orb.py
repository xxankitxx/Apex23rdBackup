"""24 Dec. Neighbour check on the one check that passed in patterns.py: Opening range bought when Nifty is already X % from its open.
0.6 came from today's 11:06 put, not from a search. Here the lines beside it, plus the money sum of each group, middle fill version only."""
from patterns import *
H=list(csv.DictReader(open('live23dec/M/trades_hist2.csv')))
def spot(d): return {int(t[11:13])*60+int(t[14:16])-555:(o,c) for t,o,c in con.execute("select ts,o,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+' 09:15',d+' 15:30'))}
R=[dict(r,net=float(r['net_ret'])) for r in H if r['mode']=='path' and r['book']=='spot_orb45']; C={}
for r in R:
    sp=C.get(r['day']) or C.setdefault(r['day'],spot(r['day'])); m=int(r['time_in'][:2])*60+int(r['time_in'][3:5])-556
    r['g']=100*(sp[m][1]/sp[0][0]-1)*(1 if r['side']=='CE' else -1) if m in sp and 0 in sp else None
R=[r for r in R if r['g'] is not None]
for x in(.3,.4,.5,.6,.7,.8,1.):
    a=[r['net'] for r in R if r['g']>=x]; b=[r['net'] for r in R if r['g']<x]; print('line %.1f: beyond %d trades, %d lost, mean %+.2f, sum %+.0f | before %d trades, %d lost, mean %+.2f, sum %+.0f'%(x,len(a),sum(v<=0 for v in a),np.mean(a),sum(a),len(b),sum(v<=0 for v in b),np.mean(b),sum(b)))
for lo,hi in((-9,0),(0,.2),(.2,.4),(.4,.6),(.6,9)):
    a=[r['net'] for r in R if lo<=r['g']<hi]; print('band %s to %s: %d trades, %d lost, mean %+.2f'%(lo,hi,len(a),sum(v<=0 for v in a),np.mean(a)))
