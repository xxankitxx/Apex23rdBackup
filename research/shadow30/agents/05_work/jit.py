"""How much of the expiry-day result is luck of the second: the same books replayed with one second in ten unseen, at random."""
import re,sys
s=open('rrun.py').read(); s=s[:s.index("O=pd.DataFrame(out")]
s=re.sub(r"SET=\[.*\n","SET=[(n,k,o) for k in range(int(sys.argv[1]),int(sys.argv[2])) for n,o in(('base',{}),('high',dict(high=2.)),('high4',dict(high=4.)),('lag',dict(st='lag')))]\n",s,count=1)
s=s.replace("        while i<CUT:\n            i+=1; sp=S[i]","        seen=np.random.default_rng(name).random(len(S))>.1\n        while i<CUT:\n            i+=1; sp=S[i]\n            if not seen[i]: continue")
s=s.replace("sorted(R.day.unique())","[d for d in sorted(R.day.unique()) if d in Q.L30]")
exec(s)
O=pd.DataFrame(out,columns='idea run day setup side i j cost peak why mins K'.split()); O.to_csv(f'jit{sys.argv[1]}.csv',index=False)
