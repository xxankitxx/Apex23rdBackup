import sys,re,datetime as dt
hi={};lo={}
for l in sys.stdin:
    m=re.match(r'\{"k":"p","t":(\d+),"d":\["4.1!NIFTY 50",[^,]*,([\d.]+),',l)
    if not m: continue
    t=dt.datetime.fromtimestamp(int(m[1])/1e9);p=float(m[2])
    if t.hour*60+t.minute<555: continue
    k='to15:30' if t.hour*60+t.minute<930 else 'after15:30'
    if p>hi.get(k,(0,))[0]:hi[k]=(p,t.strftime('%T'))
    if p<lo.get(k,(9e9,))[0]:lo[k]=(p,t.strftime('%T'))
print(hi,lo)
