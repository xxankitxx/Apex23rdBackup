import sys,random; sys.path.insert(0,'D:/ApexOptions/research/sweet50'); import bench, numpy as np
exec(open('D:/ApexOptions/research/sweet50/agent_vote/mech.py').read().split('# ---- mechanisms')[0])
for n,pl,pp in(("random seat gate",.3,1),("random both gates",.25,.8))[int(sys.argv[1]):int(sys.argv[1])+1]:
    Z=[]
    for sd in range(30):
        R=random.Random(sd); r=bench.run(panel(*both(lambda v,x:R.random()<pp),(LEAD,lambda v,x:R.random()<pl,"own"))); Z.append(bench.stat(r))
    q=np.array([z['score'] for z in Z]); print(n,'trades',np.mean([z['n'] for z in Z]),'score mean %.2f sd %.2f max %.2f'%(q.mean(),q.std(),q.max()),'lost days',np.mean([z['dlost'] for z in Z]),min(z['dlost'] for z in Z),'above 3.0:',(q>3).sum(),flush=True)
