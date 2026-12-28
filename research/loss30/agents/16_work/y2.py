"""Two years of real option minute bars: random at-the-money buys and 12-minute breakouts, sold at +20/-10/30 min (stop first) less 0.51 %; the cuts of ideas 3,4,5 and the confirmation of idea 2."""
import sys, numpy as np, pandas as pd
src=open("D:/ApexOptions/research/live23dec/N/orb_grid.py",encoding="utf-8").read().split("RULES=")[0]; exec(src); part=int(sys.argv[1]); W='D:/ApexOptions/research/loss30/agents/16_work/'
def play(o,m):
    e=o[m,0]; H,Lw=o[m:m+30,1]>=e*1.2,o[m:m+30,2]<=e*.9; h=np.argmax(H) if H.any() else 99; l=np.argmax(Lw) if Lw.any() else 99
    if h==l==99: return 100*(o[m+29,3]/e-1)-.51,30,o[m:m+30,1].max()/e*100-100
    j=min(h,l); return ((19.49 if h<l else -10.51),j+1,o[m:m+max(j,1) if l<=h else m+j+1,1].max()/e*100-100)
out=[]
for d in days[part::6]:
    sp=arr(con.execute("select ts,o,h,l,c from bars where kind='spot' and expiry='' and strike=0 and right='' and interval='1minute' and ts between ? and ?",(d+" 09:15",d+" 15:30")))
    if np.isfinite(sp[:,3]).sum()<300: continue
    ff(sp); C={}
    def opt(k,r):
        if (k,r) not in C:
            a=arr(con.execute("select ts,o,h,l,c from bars where kind='opt' and expiry=? and strike=? and right=? and interval='1minute' and ts between ? and ?",(EXP[d],float(k),r,d+" 09:15",d+" 15:30"))); C[(k,r)]=ff(a) if np.isfinite(a[:,3]).sum()>200 else None
        return C[(k,r)]
    E=[(m,s,'random') for m in range(30,316,10) for s in (1,-1)]; last=-99
    for m in range(16,316):
        s=1 if sp[m-1,3]>sp[m-13:m-1,1].max() else -1 if sp[m-1,3]<sp[m-13:m-1,2].min() else 0
        if s and m-last>=10: E.append((m,s,'break12')); last=m
    for m,s,w in E:
        o=opt(round(sp[m-1,3]/50)*50,'call' if s>0 else 'put')
        if o is None or not o[m,0]>5 or not np.isfinite(o[m:m+35]).all(): continue
        e=o[m,0]; c,t,pk=play(o,m); r=dict(day=d,exp=EXP[d]==d,who=w,c=c,t=t,pk=pk)
        for q in (1,2,3): r[f'k{q}']=100*(o[m:m+q,1].max()/e-1); r[f'x{q}']=100*(o[m+q,0]/e-1)-.51
        r['r1']=100*(o[m,3]/e-1); r['n1']=s*(sp[m,3]-sp[m-1,3]); r['cf']=play(o,m+1)[0]; out.append(r)
pd.DataFrame(out).to_pickle(W+f'y2_{part}.pkl'); print(part,len(out))
