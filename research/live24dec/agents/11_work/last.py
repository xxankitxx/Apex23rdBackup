"""The rule as the engine measures it (index at the buy, not the last minute close) and winners made smaller by each exit."""
exec(open('judge.py').read().split("print('\\nB: ranges")[0])
F=lambda r:N(r['R']['base'][0])
def ln(n,rows,x=.5):
    a=[F(r) for r in rows if r['g']>=x];b=[F(r) for r in rows if r['g']<x]; print(n,'far %d, %d lost, %+.2f | near %d, %d lost, %+.2f'%(len(a),sum(v<=0 for v in a),np.mean(a) if a else 0,len(b),sum(v<=0 for v in b),np.mean(b)))
for x in(.3,.35,.4,.45,.5,.55,.6,.7,.8): ln('line %.2f'%x,B,x)
hy=lambda d:d[:4]+('H1' if d[5:7]<'07' else 'H2')
for h in sorted({hy(r['day']) for r in B}): ln(h,[r for r in B if hy(r['day'])==h])
ln('calls',[r for r in B if r['d']>0]);ln('puts',[r for r in B if r['d']<0])
for q in('E1','E2','E3','E4'):
    c=[(F(r),c1*(r['R'][q][0]-r['R']['base'][0])) for r in B]; w=[(b,v) for b,v in c if b>0]; l=[(b,v) for b,v in c if b<=0]
    print(q,'winners smaller',sum(v<-.01 for _,v in w),'larger',sum(v>.01 for _,v in w),'of',len(w),'| losers smaller loss',sum(v>.01 for _,v in l),'worse',sum(v<-.01 for _,v in l),'of',len(l))
