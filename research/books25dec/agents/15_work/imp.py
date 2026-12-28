# why the impulse family (m*, gap*) thinned: count 15-s moves of 15+ points per day in the Nifty index, against trades
import sys,pickle; sys.path.insert(0,'D:/ApexOptions/research/books25dec'); import bench as B, numpy as np
P=pickle.load(open('pres.pkl','rb'))
for d in B.days():
    s=B.day(d).spot[1500:23400]; m=np.abs(s[15:]-s[:-15]); on=m>=15; n=int((on[1:]&~on[:-1]).sum())
    print(d,'index 15-s moves >=15 pts:',n,'seconds',int(on.sum()),'| trades m1.5_s0.4',P[d]['m1.5_s0.4']['n'],'m2_s0.5',P[d]['m2.0_s0.5']['n'],'gap3',P[d]['gap3_s0.4']['n'],'gap5',P[d]['gap5_s0.4']['n'],'fade_switch',P[d].get('fade_switch',{}).get('n'))
