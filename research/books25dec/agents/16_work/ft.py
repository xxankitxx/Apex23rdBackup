import pickle,re,sys,numpy as np,pandas as pd,os,json
hm=lambda s:f"{9+int(s)//3600:02d}:{int(s)%3600//60:02d}:{int(s)%60:02d}"
o=pd.read_pickle('brk.pkl'); q=o[(o.ep=='SPOT-BREAKOUT')&(o.rel>5)].drop_duplicates(['day','i','rr']); print(q[['day','time','book','rr','L','rel','k','ret']].to_string())
T=[t for t in pickle.load(open('tr.pkl','rb')) if t['book']=='spot_ft_prem10']
D=pd.DataFrame([{k:t[k] for k in('day','rr','t_in','t_out','trigger_t','ret_pct','best_spot','entry','strike')} for t in T]); exp={t['day']:t['expiry'] for t in T}
G=[]
def gaps(day,base):
    out=[]; on=None
    p=f'D:/ApexOptions/data/paper/events_{day}.jsonl'
    if not os.path.exists(p): return out
    for l in open(p,encoding='utf-8'):
        r=json.loads(l)
        if not r.get('mkt_t'): continue
        s=r['mkt_t']-base; x=r.get('x','')
        if r['k']=='GAP' and x.startswith('data gap'): on=on if on is not None else s
        elif r['k']=='GAP' and x.startswith('data back') and on is not None: out.append((on-3,s+1)); on=None
        elif 'not trusted' in x: out.append((s-1,s+3)); ns=s
        elif 'trusted again' in x and out: out.append((ns-1,s+1))
    if on is not None: out.append((on-3,1e9))
    return out
rows=[]
for day,g in D.groupby('day'):
    if not os.path.exists(f'c/{day}.npz'): continue
    z=np.load(f'c/{day}.npz'); base=int(z['base']); sp,h,l,age=z['sp'],z['h12'],z['l12'],z['age']; n=len(sp); bad=np.zeros(n,bool)
    for a,b in gaps(day,base): bad[max(0,int(a)):int(min(n,b+2))]=True
    tr=sorted([(r.trigger_t-base if r.trigger_t==r.trigger_t else r.t_in-base,r.t_in-base,r.t_out-base if r.t_out==r.t_out else 1e9,1 if r.rr=='CE' else -1,r.best_spot) for r in g.itertuples()])
    end=22500 if day<'2026-12-07' else 23400
    if exp[day]==day: end=20700
    last=None; i=1500; j=0
    while i<end:
        while j<len(tr) and tr[j][0]<=i+3:
            last=(tr[j][3],tr[j][4]); i=int(min(end,tr[j][2]+2)); j+=1
        if i>=end: break
        d=1 if sp[i]>h[i]+.3 else (-1 if sp[i]<l[i]-.3 else 0)
        if d and age[i]<=5 and not(last and last[0]==d and last[1] is not None and (sp[i]-last[1])*d<=.3) and not bad[i]:
            nxt=tr[j][0]-i if j<len(tr) else 1e9; same=j<len(tr) and tr[j][3]==d
            m=(sp[i:i+4]-(h if d>0 else l)[i:i+4])*d
            if (np.nan_to_num(m)>.3).sum()>=3 and not (nxt<=6 and same): rows.append((day,hm(i),d,round((sp[i]-(h if d>0 else l)[i])*d,1),round(nxt,0),same)); i+=60
        i+=1
m=pd.DataFrame(rows,columns='day time d beyond next_s same'.split()); print(len(D),'trades; missed',len(m)); print(m.groupby('day').size().to_dict()); print(m.to_string()[:6000])
