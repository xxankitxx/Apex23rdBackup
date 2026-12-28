from core import *
import sys
D=table(len(sys.argv)>1 and sys.argv[1]=='dec');print('looks',len(D['h']),'days',len(np.unique(D['day'])),'expiry days',len(np.unique(D['day'][D['exp']])))
for y in ('S','Fs'):
    x=D[y+'1']-D[y];W=ways(D,x);W['K0']=k0(D,x);G=groups(D,x)
    print(f'\n===== move measured on {"the index" if y=="S" else "the forward"}: error = real minus said, rupees a unit: mean [mean size]')
    for ex in (False,True):
        for g in ('20','40','still'):
            for up in ((1,-1) if g!='still' else (0,)):
                for c in (True,False):
                    m=G[g]&(D['exp']==ex)&(D['call']==c)&((np.sign(x)==up)|(up==0))
                    if m.sum()<30:continue
                    r=D['real'][m];print(('expiry ' if ex else 'other  ')+f"{'+' if up>0 else '-' if up<0 else ' '}{g:5s}{'call' if c else 'put '} n {m.sum():6d} d {len(np.unique(D['day'][m])):2d} real {r.mean():+7.2f} |",' '.join(f"{k.split()[0]} {np.mean(r-W[k][m]):+5.2f}[{np.mean(np.abs(r-W[k][m])):4.2f}]" for k in W))
