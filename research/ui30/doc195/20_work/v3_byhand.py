"""A separate check of rows 4 to 6: plain loops over the one-second prices, written without the functions used for the table (only the prices are shared)."""
import pickle,gzip,numpy as np
W='D:/ApexOptions/research/ui30/doc195/20_work/'; T=pickle.load(open(W+'trades2.pkl','rb')); P=pickle.load(gzip.open(W+'paths.pkl.gz','rb')); seen=set(); out={4:[],5:[],6:[]}; n=0
for r in T:
    if r['book'] not in ('apex_edge','spot_orb45') or not r['sr_in']: continue
    k=(r['day'],r['key'],round(r['t_in'],1),round(r['t_out'] or r['t_in']+r['hold_s'],1))
    if k in seen: continue
    seen.add(k); n+=1; p=P[k]; S=r['sr_in']['sup'][0][0] if r['sr_in'].get('sup') else None; Z=r['sr_in']['res'][0][0] if r['sr_in'].get('res') else None; q=[]
    for x in range(p['i']+1,p['j']):
        y=x-p['lo']; b,a=float(p['px'][y,1]),float(p['px'][y,3])
        if b>0 and b<=a<=1.05*b and p['age'][y]<=5: q.append((x+p['base']+1-r['t_in'],b,a))
    t4=t5=t6=None; under=None
    for m,(t,b,a) in enumerate(q):
        if S:
            if under is None and a<S-1e-6: under=t
            elif under is not None and b>=S-1e-6:
                if t-under<60 and t5 is None: t5=t
                if t-under>=60 and t4 is None: t4=under+60
                under=None
            if under is not None and t-under>=60 and t4 is None: t4=under+60
        if Z and t6 is None and b>Z+1e-6: t6=t
    for w,t in ((4,t4),(5,t5),(6,t6)):
        if t is None: continue
        z=[b for u,b,_ in q if u>=t+1]
        if z: out[w].append(100*(r['exit_bid']/z[0]-1))
print(n,{w:(len(v),round(float(np.mean(v)),2)) for w,v in out.items()},'table: 4 (61, 3.29), 5 (86, 3.41), 6 (112, 2.86)')
