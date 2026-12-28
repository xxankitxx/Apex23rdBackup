from lib17 import *
# strike check
T=pd.concat([Q.t30(),Q.early()]); T=T[T.book.isin(['apex_edge','spot_orb45'])].sort_values('t_in'); ok=n=0
for _,r in T.iterrows():
    D=B.day(r.day); i=D.sec(r.t_in); p=pick(D,i,r.rr); n+=1; g=p==B.key(r); ok+=g
    if not g: print('strike',r.day,r.book,hms(i),r.rr,int(r.strike),p)
print('strike same',ok,n)
D=B.day('2026-12-08'); sp=D.spot; w=sp[S(9,15):S(10,0)]; print('0915-1000',w.max(),w.min(),'to 10:00:59',sp[S(9,15):S(10,1)].max())
for s in range(S(9,59,55),S(10,1,5)): print(hms(s),sp[s],end=' ')
F,c=pick(D,S(10,0,22),'CE',True); print('\nfwd',F,c)
hi,lo=float(w.max()),float(w.min())
for st in (25850,25900,25950):
    k=f'NIFTY|OPT|2026-12-08|{st}|CE'
    print(st,'low last 10:00:20-10:26',D.ltp[D.ix[k],S(10,0,20):S(10,26)].min(),'at',hms(S(10,0,20)+int(D.ltp[D.ix[k],S(10,0,20):S(10,26)].argmin())))
    for b in range(S(10,0,17),S(10,0,45)):
        x=orb_walk(D,k,b,1,hi,lo); print(hms(b),'spot',sp[b],'last',D.ltp[D.ix[k],b],'ask',D.ask[D.ix[k],b],'stop',round(D.ltp[D.ix[k],b]*.9,2),'->',round(x[0],1),hms(x[1]),x[2])
