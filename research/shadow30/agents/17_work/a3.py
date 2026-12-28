from lib17 import *
D=B.day('2026-12-08'); w=D.spot[S(9,15):S(10,0)]; o=np.argsort(-w)[:12]; print([(hms(S(9,15)+int(i)),round(float(w[i]),2)) for i in o])
for miss in range(0,6): # range high if the engine had missed the top prints
    h=float(np.sort(w)[::-1][miss]); i=S(10,0)+1
    while D.spot[i]<=h: i+=1
    k='NIFTY|OPT|2026-12-08|25900|CE'; print('high',h,'break',hms(i),[(l,round(float(orb_walk(D,k,i+l,1,h,float(w.min()))[0]),1)) for l in (1,2,3)])
