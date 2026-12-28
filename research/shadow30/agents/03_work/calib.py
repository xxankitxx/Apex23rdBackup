from sim import *
T=pd.concat([Q.t30(),Q.early()]); R=[];st=[0,0];lag=[]
for day in B.days():
    if day in('2026-12-03',): continue
    s=Day(day)
    for nm,kw in(('spot_dc12_t12',dict(ext=5.)),('spot_dc12_t12_first',dict(ext=0.))):
        o=frame(day,run(s,**kw)); g=T[(T.day==day)&(T.book==nm)]; ti=(g.t_in-s.D.base).to_numpy()
        m=sum(any(abs(ti-a)<=5) for a in o.i); 
        for t,k,rr in zip(ti,g.strike,g.rr):
            c=s.pick(int(t)-1,1 if rr=='CE' else -1); st[1]+=1; st[0]+=bool(c and c[0]==k)
        R.append((day,nm,len(g),len(o),m,round(g.cost.sum(),1),round(o.cost.sum(),1),round(o.gross.sum(),1)))
r=pd.DataFrame(R,columns='day book real sim same real_sum sim_sum sim_gross'.split()); print(r.to_string()); print(r.groupby('book').sum(numeric_only=True)); print('same strike',st)
