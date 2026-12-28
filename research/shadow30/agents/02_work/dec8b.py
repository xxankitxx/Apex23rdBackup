from lib import *
d=Live('2026-12-08')
for K in (25850,25900,25950):
    q=d.px(K,'CE')
    if q is None: print(K,'none'); continue
    for b in (2721,2722,2723,2724):
        e=q[0][b]; m=q[0][b+1:]<=e*.9; x=f1(m,b+1); seg=q[0][b+1:3700]; print(K,b,'ltp %.2f ask %.2f'%(e,q[1][b]),'first -10%%: %s'%x,'min before 10:17: %.2f (%.1f%%)'%(np.nanmin(seg),(np.nanmin(seg)/e-1)*100),'bid min %.2f'%np.nanmin(q[2][b+1:3700]))
t=trade(d,2721,1,25983.55,25879.1,'base'); print(t)
S=d.S; print('first second above 25983.55:',f1(S[2701:]>25983.55,2701), 'S there',S[2718:2726])
