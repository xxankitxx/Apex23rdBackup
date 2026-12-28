from lib import *
T=pd.read_pickle('T.pkl'); ALL=E16+L30
bk=lambda b:T[T.book==b].copy()
def later(o,n):
    o=o.assign(c=o.c1); n=n.assign(c=n.c1); print('  +1 s: new',one(n[n.day.isin(L30)])); cmp(o,n,L30,'30 later')
print('##### 3 corrected (saved trend is already signed with the trade)')
for b in ('futures_only','random_entry','m2.0_s0.5_novol'):
    z=bk(b); k=z.tr30>=20; full(z,z[k],b); rdrop(z,k); rdrop(z,k,ALL)
    if b=='futures_only': later(z,z[k]); q=z[k&z.day.isin(L30)]; print('  no 8 Dec',one(q[q.day!='2026-12-08']))
print('##### 2 detail'); y=bk('c20_9y'); f=bk('fx_c20_9y').sort_values(['day','i']); f=f[f.day.isin(L30)]
isf=f.reason.astype(str).str.contains('FORECAST'); pj=f.groupby('day').j.shift(); pf=isf.groupby(f.day).shift().fillna(False).astype(bool); gap=f.i-pj
print('  buys within 60 s of its own forecast sale: expiry',(pf&(gap<60)&(f.dte==0)).sum(),'normal',(pf&(gap<60)&(f.dte>0)).sum())
S=[d for d in L30 if d in set(f.day)]; yy=y[y.day.isin(S)]; nw=pd.concat([yy[yy.dte==0],f[f.dte>0]])
for drop in (['2026-11-13'],['2026-11-13','2026-12-07'],['2026-11-13','2026-12-24']):
    a,b=[v[~v.day.isin(drop)] for v in (yy,nw)]; cmp(a,b,[d for d in S if d not in drop],'without '+str(drop))
h1=[d for d in S if d<'2026-12-01']; cmp(yy,nw,h1,'Nov'); cmp(yy,nw,[d for d in S if d>='2026-12-01'],'Dec')
def walk(d,key,i,last,fn):
    """fn(b,a_entry,i)-> first second index of a sale or None; b = bids. sold one second after the signal."""
    D=B.day(d); b=D.bid[D.ix[key]]; e=D.ask[D.ix[key],i]; j=fn(D,b,e,i,last); j=last if j is None else j
    s=j
    while s<B.N-1 and not b[s]>0: s+=1
    return (b[s]/e-1)*100-.3,s
def br(up,dn):
    def g(D,b,e,i,last):
        w=b[i+1:last]; ok=(w>=e*(1+up/100))|((w<=e*(1-dn/100))&(w>0)); return i+1+int(ok.argmax())+1 if ok.any() else None
    return g
END=(15*60+24-540)*60
def reb(z,fn,over=False,ends=None):
    out=[]; free={}
    for r in z.sort_values(['day','i']).itertuples():
        if over and r.i<free.get(r.day,0): continue
        c,j=walk(r.day,r.key,r.i,END if ends is None else ends[r.Index],fn)
        out.append((r.day,r.i,j,c,r.rr,r.dte)); free[r.day]=j
    return pd.DataFrame(out,columns='day i j c rr dte'.split())
print('##### 4 spot_ft_prem10 +40/-20'); p=bk('spot_ft_prem10'); base=reb(p,br(10,10),True); n4=reb(p,br(40,20),True); full(base,n4,'10/10 replay to 40/20'); cmp(p,n4,L30,'against the recorded book')
v=np.sort(n4[n4.day.isin(L30)].c.values); print('  without best five avg %.2f'%v[:-5].mean())
r=bk('random_entry'); full(reb(r,br(10,10),True),reb(r,br(40,20),True),'random_entry same bracket')
for b in ('fade_switch','premium_momentum','futures_only'): print('  same bracket on',b,one((lambda q:q[q.day.isin(L30)])(reb(bk(b),br(40,20),True))),'early',one((lambda q:q[q.day.isin(E16)])(reb(bk(b),br(40,20),True))))
print('##### 5 exits on t28_gap buys')
def tt8(D,b,e,i,last):
    # 30-s average of the option's last price, arm +8 %, sell when it falls to 70 % of its best gain; act next second
    k=[q for q in range(len(D.keys)) if D.bid[q] is b or np.shares_memory(D.bid[q],b)][0]; L=pd.Series(D.ltp[k,i:last]).ffill().rolling(30,min_periods=1).mean().values; g=(L/D.ltp[k,i]-1)*100; pk=np.maximum.accumulate(g); ok=(pk>=8)&(g<=.7*pk)
    return i+int(ok.argmax())+1 if ok.any() else None
mh=lambda D,b,e,i,last: i+901 if i+901<last else None
for src in ('t28_gap','random_entry','spot_pb45','lvl_trail_re','orbfade','ch_break'):
    z=bk(src); z=z[z.j>z.i]
    for nm,fn in (('tt8',tt8),('mh15',mh)):
        n=z.copy(); 
        for r in z.itertuples():
            c,j=walk(r.day,r.key,r.i,r.j,fn)
            if j<r.j: n.loc[r.Index,'c']=c
        ch=(n.c!=z.c); q=(n.c-z.c)[ch&z.day.isin(L30)]; print(f'{src} {nm}: changed {len(q)} mean {q.mean():+.2f} median {q.median():+.2f} losers saved {((z.c<=0)&(n.c>0)&z.day.isin(L30)).sum()} winners lost {((z.c>0)&(n.c<=0)&z.day.isin(L30)).sum()}')
        full(z,n,'')
print('live books against live t28_gap'); 
for b in ('t28_tt8','t28_mh15'):
    full(bk('t28_gap'),bk(b),b)
