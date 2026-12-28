# index prints after 15:25 with receive time; how many over 25495
import sys,re,datetime as dt
n=0;prev=None
for l in sys.stdin:
    m=re.match(r'\{"k":"p","t":(\d+),"d":\["4.1!NIFTY 50",[^,]*,([\d.]+),',l)
    if not m: continue
    t=dt.datetime.fromtimestamp(int(m[1])/1e9);p=float(m[2])
    if t.hour*60+t.minute>=930 and p!=prev and n<14: print(t.strftime('%T'),p);n+=1
    prev=p
    if t.hour==9 and t.minute==15 and t.second in(28,29,30,31,32): print(t,p)
