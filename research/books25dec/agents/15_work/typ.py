import pickle; import pandas as pd
T=pd.read_csv('../../trades.csv',usecols=['day','book','expiry'],low_memory=False); w=T.groupby('day').expiry.min()
exp=[d for d in w.index if w[d]==d]; print('expiry days',exp)
P=pickle.load(open('pres.pkl','rb')); D=[d for d in sorted(P) if d>='2026-11-09']
# day before expiry
pre=[D[D.index(e)-1] for e in exp if e in D and D.index(e)>0]; print('day before',pre)
for b in 'thr_sis thr_hw itm_vw fade60x fade3x conductor_nd noise_brk ec_noise_brk rev_fbreak conductor_rg c20_9x_r002 spot_pb45_r002 m1.5_s0.4_r002 gap3_s0.4_r002 spot_dc12_t12_r002 orbfade sq_expand conductor_fo summit_turn'.split():
    print(b,' '.join(f"{d[5:]}{'E' if d in exp else 'p' if d in pre else ''}:{P[d][b]['n']}" for d in D if b in P[d] and P[d][b]['n']), '| zero:',' '.join(d[5:]+('E' if d in exp else 'p' if d in pre else '') for d in D if b in P[d] and not P[d][b]['n']))
