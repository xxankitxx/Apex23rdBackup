"""Where my counts differ from the document by 1 to 6: exact ties. And the split of its events by direction and side (counts only)."""
from hdr import *
import pickle
rows=pickle.load(open(W+'b1_rows.pkl','rb'))
for h,n in ((2,60),(3,180)):
    x=[r[7][h] for r in rows if r[7][h] is not None and r[7][0] is not None]
    print(n,'n',len(x),'beyond',sum(round(v[0],5)>0 for v in x),'exactly on the line',sum(abs(v[0])<1e-9 for v in x),'further than print',sum(round(v[1],5)>0 for v in x),'exactly at the print',sum(abs(v[1])<1e-9 for v in x),'median',round(float(np.median([v[1] for v in x])),4))
c=collections.Counter((r[5],r[1][-2:],r[1].split('|')[2]==r[0]) for r in rows); print(c)
print('days',len({r[0] for r in rows}),'contract-days',len({(r[0],r[1]) for r in rows}), 'next week', sum(r[1].split('|')[2]!=min(q[1].split('|')[2] for q in rows if q[0]==r[0]) for r in rows[:200]))
print('names',collections.Counter(r[3] for r in rows))
