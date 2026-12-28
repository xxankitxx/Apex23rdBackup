import numpy as np
for d in ("2026-12-09","2026-12-14","2026-12-17","2026-12-21","2026-12-23"):
    z=np.load("D:/ApexOptions/data/research/fastlab/%s.npz"%d,allow_pickle=True); f=z["fwd"];s=z["sis"][:,2];u=z["fmid"]
    print(d); [print("   row",i,"forward",round(float(f[i]),1),"spot",round(float(s[i]),1),"future",round(float(u[i]),1)) for i in (0,1,2,3,5,10,30,60)]
