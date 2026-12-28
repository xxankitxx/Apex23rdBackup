"""Small facts for the report: why control B leans at purchases; charges of a round trip; which way the wrong names are wrong; corrected ranges."""
from rebuild import *
import collections,pickle
for w in (1,2):
    a=[];b=[];v0=[];opt=set();lev=set();c=0
    for f in sorted(glob.glob(H+f'out/v{w}_*.npz')):
        z=np.load(f,allow_pickle=False); M=z['meta']; X=z['X']; n=z['n']; r=(M[:,9]==0); k=r&(n[:,5]>0); t=-M[k,5]*M[k,11]; a.append(t); c+=int(r.sum())
        for q in M[r][:,[0,1,5,12]]: opt.add((q[0],q[1])); lev.add((q[0],q[1],q[2],round(q[3],2)))
    a=np.concatenate(a); print('set',w,'real levels',c,'option-days',len(opt),'different lines',len(lev),'| control B rows',len(a),': price had moved TOWARDS the level in the last minute in',round(100*(a>0).mean(),1),'%, away in',round(100*(a<0).mean(),1),'%, average',round(a.mean(),2),'widths')
r=list(csv.DictReader(open(H+'comparisons.csv',encoding='utf-8')))
for x in r:
    if x['set']=='2' and x['control']=='A': print(x['kind'],'|',x['measure'],'| corrected range',x['low_corrected'],'to',x['high_corrected'],'| smallest',x['smallest_single'],x['smallest_corrected'])
