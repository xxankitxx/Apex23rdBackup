from com import *; import rules as RR, pickle
n=int(sys.argv[1]); DS=L.ALL; out=[]; M=pd.read_csv(W+'moves.csv')
def bracket(b,a,i,st,tg):
    w=b[i+1:min(i+1801,END)]; h=(w<=a*(1-st/100))|(w>=a*(1+tg/100)); j=i+1+(int(h.argmax()) if h.any() else len(w)-1); return (b[min(j+1,B.N-1)]/a-1)*100-.3,j,(np.nanmax(w)/a-1)*100
for d in DS[n::4]:
    D=D_(d); s=D.s; ex=D.dte==0; left=[x for x in DS if d<=x<=D.exp]; nd=max(0,len(pd.bdate_range(d,D.exp))-1)
    mid=lambda sg,i:(lambda k:None if k is None else (k,D.b[k,i],D.b[k]))(pick(D,i,sg))
    def tv(i):
        c,p=pick(D,i,1),pick(D,i,-1)
        if c is None or p is None: return None
        return sum((D.a[k,i]+D.b[k,i])/2-max(0,g*(s[i]-float(D.keys[k].split('|')[3]))) for k,g in((c,1),(p,-1)))
    S=RR.run(s,s,s,60,OPEN,END-600,mid,tv,ex,lambda i:nd*6.25+(OPEN+22500-i)/3600)
    for (r,X),v in S.items():
        free=-1
        for i,g in sorted(v):
            if i<free: continue
            e=i+1
            if r=='R6':
                c,p=pick(D,e,1),pick(D,e,-1)
                if c is None or p is None: out.append(dict(day=d,rule=r,X=X,i=i,sg=0,miss=1)); continue
                b=D.b[c]/D.a[c,e]/2+D.b[p]/D.a[p,e]/2; x,j,best=bracket(b,1.,e,*((15,30) if ex else (8,15))); m=dict(sg=0,k=c,ask=D.a[c,e]+D.a[p,e],false=best<15,caught='')
            else:
                k=pick(D,e,g)
                if k is None: out.append(dict(day=d,rule=r,X=X,i=i,sg=g,miss=1)); continue
                x,j,best=bracket(D.b[k],D.a[k,e],e,*((20,50) if ex else (12,25)))
                q=M[(M.day==d)&(M.side==('CE' if g>0 else 'PE'))&(M.i-60<=i)&(M.j>i)]; ca=[z.Index for z in q.itertuples() if s[z.j]!=s[z.i] and (s[i]-s[z.i])/(s[z.j]-s[z.i])<=.4]
                k2=pick(D,e,-g); o=bracket(D.b[k2],D.a[k2,e],e,*((20,50) if ex else (12,25)))[0] if k2 is not None else np.nan
                m=dict(sg=g,k=k,ask=D.a[k,e],false=best<25,caught=' '.join(map(str,ca)),opp=o)
            out.append(dict(day=d,rule=r,X=X,i=i,j=j,x=x,best=best,exp=ex,miss=0,**m)); free=j+2
pd.DataFrame(out).to_pickle(W+f't{n}.pkl'); print(len(out),pd.DataFrame(out).groupby(['rule','X']).size().to_dict())
