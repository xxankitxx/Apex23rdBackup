from com import *
R=[]
for d in L.ALL:
    D=D_(d); ex=D.dte==0; st,tg=(15,30) if ex else (8,15)
    for i in range(OPEN+1800,END-600,240):
        c,p=pick(D,i,1),pick(D,i,-1)
        if c is None or p is None: continue
        b=D.b[c]/D.a[c,i]/2+D.b[p]/D.a[p,i]/2; w=b[i+1:min(i+1801,END)]; h=(w<=1-st/100)|(w>=1+tg/100); j=i+1+(int(h.argmax()) if h.any() else len(w)-1)
        R.append((d,i,0,(b[j+1]-1)*100-.3,ex,(np.nanmax(w)-1)*100))
pd.DataFrame(R,columns='day i sg x exp best'.split()).to_pickle(W+'pc.pkl'); print(len(R))
