from fast import *; from core import *; import core; core.KEEP=True
rng=np.random.default_rng(1); al=sorted({r[1] for d in P['days'] for r in P['data'][d]['rows']})
cnt={b:np.mean([any(r[1]==b for r in P['data'][d]['rows']) for d in P['days']]) for b in al}
al=[b for b in al if cnt[b]>.4]; print(len(al))
T=lambda c:True
for nm,g in (('none',T),('notagainst',g_or_notagainst),('room',g_room),('st5fall',g_st5fall)):
  for st in (None,3,5,10,15,20):
    z=[]
    r2=np.random.default_rng(1)
    for i in range(25):
        q=list(r2.permutation(al)[:10]); s=stat(frun(pol(q,g,'own',st),q)); z.append((s['score'],s['dlost'],s['money'],s['worst']))
    z=np.array(z); print(nm,st,'mean score %+.2f sd %.2f | lost days %.1f money %+.2f worst %+.0f'%(z[:,0].mean(),z[:,0].std(),*z[:,1:].mean(0)))
W=['apex_edge','spot_orb45','c20_9s','edge_gate_trail','edge_bracket_only','m2.0_s0.5','sq_expand','ch_break','t28_st20','spot_pb45']
for st in (2,3,5,8,10,15,20,30): print(rep(f'W {st}',frun(pol(W,T,'own',st),W)))
for b in W: q=[x for x in W if x!=b]; print(rep('W5 without '+b,frun(pol(q,T,'own',5),q)))
