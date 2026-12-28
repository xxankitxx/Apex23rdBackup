import pickle,time
from collections import Counter,defaultdict
D=pickle.load(open('slim.pkl','rb'))
hm=lambda t:time.strftime('%H:%M:%S',time.gmtime(t+19800))
N=['anchor','stocks','flow','position','structure','sellers']
for d,R in D.items():
    print('=====',d,len(R),hm(R[0]['at']),hm(R[-1]['at']),'builds',Counter(r['gatewayBuild'] for r in R))
    T=[];
    for i,r in enumerate(R):
        k=tuple(r['trade']) if r['trade'] else None
        if k and (not T or T[-1][0]!=k): T.append((k,[]))
        if k: T[-1][1].append(r)
    for k,x in T:
        secs=len({int(r['at']) for r in x}); span=x[-1]['at']-k[1]
        sc=sum(r['reading'][2] is not None for r in x)
        gaps=[(hm(a['at']),round(b['at']-a['at'],1)) for a,b in zip(x,x[1:]) if b['at']-a['at']>2.5]
        f=next((r['at']-k[1] for r in x if r['reading'][2] is not None),None)
        print(k[0][-8:],k[3],'fill',hm(k[1]),'last',hm(x[-1]['at']),'rows',len(x),'secs',secs,'span',round(span),'scored',sc,'halt',sum(bool(r['halted']) for r in x),'firstrow+%.1f'%(x[0]['at']-k[1]),'firstscore',f,'gaps',len(gaps),gaps[:8])
    for lab,X in(('HELD',[r for r in R if r['trade']]),('FLAT',[r for r in R if not r['trade']])):
        c=Counter();miss=Counter();low=defaultdict(list);rs=Counter()
        for r in X:
            net,cov,s,g,ess,pend=r['reading']
            if s is not None: c['shown']+=1;continue
            w=[]
            if r['halted']: w.append('halted')
            if cov<75: w.append('cov<75')
            if ess is not True: w.append('essential')
            if not r['detail'][2][1]>0: w.append('noqueue')
            c['+'.join(w)]+=1
            m=[N[i] for i,q in enumerate(r['detail']) if not q[1]]
            miss['+'.join(m) or '-']+=1
        print(lab,len(X),dict(c)); print('  missing rows in unshown',miss.most_common(14))
        for i in range(6):
            q=[r['detail'][i][1] for r in X]; v=[r['detail'][i][2] for r in X if r['detail'][i][1]]
            fl=sum((a>0)!=(b>0) for a,b in zip(q,q[1:]))
            rr=Counter(r['detail'][i][4] for r in X if not r['detail'][i][1])
            print('  ',N[i],'present%.1f'%(100*sum(a>0 for a in q)/len(q)),'meanq%.2f'%(sum(q)/len(q)),'flips',fl,'zero%.0f'%(100*sum(abs(a)<.005 for a in v)/max(1,len(v))),rr.most_common(5))
        print('  guard',Counter(r['guard'] for r in X if r['guard']))
