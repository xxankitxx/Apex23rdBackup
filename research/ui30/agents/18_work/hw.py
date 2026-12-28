import pickle,datetime as D
SE,F=pickle.load(open("hw.pkl","rb"))
W=dict(HDFCBANK=10.38,ICICIBANK=9.05,RELIANCE=7.58,BHARTIARTL=5.1,LT=4.2,SBIN=3.79,AXISBANK=3.37,INFY=3.35,KOTAKBANK=2.93)
W["M&M"]=2.52
IST=D.timezone(D.timedelta(hours=5,minutes=30)); ep=lambda s:int(D.datetime.fromisoformat("2026-12-24T"+s).replace(tzinfo=IST).timestamp())
n=ag=opp=flat=0; small=0; flips=0; prev=0; nx=[0,0]; w=sum(W.values())
for s in range(ep("09:16:00"),ep("15:28:00")):
    if F[s][1]>5 or not F[s-15][0]: continue
    m=0
    for k,x in W.items():
        a,b=SE[k+"|EQ"][s][0],SE[k+"|EQ"][s-15][0]
        if a and b: m+=25350*x/100*(a/b-1)
    m*=100/w; f=F[s][0]-F[s-15][0]; n+=1
    if abs(m)<1 and abs(f)<1: small+=1
    if m*f>0: ag+=1
    elif m*f<0: opp+=1
    sg=(m>0)-(m<0)
    if sg and prev and sg!=prev: flips+=1
    if sg: prev=sg
    if abs(m-f)>=3 and s+60<ep("15:28:00") and F[s+60][0]:
        g=F[s+60][0]-F[s][0]; nx[0]+=(g*(m-f)>0); nx[1]+=g!=0
print("secs",n,"agree",round(100*ag/n),"oppose",round(100*opp/n),"both under 1pt",round(100*small/n),"side flips",flips,"= one per",round(n/flips),"s; lag>=3 then future follows within 60 s",round(100*nx[0]/max(1,nx[1])),"% of",nx[1])
