import sys; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B,pickle,numpy as np
D=B.day('2026-11-13'); i=(10-9)*3600+57*60+21
for k in D.keys:
    if k.endswith('25200|CE'):
        q=D.ix[k]; e=D.ask[q,i+1]; print(k,e)
        for j in range(i+2,i+1800):
            r=(D.bid[q,j]/e-1)*100
            if r>=20 or r<=-10: break
        print('after',(j-i)//60,'min',round(float(r),1),'best',round(float((np.nanmax(D.bid[q,i:j+1])/e-1)*100),1),'spot',D.spot[i])
L=pickle.load(open('tr.pkl','rb')); print([(t['book'],t['t_in']-D.base,t['t_out']-D.base,t['ret_pct'],t['rr']) for t in L if t['day']=='2026-11-13' and t['book']=='apex_edge'])
import pandas as pd
r,m,f=pickle.load(open('veto.pkl','rb')); g=f[(f.ep=='SPOT-RETEST-FILL')&f.viol]; print(len(g),g.day.nunique(),(g.ret-.51).mean()); h=f[(f.ep=='SPOT-RETEST-FILL')&~f.viol]; print(len(h),(h.ret-.51).mean()); print(g.assign(gap=(g.L-g.pbest).abs()).sort_values('gap',ascending=False).drop_duplicates(['day','time'])[['day','time','book','rr','L','pbest','mins','ret']].head(6).to_string())
