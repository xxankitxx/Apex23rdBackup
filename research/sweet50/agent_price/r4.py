import sys,collections,warnings; warnings.filterwarnings('ignore'); from fast import *; from core2 import *; import core,time; core.KEEP=True
al=sorted({r[1] for d in P['days'] for r in P['data'][d]['rows']}); al=[b for b in al if np.mean([any(r[1]==b for r in P['data'][d]['rows']) for d in P['days']])>.4]
N=['--none','or_notagainst','real','awake','A notag+awake','A notag+real','A real|vturn','strspike','losslevel','midhalf','strlive','firsthour','A notag+strlive','alive']
r2=np.random.default_rng(int(sys.argv[1])); t0=time.time(); ac=collections.defaultdict(list)
while time.time()-t0<88:
    q=[str(x) for x in r2.permutation(al)[:10]]; pre(q)
    for n in N:
        R=frun(pol2(q,ALL[n],'own',10),q); s=stat(R); tr=np.array([x.r for m in R.values() for x in m]+[0]); ac[n].append((s['score'],stat(R,H1)['score'],stat(R,H2)['score'],s['dlost'],tr.mean(),(tr>0).mean()))
    PRE.clear()
import json; json.dump({n:ac[n] for n in N},open(f'agent_price/j{sys.argv[1]}.json','w'))
