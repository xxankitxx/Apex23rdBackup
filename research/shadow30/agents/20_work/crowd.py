# how often the two crowd rules of the Summit-type accounts would read differently if every RETIRE crowd book stopped
import sys,csv;sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']
import bench30 as Q,re
V={r['book']:r['verdict'] for r in csv.DictReader(open('all_verdicts.csv',encoding='utf-8'))}
src=open('D:/ApexOptions/apex/engine/summit.py',encoding='utf-8').read()
C=re.search(r'CROWD_BOOKS = tuple\("""(.*?)"""',src,re.S).group(1).split()
K=[b for b in C if V.get(b)!='RETIRE']; print('crowd',len(C),'retired',len(C)-len(K),'left',len(K))
T=Q.t30(); T=T[T.day>='2026-12-02']
g=T[T.book.isin(C)]; sig=T[T.book.isin(['ts_c20_9y','spot_orb45','apex_edge','noise_brk','spot_pb45'])].drop_duplicates(['day','book','t_in'])
def rd(x,t):
    a=x[(x.t_out>=t-3600)&(x.t_out<=t)]; b=x[(x.t_out>=t-900)&(x.t_out<=t)]
    w=(a.exit>a.entry).sum(); l=(b.exit<=b.entry).sum()
    return (len(a)>=10 and w/len(a)>=2/3),bool(l>=22)
n=[0]*5
for r in sig.itertuples():
    x=g[(g.day==r.day)&(g.rr==r.rr)]; f=rd(x,r.t_in); k=rd(x[x.book.isin(K)],r.t_in)
    n[0]+=1;n[1]+=f[0];n[2]+=f[1];n[3]+=(any(f)!=any(k));n[4]+=(k[1])
print('signals since 2 Dec',n[0],'won-rule hits',n[1],'lost-rule hits',n[2],'verdict changes',n[3],'lost-rule hits left',n[4])
