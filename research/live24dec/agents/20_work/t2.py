"""Clock figures and fill rule. Rule fixed first: real rule re-typed by me, extra clock error E added to the laptop clock; entry lost if not filled in 3 s; stop sale is forced at 10 s at the price then on the screen."""
import pickle,random,bisect,math,statistics as st
random.seed(20)
for f in('p1','p2'):
    idx,Q,B,P=pickle.load(open(f+'.pkl','rb'))
    a=[(t,t-e) for t,e in idx if 33300<=(t+19800)%86400<55800]
    allp=[x for _,x in a]; last={};first={}
    for t,x in a: last[int(t)]=x; first.setdefault(int(t),x)
    q=lambda v:'min %.2f median %.2f max %.2f'%(min(v),st.median(v),max(v))
    print(f,'every packet',len(allp),q(allp),'| last packet of each laptop second',q(list(last.values())),'| first of each second',q(list(first.values())),'| below -1: all %.0f%%, last %.0f%%'%(100*sum(x<-1 for x in allp)/len(allp),100*sum(x<-1 for x in last.values())/len(last)))
    top=sorted(P,key=lambda k:-len(P[k])); base=(P[top[0]][0][0]+19800)//86400*86400-19800; s0=36000 if f=='p1' else 50400
    for lab,ks in(('10 busiest',top[:10]),('11th to 30th',top[10:30])):
        tr=[(random.choice(ks),base+s0+random.random()*1150) for _ in range(300)]
        for E in(0,.5,1,1.5,2,2.5,3,4,6):      # extra seconds the laptop is slow, on top of the tape's own clock
            w=[];lost=0
            for k,T in tr:
                A=P[k];ts=[x[0] for x in A];ok=None
                for n in range(0,101):
                    now=T+.1*n;j=bisect.bisect_right(ts,now)-1
                    if j<0: continue
                    age=now-ts[j];
                    if 0<=age<now-T and math.floor(T-E)<=A[j][1]<=now-E+2: ok=.1*n;break
                if ok is None or ok>3: lost+=1
                else: w.append(ok)
            print('  ',f,lab,'extra slow %.1f: lost %d of 300, median wait %s'%(E,lost,'%.1f'%st.median(w) if w else '-'))
