"""Step 4: the day table (section 4, first half) from my own results, and what mere order does to the same trades.
Fixed before looking: one comparison only, the day's own trades in every (or 4,000 random) other order."""
import os; os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",MKL_NUM_THREADS="1")
import json,itertools,random,csv
R='D:/ApexOptions/'; H=R+'research/ui30/doc195/04_work/'
P=json.load(open(H+'paths.json')); A=json.load(open(H+'acct.json')); D={}
for r in P: D.setdefault(r['day'],[]).append(r)
def run(xs):
    c=pk=0.; seq=[]
    for x in xs: c+=x; pk=max(pk,c); seq.append(c)
    return pk,c,seq
def table(col,days):
    out={}
    for d in days: out[d]=run([x[col] for x in D[d]])
    return out
for name,col,days in (('all 46, after charges','out',sorted(D)),('44 exported only','out',[d for d in sorted(D) if A[d]['source']=='export']),('all 46, rule price before charges','rule_rs',sorted(D))):
    t=table(col,days); up=[d for d in days if t[d][0]>0]; below=[d for d in up if t[d][1]<t[d][0]-.005]; non=[d for d in up if t[d][1]<=0]
    print(name,'| sessions',len(days),'above zero at some point',len(up),'ended below that high',len(below),'ended at or below zero',len(non),'of them December',sum(d[5:7]=='12' for d in non),'of',sum(d[5:7]=='12' for d in days),'| closed positive',sum(t[d][1]>0 for d in days))
t=table('out',sorted(D)); print('\nfive largest falls among sessions that were above zero')
for d in sorted([d for d in t if t[d][0]>0],key=lambda d:t[d][1]-t[d][0])[:7]: print(d,'high %.2f close %.2f fall %.2f'%(t[d][0],t[d][1],t[d][0]-t[d][1]),'trades',len(D[d]))
print('\nthe twelve:',[(d,round(t[d][0]),round(t[d][1])) for d in sorted(t) if t[d][0]>0 and t[d][1]<=0])
# in % of the money at the start of the day, not rupees
print('\nfirst trade of the day: won on',sum(D[d][0]['out']>0 for d in D),'of',len(D),'; days whose high came from the first trade',sum(1 for d in D if t[d][0]>0 and abs(t[d][0]-t[d][2][0])<.01),'of 29')
# what order alone gives
random.seed(195); T_real=T_mean=0; n_real=n_mean=0; per=[]; DR=[]
for d in sorted(D):
    xs=[r['out'] for r in D[d]]
    if len(xs)<2: continue
    pk,c,_=run(xs); perms=list(itertools.permutations(xs)) if len(xs)<=7 else [random.sample(xs,len(xs)) for _ in range(4000)]
    g=[]; z=0
    for p in perms:
        a,b,_=run(p); g.append(a-b if a>0 else 0); z+=(a>0 and b<=0)
    T_real+=(pk-c if pk>0 else 0); T_mean+=sum(g)/len(g); n_real+=(pk>0 and c<=0); n_mean+=z/len(perms)
    DR.append((d,pk-c if pk>0 else 0,g,[(1 if (run(p)[0]>0 and run(p)[1]<=0) else 0) for p in perms[:1]]))
print('\ndays with two or more trades',len(DR),': rupees given back from the best closed result: real',round(T_real),', same trades in another order (average)',round(T_mean),'; days that ended at or below zero after being above it: real',n_real,', average',round(n_mean,1))
sims=[]
for _ in range(4000): sims.append(sum(random.choice(g) for _,_,g,_ in DR))
sims.sort(); print('range of 95 of 100 shuffles',round(sims[100]),'to',round(sims[3899]),'; share of shuffles that give back at least as much',round(sum(s>=T_real for s in sims)/len(sims),2))
for r in csv.DictReader(open(R+'docs/195I_DAY_RESULTS_25DEC.csv',encoding='utf-8-sig')):
    d=r['date'];
    if abs(float(r['closed_peak'])-t[d][0])>.02 or abs(float(r['result_rs'])-t[d][1])>.02: print('195I differs',d,r['closed_peak'],t[d][0],r['result_rs'],t[d][1])
