from core import *; rng=np.random.default_rng(5)
X=pickle.load(open('two_line.pkl','rb')); L=json.load(open('live.json'))
def detail(X,name):
    b,f=X['today'],X['10/3']; D=sorted(b); s=c=0;sr=cr=0;n=ch=0; extra=[];gone=[]; big=[]
    for d in D:
        B={tuple(t['id']):t for t in b[d][1]};F={tuple(t['id']):t for t in f[d][1]}
        for q,t in B.items():
            if q[0]=='O': n+=1
            if q in F and q[0]=='O' and F[q]['why']=='FLOOR':
                g=F[q]['net']-t['net']; ch+=1
                if t['net']<0: s+=1; sr+=g
                else: c+=1; cr+=g
                big.append((g,d,q[1],round(t['net'],1),round(F[q]['net'],1)))
            if q not in F: gone.append((d,q,t['net']))
        extra+= [(d,q,round(t['net'],1)) for q,t in F.items() if q not in B]
    print('\n',name,'OR trades',n,'floor sold',ch,'losers helped',s,round(sr),'winners cut',c,round(cr),'net per OR trade %+.2f'%((sr+cr)/n),'| extra Pullback trades',len(extra),'sum %+.0f'%sum(x[2] for x in extra),'gone',len(gone),round(sum(x[2] for x in gone)))
    big.sort(); print('biggest cuts',big[:8]); print('biggest saves',big[-4:]);
    if n<60: print(big,extra,gone)
    v=np.array([f[d][0]-b[d][0] for d in D]); B0=np.array([b[d][0] for d in D]); V=B0+v
    print('day change mean %.0f sd %.0f; '%(v.mean(),v.std()),'OR trades per session %.2f'%(n/len(D)))
    for N in(20,40,80,160,250):
        I=rng.integers(0,len(D),(10000,N)); m=v[I].sum(1); l=(V[I]<0).sum(1)-(B0[I]<0).sum(1); print(f'  {N} sessions (~{N*n/len(D):.0f} OR trades, {N*ch/len(D):.0f} floor sales): money ahead {np.mean(m>0)*100:.0f}%, 90% range {np.percentile(m,5):+,.0f} to {np.percentile(m,95):+,.0f}; losing days fewer {np.mean(l<0)*100:.0f}% same {np.mean(l==0)*100:.0f}% more {np.mean(l>0)*100:.0f}%')
    for gain in(500,1000,1500,2000): print('  sessions to show Rs',gain,'a day, 80 in 100, 1 in 20 false:',round(((1.645+.842)*v.std()/gain)**2))
    d5=np.sort(v); print('without best 5 day changes',round(v.sum()-d5[-5:].sum()),'without worst 5',round(v.sum()-d5[:5].sum()))
    return v
detail(L,'LIVE'); detail(X,'TWO YEARS')
b,k=X['today'],X['late']; g=[t for d in b for t in b[d][1] if t['book']=='O' and t['g']>=.5]; print('late: OR trades the account had and would refuse',len(g),'lost',sum(t['net']<0 for t in g),'avg %.2f'%np.mean([t['net'] for t in g]))
# rolling 40-session windows of the two years, L1
D=sorted(b); v=np.array([X['10/3'][d][0]-b[d][0] for d in D]); r=np.convolve(v,np.ones(40),'valid'); l=np.array([(X['10/3'][d][0]<0)*1-(b[d][0]<0)*1 for d in D]); r2=np.convolve(l,np.ones(40),'valid'); print('40-session stretches',len(r),'as good as live +62,079:',np.mean(r>=62079),'losing days 3 fewer or better',np.mean(r2<=-3))
q=lambda d:d[:4]+('H1' if d[5:7]<'07' else 'H2')
for h in sorted({q(d) for d in D}): I=[i for i,d in enumerate(D) if q(d)==h]; print(h,len(I),'L1 money',round(v[I].sum()),'losing days',l[I].sum(),'| late money',round(sum(X['late'][D[i]][0]-b[D[i]][0] for i in I)))
from core import two
for s in('rec','deg'):
    Y=two(s,'next' if s=='rec' else 'line'); D=[d for d in sorted(Y['today'])]
    for nm in('today','10/3','8/3','12/3','late','10/3+late'):
        T=[t for d in D for t in Y[nm][d][1]]; print(s,len(D),nm,'lost',sum(t['net']<0 for t in T),'/',len(T),'losing days',sum(Y[nm][d][0]<0 for d in D),'sum',round(sum(Y[nm][d][0] for d in D)),'change',round(sum(Y[nm][d][0]-Y['today'][d][0] for d in D)))
