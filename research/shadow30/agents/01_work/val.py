import sys,json; sys.path[:0]=['D:/ApexOptions/research/shadow30','D:/ApexOptions/research/books25dec']; import bench30 as Q, bench as B, pandas as pd, numpy as np
R=[json.loads(l) for l in open('rec.jsonl')]; print(len(R),[ (r['day'],r['skip']) for r in R if 'skip' in r])
S=pd.DataFrame([dict(day=r['day'],book=b,i=t[0],o=t[1],rr=t[2],strike=t[3],cost=t[4],why=t[5]) for r in R if 'c' in r for b in list(r['c']) if '|' not in b for t in r['c'][b]])
T=pd.concat([Q.t30(),Q.early()]); T=T[T.day.isin(S.day.unique())]
off=B.day('2026-12-22').base+900  # 09:15 second
for b in S.book.unique():
    s=S[S.book==b]; t=T[T.book==b]; m=0;mk=0;dz=[]
    for r in t.itertuples():
        i=r.t_in-(B.day(r.day).base+900) if False else (r.t_in+19800)%86400-33300
        z=s[(s.day==r.day)&(s.rr==r.rr)&((s.i-i).abs()<120)]
        if len(z): m+=1; q=z.iloc[0]; mk+=q.strike==r.strike; dz.append(q.cost-r.cost)
    print(f"{b:20} live {len(t):4} avg {t.cost.mean():+5.2f} lost {(t.cost<=0).sum():3} | sim {len(s):4} avg {s.cost.mean():+5.2f} lost {(s.cost<=0).sum():3} | matched {m} strike {mk} diff {np.mean(dz):+.2f} median {np.median(dz):+.2f}")
