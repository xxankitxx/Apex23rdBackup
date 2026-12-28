import difflib,pathlib
D=pathlib.Path('research/ui30/doc195/02_work/archive_fix'); rd=lambda p: open(p,encoding='utf-8',newline='').read()
def sub(s,a,b): assert s.count(a)==1,(s.count(a),a[:70]); return s.replace(a,b)
x=x0=rd('research/books25dec/px_extract.py'); b=b0=rd('research/books25dec/bench.py'); NL='\r\n' if '\r\n' in x else '\n'; NB='\r\n' if '\r\n' in b else '\n'
S=lambda s,a,c,n: sub(s,a.replace('\n',n),c.replace('\n',n))
x=S(x,"A=np.full((len(want),N,5),np.nan,np.float32); t0=time.time()","A=np.full((len(want),N,5),np.nan,np.float32); new=np.zeros((len(want),N),bool); old={}; t0=time.time()",NL)
x=S(x,"""                        w[1:]=(f(v[6]),f(v[7]),f(v[8]),f(v[9]))
""","""                        w[1:]=(f(v[6]),f(v[7]),f(v[8]),f(v[9]))
                        # a price-only packet repeats the old bid, ask, sizes and day quantity: it does not make the quote new
                        z=tuple(v[6:10])+((v[14],) if len(v)==23 else ())
                        if old.get(key)!=z: old[key]=z; new[ix[key],s]=True
""",NL)
x=S(x,"    for c in range(5):\n","    j=np.maximum.accumulate(np.where(new,np.arange(N),-1),1); qage=np.where(j<0,np.nan,np.arange(N)-j).astype(np.float32)   # seconds since the bid / ask itself was new\n    for c in range(5):\n",NL)
x=S(x,"a=A,age=age,base=base)","a=A,age=age,qage=qage,base=base)",NL)
b=S(b,"s.age=z['age']; s.base=int(z['base'])","s.age=z['age']; s.qage=z['qage'] if 'qage' in z.files else None; s.base=int(z['base'])",NB)
b=S(b,"    def sale(s,key,i,j):\n","""    def known(s,key,t):
        \"\"\"last, bid, bid units, ask, ask units a buyer could have known at time t. The archive keeps the LAST value of each second, so
        the second of t itself is up to one second in the future; the second before is the newest one that is safe.\"\"\"
        k,i=s.ix[key],s.sec(t)-1; return tuple(float(c[k,i]) for c in (s.ltp,s.bid,s.bidq,s.ask,s.askq))
    def sale(s,key,i,j):
""",NB)
for n,s in (('px_extract.py',x),('bench.py',b)): open(D/n,'w',encoding='utf-8',newline='').write(s)
d=lambda a,c,f: ''.join(difflib.unified_diff(a.splitlines(True),c.splitlines(True),'a/'+f,'b/'+f)); p=d(x0,x,'research/books25dec/px_extract.py')+d(b0,b,'research/books25dec/bench.py')
open(D/'archive_fix.patch','w',encoding='utf-8',newline='').write(p); print(p.encode('ascii','replace').decode().replace('\r',''))
