src=open('an.py').read(); a=src.index("print('\\n4 LIKE"); b=src.index("print('flat minutes")
exec(src[:src.index("print('side now rebuilt")]); 
exec("band=lambda x,of=9:(lambda v:(100*(sum(v)-of+len(v))/of,100*(sum(v)+of-len(v))/of))([q for q in x.values() if q is not None])\ncol=lambda t:'g' if t>=20 else 'r' if t<=-20 else 'a'")
body=src[a:b].replace("if not h and e:","if h or not e: FL.append(None)\n    if not h and e:").replace("fn['n']+=1;","fn['n']+=1; FL.append((side,e[1],x,m['t']));")
FL=[]; exec(body)
ev=[];st=0;cc=0
for p,q in zip(FL,FL[1:]):
    if not p or not q or p[0]!=q[0]: continue
    x0,x1=p[2],q[2]; s0={i for i in x0 if x0[i] is not None}; s1={i for i in x1 if x1[i] is not None}; st+=1
    c=s0&s1
    if s0==s1 or len(s0)<3 or len(s1)<3 or not c: continue
    m=lambda x:100*sum(x[i] for i in c)/len(c)
    by=m(x0)-tot(x0)+tot(x1)-m(x1); ev.append(by); cc+=col(tot(x0))!=col(tot(x0)+by)
print('flat minute pairs same side',st,'membership changed',len(ev),'median',np.median(np.abs(ev)).round(1),'max',np.abs(ev).max().round(1),'>=5',sum(abs(e)>=5 for e in ev),'colour changed by it',cc)
for d in('12-23','12-24'):
    n=t=g=gt=0
    for k,rs in X.items():
        if d in k:
            for _,_,x in rs:
                f=sum(v is not None and abs(v)>.05 for v in x.values())<=3; n+=1;t+=f; c=abs(tot(x))>=20; g+=c; gt+=c and f
    print(d,'held thin',t,'of',n,'coloured',g,'coloured and thin',gt)
