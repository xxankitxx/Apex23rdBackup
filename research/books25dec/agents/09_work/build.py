"""Two-year second paths of every stored Opening-range trade and the control buys; saved for all later questions."""
import sys,os
src=open('D:/ApexOptions/research/live24dec/agents/11_work/exits.py').read().split("RULES=('base'")[0]; LO,HI=sys.argv[1:3]
exec(src); HERE='D:/ApexOptions/research/books25dec/agents/09_work/'
meta=[];pp=[];ss={}
for day in sorted(d for d in sim.tab('opt') if lo<=d[:7]<=hi):
    s=sim.load_hist(day)
    if isinstance(s,str): continue
    sp=s.spot; H,Lw=float(sp[:2701].max()),float(sp[:2701].min()); todo=[]
    for r in T[day]:
        h,m,x=map(int,r['time_in'].split(':')); i=h*3600+m*60+x-33300; k=(float(r['strike']),r['side'])
        b=next((j for j in(i,i+1,i-1) if k in s.P and abs(float(s.P[k][j])-float(r['entry']))<.02),None)
        if b is not None: todo.append(('book',k,b,1 if r['side']=='CE' else -1,float(r['rule_ret']),float(r['net_ret'])))
    for i in range(2760,19801,1200):
        d=1 if sp[i]>H else -1 if sp[i]<Lw else 0
        if d:
            k=(round((sp[i]-d*55)/50)*50.,'CE' if d>0 else 'PE')
            if k in s.P and s.P[k][i]>5: todo.append(('any',k,i,d,None,None))
    for kind,k,i,d,rr,nr in todo:
        ds=DayState(day,s.prior); ds.hi,ds.lo=float(sp[:i].max()),float(sp[:i].min()); ds.or_hi,ds.or_lo=H,Lw
        t,px,w,e=play(s,k,i,d,'base')
        meta.append(dict(day=day,kind=kind,k=k[0],d=d,i=i,H=H,L=Lw,lv=[float(q) for q,_ in ds.ahead(float(sp[i]),d)],ln=[n for _,n in ds.ahead(float(sp[i]),d)],t=t,ret=100*(px/e-1),w=w,stored=rr,net=nr,exp=s.exp==day,off=len(pp)))
        pp.append(s.P[k][i-300:END+1].astype('f4'))
    ss[day]=sp[:END+1].astype('f4')
np.savez(HERE+f'p_{lo}.npz',**{f'p{n}':v for n,v in enumerate(pp)},**{'s'+k:v for k,v in ss.items()}); json.dump(meta,open(HERE+f'm_{lo}.json','w'),default=float); print(lo,len(meta),len(ss),flush=True)
