from core import *; X=pickle.load(open('two_line.pkl','rb')); b,f=X['today'],X['10/3']; clk=lambda i:f"{(33300+i)//3600:02d}:{(33300+i)%3600//60:02d}"
for d in sorted(b):
    if b[d][0]>=0>f[d][0]: print('spoiled',d,round(b[d][0]),round(f[d][0]),[(t['book'],clk(t['trig']),round(t['net'],1)) for t in b[d][1]],'->',[(t['book'],clk(t['trig']),round(t['net'],1)) for t in f[d][1]])
w=l=0
for d in b:
    F={t['id']:t['net'] for t in f[d][1]}
    for t in b[d][1]:
        if t['net']>=0>F.get(t['id'],0): w+=1
        if t['net']<0<=F.get(t['id'],-1): l+=1
print('winners turned losers',w,'losers turned winners',l)
D=sorted(b); v=np.array([f[d][0]-b[d][0] for d in D]); q=np.array([(f[d][0]<0)*1-(b[d][0]<0)*1 for d in D]); rng=np.random.default_rng(1)
Lv=json.load(open('live.json')); lv=np.array([Lv['10/3'][d][0]-Lv['today'][d][0] for d in Lv['today']]); lq=np.array([(Lv['10/3'][d][0]<0)*1-(Lv['today'][d][0]<0)*1 for d in Lv['today']])
for N in(40,80,120,160,250):
    s=rng.choice([-1,1],(20000,N)); I=rng.integers(0,len(D),(20000,N)); m=(v[I]*s).sum(1); k=(q[I]*s).sum(1); th=np.percentile(m,95); J=rng.integers(0,len(lv),(20000,N)); kk=next(c for c in range(0,60) if np.mean(-k>=c)<=.05)
    print(N,'money line 1 in 20 by luck %+.0f'%th,'pass if live-size effect real %.2f'%np.mean(lv[J].sum(1)>=th),'half that size %.2f'%np.mean(lv[J].sum(1)-.5*lv.mean()*N>=th),'if two years right %.2f'%np.mean(v[I].sum(1)>=th),'| fewer losing days needed',kk,'live-size passes %.2f'%np.mean(-lq[J].sum(1)>=kk))
