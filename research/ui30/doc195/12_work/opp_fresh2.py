import json,calendar,bisect
base=calendar.timegm((2026,12,24,0,0,0))-19800; A=base+9*3600+28*60+57; B=base+9*3600+45*60+54
R=json.load(open('opp_rows.json'))
for k,x in R.items():
    ts=[t for t,_ in x]; ok=ok35=n=0; worst=0; gap=0; run=0
    for s in range(A,B):
        for h in (0.0,0.5):                        # the page gets about two publications a second
            now=s+h+.5; i=bisect.bisect_right(ts,now)-1; n+=1
            if i<0: continue
            t,v=x[i]; age=now-min(float(v[21]),t); fresh=age<=5 and now-t<=5 and float(v[2] or 0)>0; ok+=fresh; worst=max(worst,age)
            run=0 if fresh else run+.5; gap=max(gap,run)
    print(k,'held half-seconds',n,'price in the packet %.1f%%'%(100*ok/n),'oldest trade %.0f s'%worst,'longest stretch without %.1f s'%gap)
