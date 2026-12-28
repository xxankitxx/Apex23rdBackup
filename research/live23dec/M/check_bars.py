"""Independent check of every trade against the raw option minute bars (main session, 23 Dec)."""
import csv,sqlite3,collections
T=[r for r in csv.DictReader(open("trades_hist2.csv")) if r['mode']=='path' and r['day']<'2026-10-17']
con=sqlite3.connect("file:D:/ClaudeCodeImproved/mythos/data/history/history.db?mode=ro&immutable=1",uri=True)
def bar(r,t):
    return con.execute("select h,l from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts=?",
        (r['expiry'],float(r['strike']),'call' if r['side']=='CE' else 'put',f"{r['day']} {t[:5]}:00")).fetchone()
n=collections.Counter(); first=collections.Counter()
for r in T:
    a,b=bar(r,r['time_in']),bar(r,r['time_out'])
    if not a or not b: n['no bar']+=1; continue
    e,x=float(r['entry']),float(r['exit'])
    n['checked']+=1; n['entry inside bar']+=a[1]-.06<=e<=a[0]+.06
    n['exit inside bar']+=b[1]-.06<=x<=b[0]+.06
    # was a stop or target of the Pullback missed? walk the whole minutes strictly between
    if r['book']=='apex_edge':
        h0,h1=[int(t[:2])*60+int(t[3:5]) for t in (r['time_in'],r['time_out'])]; hit=None
        for m in range(h0+1,h1):
            q=bar(r,f"{m//60:02d}:{m%60:02d}")
            if q and (q[1]<=e*.9-.06 or q[0]>=e*1.2+.06): hit=m;break
        n['Pullback walked']+=1; n['stop or target missed']+=hit is not None
print(dict(n))
