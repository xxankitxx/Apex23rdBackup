import pickle,numpy as np
o=pickle.load(open('tick8.pkl','rb')); K='NIFTY|OPT|2026-12-08|25900|CE'
c=[x for x in o if x[1]==K and x[2]>0]; s=[x for x in o if x[1]=='NIFTY|SPOT']
h=lambda t:'%02d:%02d:%06.3f'%(9+t//3600,t%3600//60,t%60)
print('spot'); [print(h(x[0]),x[2]) for x in s if 3617<x[0]<3626]
print('call'); [print(h(x[0]),*x[2:]) for x in c if 3619<x[0]<3632]
print('ticks/s call',len([x for x in c if 3620<x[0]<3920])/300)
def after(e,t,tgtspot=None):
    for x in c:
        if x[0]>t and x[2]<=e*.9: return h(x[0]),x[2]
    return 'never',min(x[2] for x in c if x[0]>t)
lo=sorted((x[2],h(x[0])) for x in c if x[0]>3622)[:12]; print('lowest prints',lo)
for i,x in enumerate(c):
    if 3619.5<x[0]<3634: print(h(x[0]),x[2],'stop',round(x[2]*.9,2),after(x[2],x[0]))
