import json,numpy as np
S={m:{(r['day'],r['d']):r for r in map(json.loads,open(f'x_{m}.jsonl')) if r['kind']=='book'} for m in('rec','deg')}
C=[k for k in S['rec'] if k in S['deg'] and abs(S['rec'][k]['i']-S['deg'][k]['i'])<120]; print('trades rec',len(S['rec']),'deg',len(S['deg']),'same',len(C))
f=lambda r,k,m:0 if r['o'][k] is None else (np.nan if r['o'][k]=='nostrike' else r['o'][k][m])
for k in ('base','R1_0','R1_1','R1_2','R1_4','R2_5','R2_10','R2_15','R3_5','R3_10','R4_itm','R4_otm'):
    print(f"{k:7}",*[f"{n} {np.nanmean([f(S[s][c],k,m)-(f(S[s][c],'base',m) if k!='base' else 0) for c in C]):+.2f}" for n,s,m in(('true seconds','rec',0),('rebuilt','deg',0),('rebuilt pess','deg',1))])
print('move after 30/60/120/300, before 60:',*[np.mean([S[s][c]['o']['mv'] for c in C],0).round(2) for s in('rec','deg')])
