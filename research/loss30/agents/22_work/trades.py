from lib import *
T=pd.read_pickle('T.pkl').rename(columns={'how':'h'}); F=L.facts(); F=F[F.book.isin(FOUR)]; k=lambda r:(r['day'],r['book'],r['a'])
T=T[T.book.isin(FOUR)&T.day.isin(L.L30)]; M={(r['day'],r['book'],r['a']):r for b in FOUR for d in L.L30 for r in L.legs(b,d)}
def show(r):
    m=M[(r.day,r.book,r.a)]; D=L.B.day(r.day); tm=lambda s:f'{9+s//3600:02d}:{s//60%60:02d}:{s%60:02d}'
    key=next(q for q in sorted(D.ix) if q.endswith(f"|{int(m['strike'])}|{m['rr']}"))
    j=D.ix[key]; a=int(r.a); e=D.ask[j,a]; p=[f"{s}s {100*(D.bid[j,min(a+s,B_N-1)]/e-1):+.1f}" for s in(5,15,30,60,120,300,600)]; g=m.get
    print(f"{r.day} {tm(a)} {r.book} {int(m['strike'])}{m['rr']} ask {e:.2f} {r.cost:+.1f}% held {(m['z']-a)/60:.0f}m peak {g('peak_bid',float('nan')):+.1f} | bid after: {' '.join(p)} | prem60 {g('prem60',float('nan')):+.1f} dear_n {g('dear_n','-')} | prev {r.prev:+.1f}({r.prevhow}) n {r.n+1} side won {r.wm:.2f} other {r.wo:.2f} hold same {r.hs} other {r.ho}")
B_N=L.B.N
seen=set()
for nm,q in(('STRAIGHT',T[(T.h=='STRAIGHT')].nsmallest(5,'cost')),('DEAR',T[(T.dear==True)&(T.cost<=0)].nsmallest(5,'cost')),('GAVE BACK 5%+',T[T.h.isin(['UP_10','UP_5'])].nsmallest(5,'cost')),('BEST WINNERS',T.nlargest(5,'cost'))):
    print('==',nm); [show(r) for r in q.itertuples()]
print('== days: pair against the most likely HEDGE pick (FOUR, 2 books)')
R=mat(FOUR); A=np.array([awake(FOUR,i) for i in range(ND)]); W=adahedge(R,A)
for i in I30: o=np.argsort(-W[i])[:2]; print(DAYS[i],'weights',dict(zip(FOUR,W[i].round(2))),'pick',[FOUR[x] for x in o],'pair %+.1f'%dd(tuple(PAIR),DAYS[i])[0],'pick %+.1f'%dd(tuple(FOUR[x] for x in sorted(o)),DAYS[i])[0])
